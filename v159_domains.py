"""Finite-band real C dynamics in a conditional cold quench, in units of mu."""

from math import pi,sqrt

import numpy as np
from scipy.fft import fftfreq,fftn,irfftn,rfftfreq,rfftn
from scipy.signal import resample

from v155_reheating import H_INITIAL


def seeds(n,fundamental,seed,lam):
    """Identical Fourier series below q=1 on all grids of a given volume."""
    b = fundamental
    if n*b/2<=1 or b<=0:
        raise ValueError("grid cannot carry the band")
    signed = fftfreq(n)*n
    x,y,z = np.meshgrid(signed,signed,rfftfreq(n)*n,sparse=True,indexing="ij")
    q2 = b*b*(x*x+y*y+z*z)
    mask = (q2>0)&(q2<1.-1.e-12)
    side = 2*int(1/b)+1
    a = np.rint(signed).astype(int)%side
    index = np.ix_(a,a,np.arange(n//2+1)%side)
    rng = np.random.default_rng(seed)
    omega = np.sqrt(1+q2)
    scale = n**3*sqrt(2)*lam/2*(b/(2*pi))**1.5
    def white():
        return scale*fftn(rng.normal(size=(side,)*3),norm="ortho")[index]*mask
    shape = (n,n,n)
    return (irfftn(white()/np.sqrt(omega),s=shape),
            irfftn(white()*np.sqrt(omega),s=shape),q2)


def run(lam,n=32,b=.25,seed=159,mean=0.,step=.04,record=False):
    """Fourth order symmetric composition. The box is small compared to H^-1."""
    c,v,q2 = seeds(n,b,seed,lam)
    c += mean
    slices = []
    def lap(x):
        return irfftn(-q2*rfftn(x),s=x.shape)
    def stats(s):
        if record and s in (2,6,12):
            # Fourier interpolation only for viewing. Fractions use the
            # original three-dimensional array at each time.
            plane = resample(resample(c[:,:,0],96,axis=0),96,axis=1)
            levels = np.clip(np.rint(4*plane)+4,0,8).astype(int)
            slices.append(dict(s=s,rows=["".join(map(str,row)) for row in levels]))
        K,G = 2*np.mean(v*v),-2*np.mean(c*lap(c))
        U = np.mean((1-c*c)**2)
        freq = abs(fftfreq(n)*n)
        outer = np.maximum(np.maximum(freq[:,None,None],freq[None,:,None]),freq[None,None,:n//2+1])>n/3
        power = (abs(rfftn(v))**2+q2*abs(rfftn(c))**2)
        power[:,:,1:-1] *= 2
        return dict(s=s,mean=c.mean(),sigma=c.std(),positive=np.mean(c>.5),
                    negative=np.mean(c<-.5),K=K,G=G,U=U,total=K+G+U,
                    outer=power[outer].sum()/power.sum())
    rows = [stats(0.)]
    a = 1/(2-2**(1/3))
    interval = round(2/step)
    if abs(step*interval-2)>1.e-10:
        raise ValueError("sample every two units")
    for i in range(6*interval):
        for delta in (a*step,(1-2*a)*step,a*step):
            c += (.5*delta)*v
            v += delta*(lap(c)+c*(1-c*c))
            c += (.5*delta)*v
        if (i+1)%interval==0:
            rows.append(stats((i+1)*step))
    drift = max(abs(row["total"]-rows[0]["total"]) for row in rows)
    return dict(n=n,b=b,step=step,seed=seed,offset=mean,drift=drift,rows=rows,slices=slices)


def investigate(parent):
    v = parent["vacuum"]
    trials = [run(v["lam"],**kw) for kw in
              ({},{"n":48,"record":True},{"step":.02},{"seed":91},{"n":48,"b":.2},{"mean":.25})]
    return dict(runs=trials,H0_t=12*H_INITIAL/(sqrt(2)*v["lam"]*v["u_GeV"]))
