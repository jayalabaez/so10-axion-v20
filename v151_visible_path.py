"""Relax the visible neutral fields on the V150 escape slice at fixed spurion."""

from math import log, pi, sqrt

import numpy as np
from scipy.optimize import root, brentq

from v150_visible_vacuum import gauge_vevs, potential, background
from v150_higgs_response import matrices
from v150_soft_flow import PIVOT
from v150_joint_response import HIGGS


Q2 = (PIVOT/1000)**2


def neutral(row,z,u,d):
    """Neutral energy and half its gradient, in TeV units, for real z."""
    x,ew = row["x"],row["ew"]
    gy,g2,_,_,_ = gauge_vevs(row)
    mu,b,yt,at = ew["mu"],ew["b"]*z,x[3],x[18]*z
    q2,t2 = z*z*x[6],z*z*x[7]
    a,c = z*z*x[11]+mu**2,z*z*x[12]+mu**2
    mass = (yt*u)**2
    delta = at*u-mu*d
    gap = np.hypot((q2-t2)/2,yt*delta)
    mid = (q2+t2)/2+mass
    if mid<=gap:
        raise ValueError("stop tachyon on neutral slice")
    def kernel(v):
        return v*v*(log(v/Q2)-1.5) if v else 0
    def g(v):
        return v*(log(v/Q2)-1) if v else 0
    p,n = g(mid+gap),g(mid-gap)
    loop = 3/(32*pi**2)*(kernel(mid+gap)+kernel(mid-gap)+kernel(q2)-2*kernel(mass))
    fac = 3*yt**2/(16*pi**2)
    mix = (p-n)*delta/(2*gap)
    term = (gy+g2)*(u*u-d*d)/4
    value = a*u*u+c*d*d-2*b*u*d+term*(u*u-d*d)/2+loop
    grad = np.array([(a+term)*u-b*d+fac*((p+n-2*g(mass))*u+mix*at),
                     (c-term)*d-b*u-fac*mix*mu])
    return value,grad


def symmetric_curvature(row,z):
    # At zero, the real neutral matrix is also the charged mass matrix
    # up to the sign of its off-diagonal. Use two small displacements.
    eps = 1.e-6
    mat = np.column_stack([neutral(row,z,*v)[1]/eps for v in eps*np.eye(2)])
    return np.linalg.eigvalsh(mat)[0]


def relaxed(row,z):
    """Select a positive-VEV branch until the origin is locally stable."""
    if symmetric_curvature(row,z)>0:
        return 0.,0.
    guess = [sqrt(.03+140*max(z*z-1,0)),.9]
    solution = root(lambda v:neutral(row,z,*v)[1],guess,tol=1.e-12)
    u,d = solution.x
    if min(u,d)<=0 or max(abs(solution.fun))>1.e-6:
        raise ValueError("no nonzero Higgs branch in the chosen chart")
    return float(u),float(d)


def restoration_probe(row):
    return brentq(lambda z:symmetric_curvature(row,z),6,12)


def trace_response(row,u,d,z):
    """Trace derivatives at an arbitrary neutral background including degeneracies."""
    _,_,_,u0,d0 = gauge_vevs(row)
    p = np.zeros(10)
    p[[1,2,8]] = [(u-u0)*sqrt(2),(d-d0)*sqrt(2),z-1]
    basis = np.eye(10)
    center = matrices(row,p)
    plus = [matrices(row,p+v) for v in basis]
    minus = [matrices(row,p-v) for v in basis]
    pairs = {(i,j):matrices(row,p+basis[i]+basis[j]) for i in range(10) for j in range(i)}
    grad,hess = np.zeros(10),np.zeros((10,10))
    for idx,n in enumerate((1,-2)):
        lam,vec = np.linalg.eigh(center[idx])
        if idx==1 and u==0:
            # m_t^4 log m_t² has vanishing second derivatives at the origin.
            continue
        if min(lam)<=0:
            raise ValueError("outside the positive stop chart")
        fp = 2*lam*(np.log(lam/Q2)-1)
        slope = np.empty((len(lam),len(lam)))
        for i,j in np.ndindex(slope.shape):
            slope[i,j] = (2*log(lam[i]/Q2) if abs(lam[i]-lam[j])<1.e-10*lam[i]
                          else (fp[i]-fp[j])/(lam[i]-lam[j]))
        def rotate(mat):
            return vec.conj().T@mat@vec
        jac = [rotate((plus[i][idx]-minus[i][idx])/2) for i in range(10)]
        pref = 3*n/(32*pi*pi)
        for i in range(10):
            grad[i] += pref*fp@np.diag(jac[i]).real
            for j in range(i+1):
                second = (plus[i][idx]+minus[i][idx]-2*center[idx] if i==j else
                          pairs[i,j][idx]-plus[i][idx]-plus[j][idx]+center[idx])
                hess[i,j] += pref*(fp@np.diag(rotate(second)).real
                                   +np.sum(slope*jac[i]*jac[j].T).real)
                hess[j,i] = hess[i,j]
    return grad,hess


def visible_slice(row,z):
    """Rebuild the 98-mode tree matrix and the V150 top/stop Hessian."""
    u,d = relaxed(row,z)
    x,b = row["x"],row["ew"]["b"]
    value,force = neutral(row,z,u,d)
    local = dict(row,x=x.copy(),ew=dict(row["ew"],b=b*z))
    local["x"][6:18] *= z*z
    local["x"][18:22] *= z
    fields = background(row)
    fields[1],fields[2] = u,d
    basis = np.vstack((np.eye(49),1j*np.eye(49)))/sqrt(2)
    i,j = np.tril_indices(98,-1)
    rays = np.vstack((basis,basis[i]+basis[j]))
    origin = potential(local,fields[None,:])[0]
    step = .2*z
    def even(q):
        return potential(local,fields+q*rays)+potential(local,fields-q*rays)-2*origin
    dd = (16*even(step)-even(2*step))/(12*step**2)
    mat = np.diag(dd[:98])
    mat[i,j] = mat[j,i] = (dd[98:]-dd[i]-dd[j])/2
    grad,h = trace_response(row,u,d,z)
    a = x[11]*u*u+x[12]*d*d
    grad[8] += 2*(z*a-b*u*d)
    h[8,8] += 2*a
    h[9,9] += 2*a
    h[8,1:3] += sqrt(2)*np.array([2*z*x[11]*u-b*d,2*z*x[12]*d-b*u])
    h[9,5:7] += sqrt(2)*b*np.array([d,u])
    mat[np.ix_(HIGGS,HIGGS)] += h[:8,:8]
    return dict(vev_TeV=np.hypot(u,d),u=u,d=d,z=z,value=value,
                half_gradient=max(abs(force)),dz=grad[8],h=h,matrix=mat)
