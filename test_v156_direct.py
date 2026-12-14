import numpy as np
import pytest
from scipy.linalg import eigh

from v156_direct import light_state


def test_generalized_eigenmodes_and_decoupling():
    for eps in (-.2,0.,1.e-6,.008):
        m,a,p = light_state(1.,8.,eps)
        k = np.array([[1.,eps],[eps,1.]])
        eig,u = eigh(np.diag([1.,64.]),k)
        assert m*m==pytest.approx(eig[0])
        np.testing.assert_allclose([a,p],u[:,0]*np.sign(u[0,0]),atol=1.e-14)
        assert p*64==pytest.approx(m*m*(p+eps*a))
    for eps in (-1.,1.):
        with pytest.raises(ValueError):
            light_state(1.,8.,eps)
