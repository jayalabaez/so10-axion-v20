from math import log

import pytest

from v162_clock import point
from v162_history import dust,invariant,vacuum


def test_charge_integral_on_both_vacuum_branches():
    for start in (.95,1.05):
        r = vacuum(start,.5)
        assert r["minimum_sound_squared"]>0
        for n,u in r["track"]:
            assert invariant(u,.5)-invariant(start,.5)==pytest.approx(3*n,abs=1.e-9)
            assert (start-1)*(u-1)>0


def test_sound_boundary_from_the_independent_algebraic_root():
    b,r0 = .5,.315/.685
    r = dust(b,r0)
    assert .12109<r["z_limit"]<.12110
    for q in r["track"]:
        assert q["u"]==pytest.approx(q["u_from_charge"],abs=2.e-11)
        assert q["kinetic"]>.23
    end = r["track"][-1]
    k = end["kinetic"]
    rho = (6*b-4*k-2*k*k)/3
    assert log(rho/r0)/3==pytest.approx(log(1+r["z_limit"]),abs=1.e-11)
    assert point(end["u"],b,3*rho+.001)["sound_squared"]<0


def test_zero_charge_screens_dust():
    q = point(1,.5,3*.315/.685)
    assert q["u_prime"]==0 and q["s_prime"]>0
    assert q["sound_squared"]<0
