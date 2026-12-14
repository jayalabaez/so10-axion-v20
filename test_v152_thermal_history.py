import json
from math import pi

import numpy as np
import pytest

import susy_v150_visible_and_hidden_stability_audit as previous
from v152_hot_messengers import Bath
from v152_thermal_history import ADJ, CAS, DIM, INDEX, MULT, TRACE, Plasma


@pytest.fixture(scope="module")
def plasma():
    data = json.loads(previous.OUT_JSON.read_text(encoding="utf-8"))
    return Plasma(Bath(data),data)


def test_fixed_uv_pressure_response(plasma):
    np.testing.assert_allclose(TRACE-3*ADJ,[6.6,1,-3])
    np.testing.assert_allclose(INDEX,[8.4,10,6])
    def free(ell):
        s = 8*pi*pi/plasma.couplings(.75)-INDEX*ell
        g2 = 8*pi*pi/s
        f2 = DIM@((ADJ+3*TRACE)*g2)/64
        elec = -DIM@(((ADJ+TRACE)*g2/2)**1.5)/(12*pi)
        scalar = -2*MULT@((CAS@g2/2)**1.5)/(12*pi)
        return np.array([f2,f2+elec,f2+elec+scalar])
    c = plasma.response(.75)
    refs = [c["leading"],c["with_electric"],c["with_gauge_rings"]]
    eps = 1.e-4
    np.testing.assert_allclose((free(eps)-free(-eps))/(2*eps),refs,atol=2.e-10)
    assert refs[0]>.10 and refs[1]<.02 and refs[2]<0


def test_two_folds_and_intervening_slope(plasma):
    lower,upper = plasma.gap()["folds"]
    assert .64<lower["t"]<.65 and .83<upper["t"]<.84
    for row in (lower,upper):
        c,x = plasma.critical(row["t"],size=800)
        assert abs(c-row["c"])<1.e-8 and abs(x-row["x"])<.001
        t = row["t"]
        def grad(r):
            return plasma.m.potential(r,t,True,log_coeff=c)
        assert abs(grad(x))<1.e-11 and grad(x+.05)<0 and grad(x-.05)<0
    grid = np.r_[np.linspace(0,4,500),np.linspace(4,200,1201)]
    for t in np.linspace(.646,.834,12):
        c = plasma.response(t)["leading"]
        assert max(plasma.m.potential(grid,t,True,log_coeff=c))<0
    for t in (.644,.835):
        c = plasma.response(t)["leading"]
        assert len(plasma.m.roots(t,log_coeff=c))==2


def test_light_endpoint_and_decoupling(plasma):
    crossings = plasma.instabilities()
    assert all(c["t"]<c["vector_only_t"] for c in crossings)
    assert crossings[0]["t"]>1.5>crossings[1]["t"]>crossings[2]["t"]
    assert all(plasma.couplings(.75,True)<plasma.couplings(.75))
    r = plasma.freeze_test(10)
    a,b = r["comparisons"]
    assert a["max_sampled_derivative"]<0 and 18<b["restoring_zeros"][0]<19
    assert r["vacuum_width_min_over_H"]>1.e5
