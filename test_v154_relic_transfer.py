from math import exp, pi, sqrt

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.special import kv

from susy_v153_coupled_cooling_audit import inputs
from v152_hot_messengers import Bath
import v154_relic_transfer as late


def test_inverse_sources_bounded():
    mass,width = 1.86e9,1.1e-6
    def integrand(z):
        phi = 8*z*z*kv(2,z)/(2*pi**2)
        cap = 16*sqrt(pi*z)/mass**2
        return (width*z*phi+mass**3*cap*phi**2/z**2)/(late.RAD*mass**2)
    for z in (23.,100.):
        val = quad(integrand,z,500,epsabs=1.e-70)[0]
        assert 0<val<late.sources(z,mass,width)<1.1*val


def test_goldstino_budget_and_relativistic_normalization():
    _,data = inputs()
    m = Bath(data)
    moment = quad(lambda z:z**3*kv(1,z),0,np.inf)[0]
    assert moment==pytest.approx(3*pi/2)
    density = quad(lambda z:z*z/(exp(z)+1),0,100)[0]/pi**2
    budget = late.goldstino(m,data,{"cooling":{"late":{"DM_budget_GeV":4.4e-10}}})
    assert density/late.ENTROPY==pytest.approx(budget["thermal_yield"])
    assert 8.e5<budget["thermal_budget_ratio"]<9.e5
    low,mid,high = budget["decay_controls"]
    assert low["budget_ratio"]<.01<1<mid["budget_ratio"]<high["budget_ratio"]
