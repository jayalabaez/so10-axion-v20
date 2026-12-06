from math import gcd

import pytest

from v133_finite_lift import cyclic_restriction


def test_cyclic_cohomology_and_geometric_image():
    for k in range(1,257):
        result = cyclic_restriction(k)
        n = 8*k
        image = list(range(0,n,gcd(n,4*k*k)))
        assert result["effective_image"] == image
        assert result["ordinary_balance"] == (k % 4 == 0)
        assert (result["source"] == 0) == (k % 4 == 0)
    with pytest.raises(ValueError):
        cyclic_restriction(0)


def test_cover_relations_without_a_section():
    elements = [(a,b) for a in range(32) for b in range(2)]
    project = lambda a,b: (a+4*b)%8
    assert {project(a,b) for a,b in elements} == set(range(8))
    assert project(0,1) == 4
    assert {(a,b) for a,b in elements if project(a,b) == 0} == {(4*j,j%2) for j in range(8)}
    assert all(8*a%32 != 0 for a,b in elements if project(a,b) == 1)
