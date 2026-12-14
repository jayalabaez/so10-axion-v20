"""Domain geometry in V159 cold trials and the pre-pivot expansion budget."""

from math import exp,log,pi,sqrt

import numpy as np
from scipy.fft import irfftn,rfftn
from scipy.spatial import cKDTree
from scipy.stats import qmc

from v159_domains import seeds


def snapshots(run,lam):
    """Replay the same modes with kick-drift-kick instead of drift-kick-drift."""
    n,step = run["n"],run["step"]
    c,v,q2 = seeds(n,run["b"],run["seed"],lam)
    c += run["offset"]
    def force():
        return irfftn(-q2*rfftn(c),s=c.shape)+c*(1-c*c)
    a = 1/(2-2**(1/3))
    acc = force()
    for j in range(round(12/step)):
        for dt in (step*a,step*(1-2*a),step*a):
            v += (.5*dt)*acc
            c += dt*v
            acc = force()
            v += (.5*dt)*acc
        if (j+1)%round(6/step)==0:
            s = round((j+1)*step)
            parent = next(r for r in run["rows"] if r["s"]==s)
            if abs(c.std()-parent["sigma"])>.0001:
                raise ArithmeticError("cold trajectory changed")
            yield s,c.copy()


def cells(field,side,levels):
    """Cover the zero set of the trilinear interpolant by sign-changing cells."""
    n = len(field)
    if field.shape!=(n,n,n) or levels<0:
        raise ValueError("expected cubic grid and nonnegative refinement")
    vertices = np.stack([np.roll(field,(-i,-j,-k),axis=(0,1,2))
                         for i,j,k in np.ndindex(2,2,2)],axis=-1)
    mask = (vertices.min(axis=-1)<=0)&(vertices.max(axis=-1)>=0)
    corners = vertices[mask].reshape(-1,2,2,2)
    h = side/n
    origin = h*np.argwhere(mask)
    for _ in range(levels):
        # Bisect along each axis. Trilinear interpolation has no extrema
        # beyond its vertex range in any of the resulting subcells.
        for axis in range(3):
            left,right = np.moveaxis(corners,axis+1,0)
            mid = (left+right)/2
            pieces,positions = [],[]
            for i,pair in enumerate(((left,mid),(mid,right))):
                v = np.stack(pair,axis=axis+1)
                keep = (v.min(axis=(1,2,3))<=0)&(v.max(axis=(1,2,3))>=0)
                pieces.append(v[keep])
                pos = origin[keep]
                pos[:,axis] += i*h/2
                positions.append(pos)
            corners = np.concatenate(pieces)
            origin = np.concatenate(positions)
        h /= 2
    return origin+h/2,sqrt(3)*h/2


def coverage(field,side,radii,levels=3,power=14):
    """Bounds for sampled centers, conditional on a frozen comoving field."""
    centers,eps = cells(field,side,levels)
    if not len(centers):
        raise ValueError("the grid has no zero crossings")
    sites = qmc.Sobol(3,scramble=True,seed=160).random_base2(power)*side
    dist = cKDTree(centers,boxsize=side).query(sites)[0]
    rows = []
    for r in radii:
        # A ball larger than the torus covering radius contains every point.
        if r>=side*sqrt(3)/2:
            raise ValueError("radius would probe periodic copies")
        rows.append(dict(radius=r,clear_lower=np.mean(dist>r+eps),
                         clear_upper=np.mean(dist>r-eps)))
    return dict(cells=len(centers),uncertainty=eps,samples=len(dist),radii=rows)


def geometry(v159,v158,dynamics):
    lam = v158["vacuum"]["lam"]
    ref = v159["spatial"]["runs"]
    radius = dynamics["radius_at_start"]
    rows = []
    for k in (0,1,2,3,4,5):
        run = ref[k]
        for time,field in snapshots(run,lam):
            if time==6 and k!=1:
                continue
            delays = [0,1,2,3]
            radii = [radius*exp(t+v159["spatial"]["H0_t"]*time/12) for t in delays]
            side = 2*pi/run["b"]
            bounds = coverage(field,side,radii)
            if k==1 and time==12:
                check = coverage(field,side,radii,levels=2,power=13)
                bounds["coarser"] = check["radii"]
            rows.append(dict(index=k,s=time,n=run["n"],seed=run["seed"],step=run["step"],
                             b=run["b"],mean=run["offset"],delays=delays,**bounds))
    return rows
