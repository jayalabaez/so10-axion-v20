import json
import re

import susy_v149_kk_and_flux_relaxation_audit as audit


def test_saved_audit_and_quantum_limits():
    report = audit.build_report()
    assert json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))==report
    assert report["core_sha256"]==audit.common.canonical_sha(report)
    assert len(report["artifact_hashes"])==10
    text = audit.OUT_MD.read_text(encoding="utf-8")
    assert text==audit.render_markdown(report)
    for path in re.findall(r"\]\(([^)]+\.md)\)",text):
        assert (audit.ROOT/path).is_file()
    r = report["equal_flux"]
    assert r["index_sum"]==110.4 and r["c"]==0.5
    assert -1.02e35<r["winding_GeV4"]<-1e35
    assert r["gauge"]["max_visible_action_residual"]<1.e-7
    assert r["critical_D_power_2"]<-1e6
    for label in ("equal_flux","no_winding","enhanced","running_proxy","UV_proxy"):
        case = report[label]
        assert case["positive_zero_negative"]==[64,0,0]
        assert 750<case["lightest_mass_GeV"]<760
    f = report["discharge"]
    assert f["coarse"][0]["energy_GeV4"]>0>f["coarse"][1]["energy_GeV4"]
    after,target,before = f["formal_adjacent_energies_GeV4"]
    assert after<0<target<before and target<1.e-47
    assert f["adjacent_inertias"]==[[64,0,0]]*3
    assert not f["physical_target_resolved"]
    low,high = f["samples"]
    assert 130<low["arrival"]["B"]==low["departure"]["B"]<135
    assert high["arrival"]["B"]>1.e120
    assert f["supercritical_B_lower_bound"]>1.e38
    assert f["s_upper_at_B_1000"]<2.e-18
    decision = report["terminal_decision"]
    assert decision["all_windings_of_leading_visible_gauge_diagram"]
    assert not decision["complete_interacting_KK_vacuum_energy_fixed"]
    assert not decision["automatic_flux_selection_established"]
    assert not decision["radiatively_protected_vacuum_energy"]
    assert not decision["full_compact_vacuum_verified"]
    assert not decision["closed_gates"]
    assert report["gate_ledger"]=={f"G{i}":"OPEN" for i in range(1,9)}
