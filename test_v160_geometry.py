import numpy as np
import pytest

from v160_geometry import coverage


def test_clearance_with_periodic_planar_domains():
    x = (np.arange(16)+.5)/16
    field = np.sin(2*np.pi*x[:,None,None])*np.ones((1,16,16))
    data = coverage(field,1.,[.05,.15,.26],levels=2,power=13)
    for r in data["radii"]:
        exact = max(0.,1-4*r["radius"])
        assert r["clear_lower"]<=exact<=r["clear_upper"]
    with pytest.raises(ValueError):
        coverage(np.ones((4,4,4)),1.,[.1])
