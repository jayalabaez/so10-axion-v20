from math import acosh, cosh, sqrt

import pytest
from scipy.integrate import solve_ivp

from v157_transfer import scatter


def test_even_odd_against_direct_complex_wave():
    lo = .2
    row = scatter(lo,.4,points=17)
    edge = acosh(sqrt(2)/row["u"]**4)
    def k(x):
        u = (sqrt(2)/cosh(x))**.25
        return u*cosh(x),lo**2+(15*u**14-7*u**6)/8
    def rhs(x,y):
        ds,freq = k(x)
        return [ds*y[1],-ds*freq*y[0]]
    omega = sqrt(k(edge)[1])
    r = solve_ivp(rhs,(-edge,edge),[1+0j,-1j*omega],rtol=1.e-11,atol=1.e-14,method="DOP853")
    v,p = r.y[:,-1]
    assert abs((v-1j*p/omega)/2)**2==pytest.approx(row["n_lo"],rel=1.e-8)
    assert row["wronskian"]<1.e-8
    with pytest.raises(ValueError):
        scatter(-.01,1.)
