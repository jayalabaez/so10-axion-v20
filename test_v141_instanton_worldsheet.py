from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product

import pytest
import sympy as sp

import v141_instanton_worldsheet as sheet


def test_regular_one_instanton():
    result = sheet.one_instanton()
    q = sp.Matrix(result["q_rows"]).applyfunc(sp.sympify)
    assert q*q.T == sp.zeros(2)
    assert q*q.H == 2*sp.eye(2)
    assert result["complex_dimension_with_translations"] == 18


def test_independent_cartan_weights_including_sp_gauge():
    # Direct sum of squared fermion weights in a nonzero Cartan background.
    # Real fields give one quarter of the signed sum of squares.
    for n in range(1,5):
        sp_weights = [s*i for i in range(1,n+1) for s in (1,-1)]
        sym = [x+y for x,y in combinations_with_replacement(sp_weights,2)]
        anti = [x+y for x,y in combinations(sp_weights,2)]
        so_weights = [0]+[s*i for i in range(1,6) for s in (1,-1)]
        for l,r,u,det,t in [(2,3,-2,4,1),(0,0,0,0,0),(-3,5,4,0,-2)]:
            flavors = [s*f for f in (3*det-t,2*det,3*det+t) for s in (1,-1)]
            def index(*weights):
                return sum(sum(w)**2 for w in product(*weights))
            total = (index(sym,[r,-r],[u,-u])+index(sp_weights,flavors)
                     -index(anti,[l,-l],[u,-u])-index(sp_weights,so_weights,[u,-u]))
            expected = sheet.sheet_polynomial().subs({
                sheet.k:n,sheet.left:-l*l,sheet.right:-r*r,sheet.internal:-u*u,
                sheet.gravity:0,sheet.vector:55,sheet.h:det,sheet.tau:t})
            assert expected == sp.Rational(total,4)


def test_inflow_sensitive_to_fermion_twists_and_quotient():
    sources = [str(sp.expand(z-4*sheet.d**2)) for z in sheet.smooth.source(sheet.h,sheet.ell)]
    control = [[0,0],[1,1],[2,2]]
    result = sheet.inflow_certificate(sources,[3,2,3],[-1,0,1],control)
    assert result["Sp_gauge_coefficient"] == 0
    assert result["signed_complex_rank"] == "-12*k"
    assert result["free_part_difference"] == "-3*k*tau**2"
    with pytest.raises(ValueError):
        sheet.inflow_certificate(sources,[3,2,3],[0,0,0],control)
    with pytest.raises(ValueError):
        sheet.electric_inflow(sources[::-1])
    with pytest.raises(ValueError):
        sheet.inflow_certificate(sources,[3,2,3],[-1,0,1],[[0,0]])


def test_lens_holonomies_and_multiple_strings():
    for n,j,h in product(range(1,8),range(-3,4),range(3)):
        assert sheet.lens_turns(n,j,h) == Fraction(-4*n*j*j,3)%1
    assert sheet.lens_turns(1,1,0,twists=(0,0,0)) != sheet.lens_turns(1,1,0)
    with pytest.raises(ValueError):
        sheet.lens_turns(0,0,0)


def test_wrapped_fermions_and_horizontal_phase():
    result = sheet.wrapped_certificate((3,2,3),(-1,0,1))
    assert result["right_tangent_after_quotient"] == "18*k"
    assert result["left_Fermi"] == "4*k"
    assert result["total_determinant_charge"] == "0"
    assert result["horizontal_weight"] == "-14*k"
    with pytest.raises(ValueError):
        sheet.wrapped_certificate((3,2,3),(-1,1,0))
