import json

import pytest
import sympy as sp

import susy_v135_hexagonal_finite_compensator_audit as audit


@pytest.fixture(scope="module")
def report():
    return audit.build_report()


def test_frozen_certificate(report):
    saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert saved == report
    assert audit.OUT_MD.read_text(encoding="utf-8") == audit.render_markdown(report)
    assert saved["core_sha256"] == audit.common.canonical_sha(saved)
    assert report["gate_ledger"] == {f"G{i}":"OPEN" for i in range(1,9)}


def test_original_phase_is_nontrivial_and_product_repairs_cancel(report):
    assert {r[2] for r in report["original_product_probes"].values()} == {"1/3"}
    assert {r[2] for r in report["tensor_patch"]["repaired_product_probes"].values()} == {"0"}
    assert report["vector_phase_scan_residual_numerators_mod3"] == {"012":1,"111":2,"210":1}


def test_tensor_patch_full_relative_polynomial():
    P,x,lam,t = audit.P,audit.x,audit.lam,audit.t
    matter = audit.relative_matter(8)
    assert matter == -7*P*t*t+198*x*x*t*t+lam*t*t/4-5*t**4/4
    assert sp.Poly(4*(matter-audit.relative_tensor((0,1),(1,1))),P,x,lam,t,modulus=3).is_zero
    n = sp.Symbol("normal")
    marked = [t*t-n*n,x*(t-n)+t*t-n*n]
    assert [p.subs(t,n) for p in marked] == [0,0]
