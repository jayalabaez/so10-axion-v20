from math import log

import numpy as np

from v163_action import principal
from v163_era import audit,certificate


def test_duration_caps():
    b = certificate()
    assert .95<b["nonpositive_N"]<.96
    assert 1.66<b["positive_small_N"]<1.67
    assert 1.05<b["positive_large_N"]<1.06
    assert all(r["duration_N"]>2.1 for r in audit()["examples"])
    assert b["maximum_N"]<log(51/6)


def test_open_interval_controls():
    rng = np.random.default_rng(163)
    passed = 0
    for z,lam,y,b in rng.uniform([.001,-1.22,-1.,.001],[2.2,1.22,1.,.24],(10000,4)):
        q = principal(z,lam,y,b,1.45,2.8)
        if q["healthy"]:
            passed += 1
            assert -1.1<lam*y<.7 and z<2.1
            if q["clock_charge"]>0:
                assert z<.5 or z>.94
    assert passed>5


def test_both_charge_signs_locally_admitted():
    for b in (.02999,.03001):
        p = principal(.01,.5,0.,b,1.5,3.)
        assert p["healthy"]
        assert (p["clock_charge"]>0)==(b<.03)
