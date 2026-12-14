"""V155. Massive two-body production with two light initial particles.

Use the goldstino limit of hep-ph/0610160, Eqs. (1), (3), (5), (7).
The spin, internal-state and identical-particle factors are included after
angular integration. No massless high-temperature inclusive rate is added.
"""

from functools import lru_cache
from math import pi

import numpy as np
from scipy.special import kv, roots_legendre

from v155_thresholds import MULT


@lru_cache(None)
def nodes(n):
    a,w = roots_legendre(n)
    x = (a+1)/2
    # v=(1-cos theta)/2. Resolve both forward and backward endpoints.
    angle = np.r_[x**3/2,1-x**3/2]
    angular_weight = np.tile(3*x*x*w/4,2)
    return angle,angular_weight,55*x,55*w/2


def kernel(channel,g,q,v):
    """Dimensionless matrix element after removing g_i² s²/F² and traces.

    g=m_gaugino²/s, q=m_sfermion²/s. t,u below are divided by s.
    """
    gap = 1-(q if channel=="fg" else g)
    t,u = -gap*v,-gap*(1-v)
    if channel=="gg":
        poly = (t*u*(t*t+u*u)-g*(t**3+6*t*u*(t+u)+u**3)
                +2*g*g*(2*t*t+7*t*u+2*u*u)-5*g**3*(t+u))
        return g*t*u*poly/((t-g)*(u-g))**2
    if channel=="ff":
        return (g*(2*t*u-g*(t+u))+q*q*(t*(t-g)/(t-q)**2+u*(u-g)/(u-q)**2)
                +2*g*q*(-2*t*u+q*(t+u))/((t-q)*(u-q)))
    if channel=="fg":
        return (-u)*(q*q*(t*t+q*q)/(t-q)**2+g*(t*u+g)/(u-g)**2
                     -2*g*q*q/((t-q)*(u-g)))
    raise ValueError("unknown production channel")


def density(channel,mg,mq,temperatures,n=28):
    """MB gamma/T^4 before multiplying by g_i², traces and 1/F²."""
    t = np.atleast_1d(temperatures)
    final = mq if channel=="fg" else mg
    out = np.zeros(len(t))
    use = final/t<75
    if not use.any():
        return out
    v,w,x,dx = nodes(n)
    temp = t[use,None]
    energy = final/temp+x
    s = (temp*energy)**2
    g,q = (mg*mg/s)[...,None],(mq*mq/s)[...,None]
    angular = kernel(channel,g,q,v)
    if np.min(angular)<-1.e-13:
        raise ArithmeticError("negative angular kernel")
    # sigma=(1-m_final²/s) integral dv |M|²/(16 pi s).
    cross = (s-final**2)*np.sum(angular*w,axis=-1)/(16*pi)
    out[use] = t[use]**2*np.sum(energy**4*kv(1,energy)*cross*dx,axis=1)/(16*pi**4)
    return out


def rates(spec,t,n=28):
    """Return gamma/T^4 with axes temperature, gauge factor, channel."""
    result = np.zeros((np.size(t),3,3))
    for i,(mg,adj,dim) in enumerate(zip(spec.gaugino,(0,2,3),(1,3,8))):
        if adj:
            result[:,i,0] = 2*dim*adj*density("gg",mg,0.,t,n)
        for mq,d,c in zip(spec.sfermion,MULT,spec.casimir[:,i]):
            if c:
                result[:,i,1] += 2*d*c*density("ff",mg,mq,t,n)
                result[:,i,2] += 4*d*c*density("fg",mg,mq,t,n)
        result[:,i,:] *= spec.g2[i]/spec.f**2
    return result
