from fractions import Fraction

import pytest
import sympy as sp

import susy_v139_branched_tensor_response_audit as audit
import v139_hexagonal_eta as eta


@pytest.fixture(scope="module")
def packet():
    return audit.load_parent()["wall_sector"]["per_site_representations"]


def test_lens_spectra_against_linking_and_index(packet):
    assert eta.lens_five_characters() == [0,Fraction(-1,9),Fraction(1,9)]
    assert eta.pure_lens_fermions(packet) == [0,Fraction(1,3),Fraction(2,3)]
    for j in range(-3,4):
        for degree in range(-3,4):
            assert eta.sphere_lens_fermions(packet,j,degree) == audit.tensor.branched_lens_probe(j,degree)


def test_reduction_and_cubic_wall_term(packet):
    a,h,ell,lam = eta.a,eta.h,eta.ell,eta.lam
    difference = sp.expand(2*(eta.fermion_reduction(packet)-eta.tensor_reduction()))
    assert difference == 306*a**3-24*a*ell-2076*a*h**2+63*a*lam
    # The three wall contributions sum to a nonzero third of a turn.
    xi = eta.lens_five_characters()
    site = 11*xi[-1]+sum(count*xi[r%3] for r,_,count in eta.wall_rows(packet))
    assert 3*site%1 == Fraction(1,3)
    assert 9*site%1 == 0
