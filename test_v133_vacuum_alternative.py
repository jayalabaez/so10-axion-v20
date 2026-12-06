"""Independent checks on the crystallographic search and the hexagonal candidate."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path

import sympy as sp

from v133_vacuum_alternative import (
    adjoint_projector, build_vacuum_alternative, direct_twists, higgs_sector,
    magnetic_classes, rotating_stabilizers,
)


def test_affine_fixed_points_and_even_spin_double_obstruction():
    rotations = {
        2: -sp.eye(2),
        3: sp.Matrix([[0,-1],[1,-1]]),
        4: sp.Matrix([[0,-1],[1,0]]),
        6: sp.Matrix([[0,-1],[1,1]]),
    }
    profiles = rotating_stabilizers()
    for n,r in rotations.items():
        assert r**n == sp.eye(2)
        assert all(r**k != sp.eye(2) for k in range(1,n))
        data = profiles[str(n)]
        assert (sp.eye(2)-r).det() == data["fixed_points_of_generator"]
        assert (data["current_needed_on_spin_double"] in data["ordinary_degree_four_image"]) == (n == 3)


def test_direct_lifts_have_uncompensated_adjoint_anomaly():
    characters = list(product(range(3),repeat=2))[1:]
    seen = Counter()
    # Torus moments of each vector weight: 6Y, SU2 and SU3 quadratic
    # test diagonals, and SU3 cubic test diagonal.
    moments = [(3,1,0,0),(3,-1,0,0),(-2,0,1,1),(-2,0,-1,1),(-2,0,0,-2)]
    for weak,color in product(characters,repeat=2):
        if (weak[0]*color[1]-weak[1]*color[0]) % 3 == 0:
            continue
        vector = [((0,0),(0,0,0,0))]
        for char,moment in zip([weak,weak,color,color,color],moments,strict=True):
            for sign in (-1,1):
                vector.append((tuple(sign*k for k in char),tuple(sign*k for k in moment)))
        trace = a2 = a3 = cubic = Fraction(0)
        for ((a,m1),(b,m2)) in combinations(vector,2):
            if tuple((x+y)%3 for x,y in zip(a,b,strict=True)) != (2,0):
                continue
            y6,u,v,t = (x+y for x,y in zip(m1,m2,strict=True))
            y = Fraction(y6,6)
            trace += y
            a2 += y*u*u/4
            a3 += y*v*v/4
            cubic -= Fraction(t**3,6)
        d1,d3 = trace-4*a2-6*a3, a3+cubic/6
        assert abs(d1) == 1 or abs(d3) == Fraction(1,2)
        seen[abs(d3)] += 1
    assert seen == {0:12,Fraction(1,2):36}
    census,minimum = direct_twists()
    assert sorted(census.values()) == [12,12,24]
    assert minimum == 2


def test_site_thom_identity_and_tensor_source():
    # E_i restricts at i to the oriented normal and vanishes at disjoint sites.
    restrictions = sp.eye(3)
    coefficients = sp.Matrix([1,1,-2])
    assert sum(coefficients) == 0
    assert (restrictions*coefficients).applyfunc(lambda x:x%3) == sp.ones(3,1)
    # Distinct N,d restrictions distinguish all nine torsion classes.
    assert len({tuple((a+j*b)%3 for j in range(3)) for a,b in product(range(3),repeat=2)}) == 9
    f,n = sp.symbols("f n")
    assert magnetic_classes(False) == (2*f*n+n*n,2*f*n+n*n)
    assert magnetic_classes(True) == (2*f*n,2*f*n)
    assert [int((2+b*2)%3) for b in (2,-1)] == [0,0]


def test_enhanced_projectors_and_the_wall_hessian():
    assert sum(adjoint_projector((0,0),(1,1),(0,0)).values()) == 19
    assert adjoint_projector((0,0),(1,1),(2,0)) == {}
    assert [(m,s) for m in range(3) for s in (1,-1) if (m if s == 1 else -1-m)%3 == 0] == [(0,1),(2,-1)]
    j = sp.Matrix([[0,-1],[1,0]])
    h = sp.diag(j,j,0)
    assert h.eigenvals() == {sp.I:2,-sp.I:2,0:1}
    basis = []
    for a,b in combinations(range(5),2):
        g = sp.zeros(5)
        g[a,b],g[b,a] = 1,-1
        tangent = g*h-h*g
        assert tangent+tangent*h*h+h*tangent*h+h*h*tangent == sp.zeros(5)
        basis.append(tangent.reshape(25,1))
    data = higgs_sector()
    assert sp.Matrix.hstack(*basis).rank() == data["broken_generators"] == 6
    assert data["adjoint_hessian_rank_out_of_10"] == 4
    assert data["bilinear_rank_out_of_5"] == 3
    assert data["adjoint_F_zero"] and data["adjoint_D_zero"]


def test_alternative_is_bound_to_v132_and_scoped():
    path = next(Path(__file__).resolve().parent.glob("SUSY_V132_BULK*.json"))
    parent = json.loads(path.read_text(encoding="utf-8"))
    data = build_vacuum_alternative(parent)
    assert data["parent_core"] == parent["core_sha256"]
    assert data["pure_fixed_charges_with_zero_flux"] == [0]*3
    assert data["corrected_integral_Y1_Y2"] == ["2*f*n"]*2
    assert "zero-mode truncation" in data["rigid_higgs"]["mass_check"]
