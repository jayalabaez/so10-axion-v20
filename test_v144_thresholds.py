from fractions import Fraction as F
from math import exp,log,prod

import pytest

import v144_thresholds as th


def test_weight_and_chiral_threshold_inventory():
    vector,dual,gauge,higgs = th.index_tables()
    assert vector == [1,1,1,1,0]
    assert dual == [12,10,9,10,0]
    for i in range(4):
        assert sum(row[i] for row in gauge.values()) == dual[i]
        assert sum(row[i] for row in higgs.values()) == 2
    assert [gauge[n][3] for n in range(1,7)] == [3,2,0,2,3,0]
    assert higgs[0] == [F(3,5),1,0,0,0]
    # Removing all heavy fields should recover the light b coefficients.
    light = [F(33,5),1,-3,-4,-6]
    assert [light[i]+sum(row[i] for _,_,row in th.log_terms()) for i in range(5)] == [
        F(58,5),-2,2,-4,0]


def test_nonuniform_masses_against_closed_products():
    ratios = {key:1+(i%9)/10 for i,(key,_,_) in enumerate(th.log_terms())}
    ratios["vector"] = 1.
    logs = th.logs(ratios)
    r = ratios["Phi"]
    d = ratios["H2_mirror_0"]*ratios["H2_mirror_1"]
    full = prod(ratios[f"fourteen_{i}"] for i in range(6))
    expected = 8*r**2*d*full*ratios["dual"]**10/(2**4*4**4*5**6)
    assert exp(logs[3]) == pytest.approx(expected,rel=1e-11,abs=0)
    assert exp(logs[4]) == pytest.approx(prod(v for k,v in ratios.items() if k.startswith("H3_")))
    assert exp(logs[3]-logs[1]) == pytest.approx(4*(3/5)**6*r*d)
    with pytest.raises(ValueError):
        th.logs({"dual":0})
    with pytest.raises(ValueError):
        th.logs({"nonexistent":1})


def test_full_orbits_only_and_universal_KK():
    assert th.tower_log(1) == 0
    assert th.tower_log(1.5) == pytest.approx(2*log(1.5))
    assert th.tower_log(2) == pytest.approx(4*log(2)-log(3))
    with pytest.raises(ValueError):
        th.tower_log(.8)
