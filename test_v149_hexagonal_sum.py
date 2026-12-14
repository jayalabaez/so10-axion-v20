from math import exp, pi, sqrt

import mpmath as mp
import pytest
from scipy.integrate import quad
from scipy.special import k0

from v149_hexagonal_sum import integral, kernel, shape, shells, split_weight, winding


def test_messenger_shape_and_sum_rule():
    for y in (.02,.1,.5,5,50):
        expected = quad(lambda x:y**4*x*(1-x)/(1+y*y*x*(1-x))**2,0,1)[0]
        assert shape(y)==pytest.approx(expected,rel=1.e-10)
    # The general gauge mediation soft scalar sum rule in this normalization.
    assert quad(lambda v:2*shape(exp(v))*exp(-2*v),-20,20)[0]==pytest.approx(1,abs=1.e-10)
    with mp.workdps(60):
        for t in (mp.mpf(".001"),mp.mpf(".07"),mp.mpf(".5")):
            u = t*(1-t)
            assert mp.almosteq(split_weight(1,t),-4*u)
            assert mp.almosteq(split_weight(2,t),-4*u*u)
            for j in range(2,32):
                assert abs(split_weight(j,t))<=40*j*u


def test_winding_against_proper_time_and_direct_quadrature():
    assert kernel(1.e-9)==pytest.approx(1)
    for x in (.8,1.1,1.5):
        direct = sqrt(3)*x*x/(4*pi)*sum(n*k0(x*sqrt(q)) for q,n in shells(4200))
        assert kernel(x)==pytest.approx(direct,abs=1.e-13)
    with mp.workdps(55):
        for t in (mp.mpf("1e-5"),mp.mpf(".0008")):
            assert abs(integral(float(t))-winding(t))<mp.mpf("1e-9")
            for j in (1,2):
                derivative = mp.diff(lambda v:winding(t*mp.exp(v)),0,j)
                assert mp.almosteq(derivative,winding(t,j))
        with pytest.raises(ValueError):
            winding(mp.mpf(".1"))
