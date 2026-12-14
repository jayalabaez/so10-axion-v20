import numpy as np
import pytest

from v163_evolution import forced,integrate,state


def test_equilibrium_and_linearized_free_modes():
    center = np.array([-.5,0.,0.,0.])
    p = state(center,3)
    assert p["u"]==1 and p["shifted"]==.875
    assert max(abs(p["slope"]))==0
    def slope(dx):
        return state(center+dx,3)["slope"][:3]
    h = 1.e-6
    jac = np.stack([(slope(d)-slope(-d))/(2*h) for d in h*np.eye(4)[:3]],axis=1)
    assert np.poly(jac)==pytest.approx(np.polymul([1,3],[1,3,3.6]),abs=1.e-7)


def test_dust_charge_and_radiation_limit():
    dust = integrate(forced(1.e-5,3),3,.4)
    charge = integrate(forced(1.e-5,3,1.e-5/6),3,.4)
    radiation = integrate(forced(1.e-5,4),4,.4)
    assert abs(dust[-1]["response"])<1.e-5
    assert charge[-1]["response"]==pytest.approx(1,abs=1.e-5)
    assert radiation[-1]["response"]==pytest.approx(-2/19,abs=1.e-5)


def test_dilution_sign_and_constraint_checks():
    for q in (-.005,.005):
        t = integrate([-.5,0.,q,.001],3,2.)
        assert min(min(r["kinetic"],r["gradient"]) for r in t)>0
    with pytest.raises(ValueError):
        state([-.5,0.,-2.,0.],3)
