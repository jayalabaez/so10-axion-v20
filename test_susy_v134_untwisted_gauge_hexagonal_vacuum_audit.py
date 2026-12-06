import json

import pytest

import susy_v134_untwisted_gauge_hexagonal_vacuum_audit as audit


@pytest.fixture(scope="module")
def report():
    return audit.build_report()


def test_persisted_report_and_lineage(report):
    saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert saved == report
    assert audit.OUT_MD.read_text(encoding="utf-8") == audit.render_markdown(report)
    assert saved.pop("core_sha256") == audit.common.canonical_sha(saved)
    assert report["gate_ledger"] == {f"G{i}":"OPEN" for i in range(1,9)}


def test_bulk_and_wall_solution(report):
    assert report["integral_magnetic_balance"]["sources"] == ["2*f*n","2*f*n"]
    assert report["bulk_local_index"]["raw_first_and_third_Cartan_moments_at_each_site"] == [[0,0]]*3
    higgs = report["wall_higgs"]
    assert higgs["wall_bilinear_rank_out_of_11"] == 9
    assert higgs["connected_broken_generators"] == 56-12
    assert report["chiral_wall_sector"]["families"] == 3
    assert report["residual_gauge_group"]["component_group"] == "C3"
    assert report["chiral_wall_sector"]["light_chiral_matter_color_weak_sixY_per_family"] == [
        [-3,1,-4],[-3,1,2],[1,1,0],[1,1,6],[1,2,-3],[3,2,1],
    ]


def test_asymmetric_vector_phase_selection_would_fail():
    with pytest.raises(ValueError,match="gauge anomaly"):
        audit.bulk_local_index([6,4,2],[0]*5)
