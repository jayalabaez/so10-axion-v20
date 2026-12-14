"""Identical scalar pairs into two real or two imaginary X fluctuations.

Use the rigid tree amplitudes with both exchange diagrams. The final X
fluctuations are massless at tree level. Keep each incoming eigenstate
separately, without a mixed initial state.
"""

from functools import lru_cache
from math import pi, sqrt

import numpy as np
from scipy.interpolate import RectBivariateSpline
from scipy.special import kve, roots_legendre


def vertices(m,x):
    """Mass eigenvalues and vertices for S_i S_i -> R R or I I."""
    h,b = m.h,m.m
    blocks = [np.linalg.eigh(np.array([[b*b+(h*x)**2+shift,-b*h*x],
                                       [-b*h*x,b*b]])) for shift in (h,-h)]
    real = np.array([[-2*h*h*x,h*b],[h*b,0.]])/sqrt(2)
    imag = h*b*np.array([[0.,1.],[-1.,0.]])/sqrt(2)
    for i,(e,u) in enumerate(blocks):
        other,v = blocks[1-i]
        for j in (1,0):
            yield dict(m2=e[j],contact=h*h*u[0,j]**2,
                       rr=(e,(u[:,j]@real@u)**2),ii=(other,(u[:,j]@imag@v)**2))


@lru_cache(None)
def nodes(order):
    # sqrt(w-2z) smooths the pair threshold. Cubic angular spacing
    # resolves light exchange near forward and backward scattering.
    a,w = roots_legendre(order)
    v = (a+1)/2
    return (sqrt(44)*v)[:,None],(sqrt(44)*w/2)[:,None],v**3,1.5*w*v**2


def average(vertex,t,order=32,contact_only=False):
    """T² <sigma v_Moller> in the Maxwell-Boltzmann approximation."""
    m2 = vertex["m2"]
    z = sqrt(m2)/t
    u,wu,v,wv = nodes(order)
    w = 2*z+u*u
    beta = np.sqrt(1-(2*z/w)**2)
    forward = m2*(1-beta)/(1+beta)
    scale = .5*(w*t)**2*beta
    a,b = forward+scale*v,forward+scale*(2-v)
    amp2 = 0.
    for final in ("rr","ii"):
        amp = vertex["contact"]
        if not contact_only:
            for q,g2 in zip(*vertex[final]):
                amp = amp-g2*(1/(a+q)+1/(b+q))
        amp2 = amp2+amp*amp
    kernel = w*w*beta*kve(1,w)*np.exp(-u*u)*2*u
    return np.sum(wu*kernel*amp2*wv)/(128*pi*z**4*kve(2,z)**2)


class PairTable:
    """Interpolate positive dimensionless rates on the trajectory chart."""
    def __init__(self,m,nx=112,nt=22,order=32):
        x = np.geomspace(.001,220.,nx)
        t = np.geomspace(.078,.87,nt)
        logs = np.log([[[average(v,temp,order) for temp in t] for v in vertices(m,r)]
                       for r in x])
        self.splines = [RectBivariateSpline(np.log(x),np.log(t),logs[:,i,:]) for i in range(4)]

    def __call__(self,x,t):
        if not (.001<=x<=220 and .078<=t<=.87):
            raise ValueError("outside scalar cross section chart")
        return np.exp([f.ev(np.log(x),np.log(t)) for f in self.splines])
