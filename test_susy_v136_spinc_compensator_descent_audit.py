import json

import pytest
import sympy as sp

import susy_v136_spinc_compensator_descent_audit as audit


@pytest.fixture(scope="module")
def report():
    return audit.build_report()


def test_frozen_certificate_and_gate_scope(report):
    saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert saved == report
    assert audit.OUT_MD.read_text(encoding="utf-8") == audit.render_markdown(report)
    assert report["gate_ledger"] == {f"G{i}":"OPEN" for i in range(1,9)}
    assert report["terminal_decision"]["closed_gates"] == []


def test_descent_agrees_with_liftable_patch_and_has_integral_divisibility():
    h,ell,x,P,lam,t = audit.h,audit.ell,audit.x,audit.P,audit.lam,audit.t
    pullback = audit.tensor_change().subs({h:2*x,ell:P-2*x*x})
    difference = pullback-audit.previous.relative_tensor((0,1),(1,1))
    # The exact polynomial replaces x*t by 4*x*t. It is the same for 3t=0.
    assert sp.Poly(difference, x,P,lam,t,modulus=3).is_zero
    assert all(c%3 == 0 and powers[3] for powers,c in audit.cleared_difference().terms())


def test_nonliftable_product_and_continuous_obstruction(report):
    assert report["nonliftable_product"]["relative_turns_before_after"] == ["1/3","0"]
    assert report["continuous_Cartan"]["required_total_source_coefficients_t_squared"] == ["5/2","-9/4"]
    assert report["continuous_Cartan"]["uncanceled_index_terms"] == "35*t**4/8 - 148*t**2*x**2"


def test_smooth_absolute_bordism_differentials(report):
    baseline = report["smooth_baseline_bordism"]
    incoming = sp.Matrix(baseline["incoming_d2"])
    outgoing = sp.Matrix(baseline["outgoing_d2"])
    assert incoming.columnspace() == [sp.Matrix([1,0,0]),sp.Matrix([0,1,1])]
    assert outgoing.tolist() == [[0,0,0],[0,1,1]]
    assert baseline["Omega7_Spin_BSpinc11"] == 0
