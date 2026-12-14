import json
import re

import susy_v145_radiative_wall_and_breaking_audit as audit


def test_saved_certificate_and_decisions():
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
    assert decision["new_wall_spectrum_and_boundary"]
    assert not decision["original_finite_kinetic_term_fixed_by_6D"]
    assert not decision["original_high_baryon_suppression_stable_in_test"]
    assert decision["selected_reduced_stationary_point_positive"]
    assert not decision["full_coupled_vacuum_verified"]
    assert not decision["realistic_cosmological_constant"]
    assert not decision["closed_gates"]
    solution = data["solution"]
    assert solution["max_messenger_split_threshold"] < 1.e-10
    alternate = data["six_pair_comparison"]
    assert alternate["fit"]["messenger_chiral_components"] == 51
    assert alternate["stability"]["selected"]["strict_local_minimum_on_reduced_block"]
    assert [r["within_assumed_window"] for r in data["matching"]["one_loop_controls"]] == [True,False]
    assert abs(solution["fit"]["spin_action"]-48-solution["stability"]["selected"]["delta_actions"][0])<1.e-9
