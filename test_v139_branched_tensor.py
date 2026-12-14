from fractions import Fraction
from itertools import product

import sympy as sp

import v139_branched_tensor as audit


def test_stable_tangent_and_defect_descent():
    d,t,h = audit.d,audit.t,audit.h
    assert audit.source_remainders() == (
        -9*d*t+240*h*t-240*t*t,-9*d*t+78*h*t-78*t*t,
    )
    for multiplicity in range(-6,7):
        remainder = audit.source_remainders(multiplicity)
        assert audit.killed_by_flat_character(remainder) == (multiplicity%3 == 1)
    assert audit.source_remainders(0)[0].subs({h:0,d:0,t:1})%3 == 1


def test_transgression_reference_change_is_exact():
    # xi_i changes the reference connection, eta_i changes by -xi_i.
    # Use formal odd three-forms and their even derivatives. Compare the
    # two orderings via integral eta dxi = integral xi deta on a closed cycle.
    f1,f2,e1,e2,de1,de2,x1,x2,dx1,dx2 = sp.symbols("F1 F2 e1 e2 de1 de2 x1 x2 dx1 dx2")
    before = e1*f2+e2*f1+e1*de2
    reference = x1*f2+x2*f1+x2*dx1
    after = (e1-x1)*(f2+dx2)+(e2-x2)*(f1+dx1)+(e1-x1)*(de2-dx2)
    assert sp.expand(reference+after-before) == e2*dx1-x1*de2
    assert audit.transgression_check()["derivative_correction"] == "F1*u2 + F2*u1 + u1*u2"


def test_flux_probes_exclude_every_nonzero_independent_residue():
    rows = audit.flux_obstruction()["rows"]
    linear_pass = {tuple(row["residue"]) for row in rows if row["linear_turns"] == "0"}
    polarization_pass = {tuple(row["residue"]) for row in rows if row["polarization_turns"] == "0"}
    assert linear_pass == {(0,0),(1,2),(2,1)}
    assert polarization_pass == {(a,b) for a,b in product(range(3),repeat=2) if a*b == 0}
    assert linear_pass & polarization_pass == {(0,0)}


def test_magnetic_classes_and_uncharged_control():
    examples = audit.magnetic_balance()["examples"]
    H,a,f,b = sp.symbols("H a f b")
    assert sp.sympify(examples["mixed"]["W_b_mod_three"]) == H*a-f*b
    assert sp.sympify(examples["pure"]["W_b_mod_three"]) == H*a-a**2
    assert audit.branched_lens_probe(1) == Fraction(1,3)
    assert audit.branched_lens_probe(1,0) == 0


def test_coarse_source_can_survive_in_the_pullback_kernel():
    rows = audit.coarse_kernel_control()["rows"]
    assert [row["coarse_coefficients_on_H_a"] for row in rows] == [[0,0],[1,1],[2,2]]
    for row in rows:
        assert row["pulled_back_coefficients_on_E0_a"] == [0,0]
        assert row["after_current"] == [0,0]
