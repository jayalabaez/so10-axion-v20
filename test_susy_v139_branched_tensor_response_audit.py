import json
import re

import susy_v139_branched_tensor_response_audit as audit


def test_reproducible_report_and_scope():
    saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert saved == audit.build_report()
    assert saved["core_sha256"] == audit.common.canonical_sha(saved)
    document = audit.OUT_MD.read_text(encoding="utf-8")
    assert audit.render_markdown(saved) == document
    for link in re.findall(r"\]\(([^)]+\.md)\)",document):
        assert (audit.ROOT/link).is_file()
    assert len(saved["artifact_hashes"]) == 6
    assert saved["gate_ledger"] == {f"G{i}":"OPEN" for i in range(1,9)}
    assert saved["terminal_decision"]["closed_gates"] == []
    assert saved["terminal_decision"]["rigid_flat_directions"] == 3
    assert saved["terminal_decision"]["unrestricted_divided_cup_passes"] is False
    assert saved["terminal_decision"]["dynamical_self_dual_tensor_measure_constructed"] is False
