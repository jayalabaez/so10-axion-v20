"""Dimensionless ideal-gas free energy per real degree, and its mass derivative."""

from functools import lru_cache
from math import factorial, gamma, pi

import numpy as np
from scipy.special import kv, zeta


@lru_cache(None)
def coefficients(fermion):
    """Analytic high-temperature powers after the zero mode and log terms."""
    a = 16*pi**2*np.exp(1.5-2*np.euler_gamma)
    terms = np.zeros(14)
    for i in range(3,len(terms)):
        terms[i] = ((-1)**(i+1)*zeta(2*i-3)*gamma(i-1.5)*(2*pi)**(3-2*i)
                    /((4*pi)**1.5*factorial(i)))
    if fermion:
        a /= 16
        terms *= 1-4**np.arange(len(terms))/8
    return a,terms


def gas(s,fermion=False,derivative=False):
    """F/T^4 or d(F/T^4)/d(m²/T²) for nonnegative s=m²/T².

    Fermionic free energy is negative here. No additional minus sign
    should be used in summing the species.
    """
    s = np.asarray(s,dtype=float)
    if np.any(s<0):
        raise ValueError("thermal determinant has a negative mass squared")
    result = np.zeros_like(s)
    low = s<=1
    if low.any():
        z = s[low]
        a,c = coefficients(fermion)
        log = np.log(np.maximum(z,1.e-300)/a)
        sign = 1 if fermion else -1
        if derivative:
            val = np.full_like(z,1/48) if fermion else 1/24-np.sqrt(z)/(8*pi)
            val += sign*z*(2*log+1)/(64*pi*pi)
            val += np.polynomial.polynomial.polyval(z,c[1:]*np.arange(1,len(c)))
        else:
            val = (-7*pi*pi/720+z/48 if fermion else
                   -pi*pi/90+z/24-z**1.5/(12*pi))
            val += sign*z*z*log/(64*pi*pi)
            val += np.polynomial.polynomial.polyval(z,c)
        result[low] = val
    high = (s>1)&(s<80**2)
    if high.any():
        y = np.sqrt(s[high])
        j = np.arange(1,44)[:,None]
        arg = j*y
        mask = arg<80
        summands = np.zeros_like(arg)
        summands[mask] = kv(1 if derivative else 2,arg[mask])
        if fermion:
            summands[1::2] *= -1
        if derivative:
            result[high] = y*np.sum(summands/j,axis=0)/(4*pi*pi)
        else:
            result[high] = -y*y*np.sum(summands/(j*j),axis=0)/(2*pi*pi)
    return result
