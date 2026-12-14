import json
import re

import susy_v141_dynamical_string_and_vacuum_audit as audit


def test_saved_certificate_and_bound_scope():
    report = audit.build_report()
    assert report == json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert report["core_sha256"] == audit.common.canonical_sha(report)
    assert len(report["artifact_hashes"]) == 8
    document = audit.OUT_MD.read_text(encoding="utf-8")
    assert document == audit.render_markdown(report)
    for filename in re.findall(r"\]\(([^)]+\.md)\)",document):
        assert (audit.ROOT/filename).is_file()
    assert report["gate_ledger"] == {f"G{i}":"OPEN" for i in range(1,9)}
    decision = report["terminal_decision"]
    assert decision["closed_gates"] == []
    assert not decision["physical_string_and_tensor_quantum_theory_complete"]
    assert not decision["wrapped_string_superpotential_derived"]
    assert not decision["standalone_internal_fibre_orbifold_passes"]
    assert not decision["full_vacuum_stabilized"]
    assert report["angle_rank"]["rank"] == 1
    wall = report["proposed_wall_action"]
    assert wall["action_change"] and wall["new_multiplets"] == 0
    assert wall["available_unswitched_neutral_hypers"] == 140
    assert wall["normalized_holomorphic_determinant"] == 81
    assert wall["rigid_flat_chirals_in_test_block"] == 0
    assert decision["baseline_rigid_rescalings"] == 3
