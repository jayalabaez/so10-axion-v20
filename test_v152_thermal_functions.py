from math import exp, log1p, pi, sqrt

import numpy as np
import pytest
from scipy.integrate import quad

from v152_thermal_functions import gas


@pytest.mark.parametrize("fermion",[False,True])
@pytest.mark.parametrize("derivative",[False,True])
def test_against_independent_momentum_integrals(fermion,derivative):
    sign = -1 if fermion else 1
    s = np.array([0.,.01,.9,1.,1.00001,4.,100.,8100.])
    def integral(m2):
        def kernel(q):
            energy = sqrt(q*q+m2)
            if derivative:
                return q*q/(2*energy*(exp(energy)-sign))
            return sign*q*q*log1p(-sign*exp(-energy))
        return quad(kernel,0,100,epsabs=1.e-13,epsrel=1.e-13)[0]/(2*pi*pi)
    np.testing.assert_allclose(gas(s,fermion,derivative),[integral(v) for v in s],
                               atol=3.e-15,rtol=1.e-12)


def test_bose_fermi_relation_and_domain():
    s = np.geomspace(1.e-6,200,70)
    np.testing.assert_allclose(gas(s,True),gas(s)-gas(4*s)/8,atol=1.e-15)
    with pytest.raises(ValueError):
        gas(-1.e-15)
