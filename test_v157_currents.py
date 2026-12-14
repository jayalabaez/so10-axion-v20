import mpmath as mp
import pytest

from v157_currents import Extended, X


class Baseline:
    site = 0
    p = 0
    extra = [(1,0),(.5,0)]
    slopes = [0,0]
    weights = [1.]*(X+1)


def test_current_changes_neither_parent_nor_the_other_metric():
    m = Baseline()
    m.__dict__.update({name:getattr(m,name) for name in ("site","p","extra","slopes","weights")})
    test = Extended(m,[mp.mpf(".01"),0],.03)
    assert test.weights[X]==pytest.approx(1.03)
    assert m.weights[X]==1
    assert sum(changed!=old for changed,old in zip(test.weights,m.weights))==1
    m.p = 1
    with pytest.raises(ValueError):
        Extended(m,[0,0])
