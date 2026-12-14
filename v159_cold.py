"""Cold flavor instability in a specified sudden mass quench."""

from math import pi,sqrt

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

from v155_reheating import H_INITIAL


def growth(s,mass_ratio,cut=1.,moment=0):
    """Dimensionless change of the variance of Re C, in units of mu²."""
    if mass_ratio<=0 or s<0 or not 0<cut<=1:
        raise ValueError("invalid pre-quench mass, time or band")
    def integrand(q):
        w = sqrt(q*q+mass_ratio**2)
        k = sqrt(1-q*q)
        f = np.sinh(s*k)/k if k else s
        return q**(2+moment)*(1+mass_ratio**2)*f*f/(8*pi**2*w)
    value,error = quad(integrand,0,cut,epsabs=1.e-14,epsrel=1.e-11)
    if error>1.e-9*max(1.,value):
        raise ArithmeticError("unstable band quadrature")
    return value


def cold(parent):
    v = parent["vacuum"]
    lam,k,u = v["lam"],v["kappa"],v["u_GeV"]
    mu = sqrt(2)*lam*u
    rows = []
    for ratio in (.5,1.,2.):
        s = brentq(lambda s:growth(s,ratio)*mu**2-.01*u*u,0.,10.)
        q = sqrt(growth(s,ratio,moment=2)/growth(s,ratio))
        rows.append(dict(initial_mass_over_mu=ratio,mu_t=s,H0_t=H_INITIAL*s/mu,
                         rms_momentum_GeV=q*mu,subhorizon=q*mu/H_INITIAL))
    return dict(mu_GeV=mu,quench=rows,
                T_to_remove_instability_GeV=mu/k,barrier_GeV4=lam**2*u**4,
                kink_tension_GeV3=8*lam*u**3/3)
