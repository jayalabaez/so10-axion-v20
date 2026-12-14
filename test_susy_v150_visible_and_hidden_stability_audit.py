import json
import re

import susy_v150_visible_and_hidden_stability_audit as audit


def test_bound_audit_and_decision():
    report = audit.build_report()
    assert report==json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert report["core_sha256"]==audit.common.canonical_sha(report)
    assert len(report["artifact_hashes"])==10
    text = audit.OUT_MD.read_text(encoding="utf-8")
    assert text==audit.render_markdown(report)
    for link in re.findall(r"\]\(([^)]+\.md)\)",text):
        assert (audit.ROOT/link).is_file()
    assert report["all_active_control"]["flat_ray"]["coefficient_TeV2"]<0
    assert report["tree"]["flat_ray"]["coefficient_TeV2"]>0
    assert report["tree"]["margins"]["quark_schur_ratio"]<1
    assert report["tree"]["margins"]["lepton_schur_ratio"]<1
    assert report["active_messenger_counts"]==[7,5,2]
    assert report["running_messenger_counts"]==[7,5,3]
    for r in [report["tree_joint"],report["top_stop_joint"]]+report["fixed_momenta"]:
        assert r["total_positive_zero_negative"]==[159,3,0]
        assert r["coupled_gauge_residual"]<1.e-7
        assert r["active_chiral_components"]==45
        assert r["active_winding_index"]==86.4
        assert r["schur_correction_norm_TeV2"]<1e-15
        assert r["visible_gradient_TeV3"]<1e-9
    plus,minus = report["fixed_momenta"]
    assert plus["energy_GeV4"]>1e35 and minus["energy_GeV4"]<-1e35
    assert 125<report["top_stop"]["first_positive_visible_GeV"]<130
    assert len(report["top_stop"]["positive_visible_eigenvalues_TeV2"])==95
    assert len(report["top_stop"]["neutralino_TeV"])==4
    assert len(report["top_stop"]["chargino_TeV"])==2
    decision = report["terminal_decision"]
    assert decision["global_visible_tree_minimum_for_specified_soft_inputs"]
    assert not decision["physical_instability_of_unmodified_branch_established"]
    assert not decision["full_loop_global_minimum_established"]
    assert not decision["higgs_pole_mass_predicted"]
    assert not decision["automatic_flux_selection_established"]
    assert not decision["full_compact_vacuum_verified"]
    assert not decision["closed_gates"]
    assert report["gate_ledger"]=={f"G{i}":"OPEN" for i in range(1,9)}
