import json
import re

import pytest

import susy_v133_square_repair_and_hexagonal_vacuum_audit as audit


@pytest.fixture(scope="module")
def report():
    return audit.build_report()


def test_bound_sources_document_and_certificate(report):
    saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert saved == report
    document = audit.OUT_MD.read_text(encoding="utf-8")
    assert audit.render_markdown(report) == document
    assert saved.pop("core_sha256") == audit.common.canonical_sha(saved)
    for filename in re.findall(r"\]\(([^)]+\.md)\)",document):
        assert (audit.ROOT / filename).is_file()


def test_square_and_new_vacuum_have_separate_decisions(report):
    assert report["square_vacuum"]["orbit"]["real_hessian_rank_out_of_16"] == 14
    assert report["square_R_coupling"]["locked_patch"]["residual_uv_v_squared"] == [0,0]
    assert report["square_finite_extension"]["original_universal_C8_lifts"] is False
    hexagon = report["hexagonal_vacuum"]
    assert hexagon["pure_fixed_charges_with_zero_flux"] == [0,0,0]
    assert hexagon["rigid_higgs"]["bilinear_rank_out_of_5"] == 3
    assert sum(hexagon["direct_C3_twist_census"].values()) == 48
    assert report["gate_ledger"] == {f"G{i}":"OPEN" for i in range(1,9)}
    assert report["terminal_decision"]["closed_gates"] == []
