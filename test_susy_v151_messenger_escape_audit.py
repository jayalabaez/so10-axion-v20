import json
import re

import susy_v151_messenger_escape_audit as audit


def test_bound_report_and_scope():
    report = audit.build_report()
    assert report==json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert report["core_sha256"]==audit.common.canonical_sha(report)
    assert len(report["artifact_hashes"])==10
    text = audit.OUT_MD.read_text(encoding="utf-8")
    assert text==audit.render_markdown(report)
    for link in re.findall(r"\]\(([^)]+\.md)\)",text):
        assert (audit.ROOT/link).is_file()
    p = report["coupled_path"]
    assert p["saddle"]["positive_zero_negative"]==[158,3,1]
    assert 170<p["saddle"]["r"]<175
    assert p["constrained_points"][2]["relative_energy_in_f2"]>0
    assert p["constrained_points"][3]["relative_energy_in_f2"]<0
    assert all(x["positive_zero_negative"][2]==0 for x in p["constrained_points"])
    assert p["fixed_at_2300"]<-.05
    assert p["trial_profiles"][-1]["action"]>1.e16
    for case in report["sensitivity"]+[report["reduced"]]:
        m = case["landmarks"]
        assert m["crossing_split"]<case["split_limit"]
        assert m["first_sampled_return_r"]<m["guard_r"]<m["continued_tachyon_r"]
        assert m["endpoint_fixed_wall_in_f2"]<0
        assert m["false_curvature_in_f"]>0 and m["transverse_X_curvature_in_f"]>0
        b = case["bounds"]
        assert 8.e14<b["action_lower"]<b["restored_trial"]["action_upper"]<7.e15
        assert b["action_lower_depth_1000"]>1.e11
    d = report["terminal_decision"]
    assert d["lower_energy_point_in_heavy_messenger_chart"]
    assert not d["all_field_decay_lower_bound"]
    assert not d["full_lifetime_established"]
    assert not d["thermal_selection_established"]
    assert not d["full_compact_vacuum_verified"]
    assert not d["closed_gates"]
    assert report["gate_ledger"]=={f"G{i}":"OPEN" for i in range(1,9)}
