import json
import re

import susy_v142_wrapped_wall_instanton_audit as audit


def test_certificate_scope_and_branch_counts():
    report = audit.build_report()
    assert report == json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert report["core_sha256"] == audit.common.canonical_sha(report)
    assert len(report["artifact_hashes"]) == 4
    document = audit.OUT_MD.read_text(encoding="utf-8")
    assert document == audit.render_markdown(report)
    for filename in re.findall(r"\]\(([^)]+\.md)\)",document):
        assert (audit.ROOT/filename).is_file()
    assert report["gate_ledger"] == {f"G{i}":"OPEN" for i in range(1,9)}
    decision = report["terminal_decision"]
    assert decision["closed_gates"] == []
    assert not decision["independent_axion_charge_generated"]
    assert not decision["massive_color_formula_valid_at_massless_origin"]
    assert not decision["full_vacuum_stabilized"]
    assert report["wall"]["color"]["UV_IR_total"] == [76,18]
    assert report["wall"]["weak"]["UV_IR_total"] == [68,18]
    assert report["massive_color_branch"]["branches"] == 3
