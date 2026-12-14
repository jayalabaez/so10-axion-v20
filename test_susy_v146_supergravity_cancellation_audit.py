import json
import re

import susy_v146_supergravity_cancellation_audit as audit


def test_saved_certificate_and_decision():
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
    assert decision["conditional_zero_energy_and_positive_projected_hessian"]
    assert not decision["derived_cosmological_constant"]
    assert not decision["full_compact_vacuum_verified"]
    assert not decision["closed_gates"]
    assert data["joint_refit"]["centered_solution"]["matching_drift"]["max_visible_action_residual"]<1e-7
    a,b = data["slope_control"]["alpha_at_unit_SU3_mass_ratio"]
    assert 0.999998<a<1<b<1.000002
    assert [case["both_driver_masses_below_strong_scales"] for case in data["slope_variations"]] == [False,True,True]
