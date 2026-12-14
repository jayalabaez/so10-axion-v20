import json
import re

import susy_v147_kahler_symmetry_and_stability_audit as audit


def test_bound_report_and_numeric_classification():
    report = audit.build_report()
    assert json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))==report
    assert report["core_sha256"]==audit.common.canonical_sha(report)
    assert len(report["artifact_hashes"])==8
    text = audit.OUT_MD.read_text(encoding="utf-8")
    assert text==audit.render_markdown(report)
    for link in re.findall(r"\]\(([^)]+\.md)\)",text):
        assert (audit.ROOT/link).is_file()
    assert report["symmetries"]["translation_numerators"]==[[0,0],[0,2],[2,1],[2,3]]
    for key in ("geometric","quark_threshold"):
        r = report[key]["vacuum"]
        assert r["slopes"]==[0,0]
        assert r["positive_zero_negative"]==[64,0,0]
        assert r["minimum_mass_GeV"]>750
        assert r["gauge"]["max_visible_action_residual"]<1.e-7
        assert r["precision_for_1e_minus_47"]<1.e-82
        assert r["gauge"]["messenger_split_fraction"]<1
        assert r["gauge"]["minimum_AB_mass_squared_rigid_GeV2"]>0
        assert all(row["strong_GeV"]<row["YM_GeV"]<row["quark_GeV"]<report[key]["fit"]["M_GeV"]
                   for row in r["hierarchy"])
    assert len(report["independent_slope_tests"])==4
    assert all(case["positive_zero_negative"]==[64,0,0] for case in report["independent_slope_tests"])
    assert report["quark_threshold_at_fixed_inputs"]["energy_before_readjustment_GeV4"]<-1.e27
    assert report["gate_ledger"]=={f"G{i}":"OPEN" for i in range(1,9)}
    decision = report["terminal_decision"]
    assert not decision["massive_branch_needs_centering"]
    assert not decision["unique_wall_kahler_potential_derived"]
    assert not decision["radiatively_protected_vacuum_energy"]
    assert not decision["full_compact_vacuum_verified"]
    assert not decision["closed_gates"]
