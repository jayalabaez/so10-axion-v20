from math import sqrt

import pytest

from v160_inflation import crossing,sphere
from v156_inflation import V


def test_spherical_threshold_and_crossing():
    x = sqrt(2/(3*sqrt(3)))
    below,above = [sphere(x+sign*.0001,1.e-5) for sign in (-1,1)]
    assert below["collapse"] and not above["collapse"]
    assert max(row["invariant_drift"] for row in (below,above))<1.e-7
    with pytest.raises(ValueError):
        sphere(0.,.01)
    assert crossing(0.,1.,.999/V)
    assert not crossing(0.,1.,1.001/V)
