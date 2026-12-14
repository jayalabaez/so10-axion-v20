import json
import re

import susy_v153_coupled_cooling_audit as audit


def test_bound_report_and_scope():
    report = audit.build_report()
    assert report==json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert report["core_sha256"]==audit.common.canonical_sha(report)
    assert len(report["artifact_hashes"])==10
    text = audit.OUT_MD.read_text(encoding="utf-8")
    assert text==audit.render_markdown(report)
    for path in re.findall(r"\]\(([^)]+\.md)\)",text):
        assert (audit.ROOT/path).is_file()
    c = report["cooling"]
    row = next(v for v in report["pressure"]["temperatures"] if v["t"]==.75)
    assert row["screened"]<0<row["c_crit"]<c["mb_critical_sample_075"]<row["hard"]
    assert abs(row["hard"]-row["hard_secant"])<.001
    assert abs(row["screened"]-row["screened_secant"])<.001
    assert not row["hard_extrema"] and row["screened_extrema"][0][1]=="min"
    for key,tr in c["tracks"].items():
        if tr["mode"]=="decays":
            assert abs(tr["initial"]-tr["final"]["total"])<1.e-6
        if key.startswith("hard"):
            assert tr["outcome"]=="upper_exit" and .80<tr["final"]["t"]<.83
        else:
            assert tr["outcome"]=="inside" and tr["final"]["t"]==.08
    assert .089<c["tracks"]["screened_pairs"]["final"]["x"]<.091
    assert 1.e-5<c["late"]["Y_at_stop"]<3.e-5
    assert c["late"]["conditional_excess"]>1.e7
    assert [s["outcome"] for s in c["sensitivity"][-4:]]==[
        "inside","upper_exit","inside","upper_exit"]
    assert report["gate_ledger"]=={f"G{i}":"OPEN" for i in range(1,9)}
    assert {k for k,v in report["terminal_decision"].items() if v}=={
        "screened_trajectory_reaches_cold_neighborhood","hard_trajectory_exits_test_region",
        "stable_relic_with_stated_late_cap_excluded"}
    assert report["terminal_decision"]["closed_gates"]==[]
