import json

import pytest
import sympy as sp

import susy_v137_hexagonal_geometric_normal_anomaly_audit as audit


@pytest.fixture(scope="module")
def report():
    return audit.build_report()


def test_frozen_certificate(report):
    saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert saved == report
    assert audit.OUT_MD.read_text(encoding="utf-8") == audit.render_markdown(report)
    assert saved["core_sha256"] == audit.common.canonical_sha(saved)
    assert report["gate_ledger"] == {f"G{i}":"OPEN" for i in range(1,9)}


def test_geometric_dirac_coefficients():
    assert audit.normal_kernel() == [
        (0,-sp.Rational(2,9),0),
        (-sp.Rational(1,3),sp.Rational(1,9),sp.Rational(5,18)),
        (sp.Rational(1,3),sp.Rational(1,9),-sp.Rational(5,18)),
    ]


def test_quantized_inflow_and_curved_probes(report):
    inflow = report["inherited_inflow"]
    assert inflow["fractional_difference_turns"] == "2/3"
    assert all(value % 3 == 0 for value in inflow["coefficient_difference_on_tensor_generators"])
    assert all(sp.denom(sp.Rational(value))%9 == 0
               for value in inflow["unique_tensor_only_coefficients_matching_raw_index"])
    assert report["geometric_cp3_probes"]["mixed_anomaly_numbers"] == ["-8","-533/3"]
    assert report["changed_flavor_assignment"]["passes_single_factor_of_three_congruence"]


def test_fractional_test_independent_of_integer_R_weight():
    parent = audit.common.load_bound(
        audit.ROOT/"SUSY_V134_UNTWISTED_GAUGE_HEXAGONAL_VACUUM_AUDIT.json",audit.SPECTRUM_CORE
    )
    spectrum = parent["bulk_local_index"]
    for weight in range(-4,5):
        fixed = audit.charged_local_index(spectrum,r_weight=weight).coeff(audit.s)
        difference = fixed.coeff(audit.ell)-fixed.coeff(audit.h,2)
        assert difference % 1 == sp.Rational(2,3)
