import json
import re

import susy_v148_vacuum_energy_protection_audit as audit


def test_saved_audit_and_fail_closed_interpretation():
    report = audit.build_report()
    assert json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))==report
    assert report["core_sha256"]==audit.common.canonical_sha(report)
    assert len(report["artifact_hashes"])==8
    text = audit.OUT_MD.read_text(encoding="utf-8")
    assert text==audit.render_markdown(report)
    for link in re.findall(r"\]\(([^)]+\.md)\)",text):
        assert (audit.ROOT/link).is_file()
    selected = report["equal_flux"]
    assert selected["c"]==0.5
    assert selected["positive_zero_negative"]==[64,0,0]
    assert 750<selected["lightest_mass_GeV"]<760
    assert selected["gauge"]["max_visible_action_residual"]<1.e-7
    assert selected["compact"]["ordinary_nearest_momenta"]==[-1,0]
    assert selected["compact"]["sufficient_chain_length_per_volume"]==174
    assert selected["compact"]["independent_rounding_bound_GeV4"]<1e-47
    assert not selected["compact"]["momentum_selection_derived"]
    assert selected["raw_energy_GeV4"]>1.e35
    assert len(selected["local_shifts"])==2
    assert all(abs(row["shift_GeV4"])>1.e60 for row in selected["local_shifts"])
    for row in selected["instability"]:
        assert [x["positive_zero_negative"] for x in row["checks"]]==[[64,0,0],[63,0,1]]
    tower = selected["tower"]
    assert 20000<tower["critical_rms_for_negative_supertrace_GeV"]<21000
    assert not tower["actual_KK_supertrace_known"]
    assert report["zero_momentum"]["vacuum_energy_GeV4"]>1e35
    assert report["nearest_momentum"]["vacuum_energy_GeV4"]<-1e35
    for row in report["other_c"]+report["one_volume"]+report["flux_probes"]:
        assert row["positive_zero_negative"]==[64,0,0]
    decision = report["terminal_decision"]
    assert decision["conditional_continuous_cancellation_at_fixed_c"]
    assert not decision["fixed_compact_momenta_screen_generic_shifts"]
    assert not decision["radiatively_protected_vacuum_energy"]
    assert not decision["cosmological_constant_problem_solved"]
    assert not decision["full_compact_vacuum_verified"]
    assert not decision["closed_gates"]
    assert report["gate_ledger"]=={f"G{i}":"OPEN" for i in range(1,9)}
