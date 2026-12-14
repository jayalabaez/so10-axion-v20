import json
import re

import susy_v140_dynamical_tensor_quantization_audit as audit


def test_saved_certificate_and_scope():
    report = audit.build_report()
    assert report == json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert report["core_sha256"] == audit.common.canonical_sha(report)
    assert len(report["artifact_hashes"]) == 6
    document = audit.OUT_MD.read_text(encoding="utf-8")
    assert document == audit.render_markdown(report)
    for filename in re.findall(r"\]\(([^)]+\.md)\)",document):
        assert (audit.ROOT/filename).is_file()
    assert report["gate_ledger"] == {f"G{i}":"OPEN" for i in range(1,9)}
    assert report["terminal_decision"]["closed_gates"] == []
    assert report["terminal_decision"]["physical_string_and_tensor_quantum_theory_complete"] is False
    assert report["polarization"]["metric_diagonal"] == ["1/(2*t**2)","2*t**2"]
    assert report["torsion_gauss"]["allowed_twist_current_pairs"] == [[0,0],[1,1],[2,2]]
    trace = report["thermal_trace"]
    assert trace["log_flux_canonical"] == trace["log_flux_winding"] == trace["log_flux_dual"]
    assert float(trace["log_truncation_bound"]) < 1e-15
