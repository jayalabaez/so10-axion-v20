import numpy as np
import pytest
from scipy.integrate import simpson

from v159_cold import growth


def test_unstable_mode_norm():
    # Direct complex mode evolution for the canonical real scalar.
    q = np.linspace(0,1,3001)
    w,k = np.sqrt(q*q+1.),np.sqrt(1-q*q)
    y = np.cosh(2*k)-1j*w*2*np.sinc(2j*k/np.pi)
    var = simpson(q**2*(abs(y)**2-1)/w,x=q)/(8*np.pi**2)
    assert growth(2.,1.)==pytest.approx(var,rel=1.e-11)
    with pytest.raises(ValueError):
        growth(-1.,1.)
