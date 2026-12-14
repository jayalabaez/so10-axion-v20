import json
import re

import susy_v143_two_hidden_sector_stabilization_audit as audit


def test_saved_provenance_and_decision():
    data = audit.build_report()
    assert data == json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert data["core_sha256"] == audit.common.canonical_sha(data)
    assert len(data["artifact_hashes"]) == 8
    text = audit.OUT_MD.read_text(encoding="utf-8")
    assert text == audit.render_markdown(data)
    for link in re.findall(r"\]\(([^)]+\.md)\)",text):
        assert (audit.ROOT/link).is_file()
    assert data["gate_ledger"] == {f"G{i}":"OPEN" for i in range(1,9)}
    decision = data["terminal_decision"]
    assert decision["new_action"] and decision["conditional_4D_moduli_block_isolated"]
    assert not decision["original_V142_fixed"]
    assert not decision["full_vacuum_stabilized"]
    assert not decision["global_anomaly_complete"]
    assert not decision["closed_gates"]
