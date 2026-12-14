import pytest

from v162_clock import exact,point


def test_symbolic_coefficients_and_late_point():
    assert exact()["attractor_slope"]==-3
    for b in (.04,.25,.5,.99):
        q = point(1,b)
        assert q["healthy"] and q["kinetic"]==pytest.approx(b)
        assert q["sound_squared"]==pytest.approx((1-b)/(3*b))
        assert q["u_prime"]==0
        assert point(1,b,2*b*(1-b))["sound_squared"]==pytest.approx(0,abs=1.e-12)


def test_unreduced_friedmann_and_current_derivatives():
    for u,b,p in ((.9,.4,.5),(1,.7,2),(1.3,.42,.51),(3,.5,31)):
        q = point(u,b,p)
        assert 2*(u-b)*q["u_prime"]==pytest.approx(2*b*q["s_prime"]-p,abs=1.e-12)
        assert q["u_prime"]+(u-1)*(3-q["s_prime"])==pytest.approx(0,abs=1.e-12)
        assert q["sound_squared"]==pytest.approx((4*u-3-b-u*q["s_prime"])/(3*(1+b-u)))


def test_instability_and_singular_boundary():
    for b in (.01,.25,.5,.9999):
        assert not point(2,b)["healthy"]
        assert not point(1+.9*b,b,6)["healthy"]
    with pytest.raises(ValueError,match="vanishing"):
        point(1.5,.5)
    with pytest.raises(ValueError):
        point(0,.25)
