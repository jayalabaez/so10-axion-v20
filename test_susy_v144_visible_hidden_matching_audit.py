import json
import re

import susy_v144_visible_hidden_matching_audit as audit


def test_saved_certificate_and_limited_decision():
    data = audit.build_report()
    assert data == json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert data["core_sha256"] == audit.common.canonical_sha(data)
    assert len(data["artifact_hashes"]) == 10
    text = audit.OUT_MD.read_text(encoding="utf-8")
    assert text == audit.render_markdown(data)
    for link in re.findall(r"\]\(([^)]+\.(?:md|py))\)",text):
        assert (audit.ROOT/link).is_file()
    assert data["gate_ledger"] == {f"G{i}":"OPEN" for i in range(1,9)}
    decision = data["terminal_decision"]
    assert not decision["closed_gates"]
    assert not decision["finite_6D_matching_unique"]
    assert not decision["reference_V143_benchmark_matches_visible"]
    assert decision["new_visible_wall_term_has_conditional_fit"]
    assert not decision["physical_soft_stability_verified"]
    assert not decision["full_vacuum_stabilized"]
    assert data["wall_trial"]["separate_SU3_action_at_three_KK_step_test"] < 0
