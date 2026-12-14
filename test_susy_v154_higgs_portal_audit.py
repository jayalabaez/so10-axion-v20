import json
import re

import susy_v154_higgs_portal_audit as audit


def test_bound_report_and_scope():
    report = audit.build_report()
    assert report==json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert report["core_sha256"]==audit.common.canonical_sha(report)
    assert len(report["artifact_hashes"])==10
    text = audit.OUT_MD.read_text(encoding="utf-8")
    assert text==audit.render_markdown(report)
    for path in re.findall(r"\]\(([^)]+\.md)\)",text):
        assert (audit.ROOT/path).is_file()
    assert report["hot"]["hard"]["outcome"]=="upper_exit"
    assert report["hot"]["screened"]["outcome"]=="inside"
    late = report["late"]
    assert 8.e-19<late["lifetime_light_s"]<1.e-18
    assert late["peak_energy_ratio_upper"]<.08 and late["residual_budget_ratio_upper"]<1.e-8
    assert late["T_width_equals_H_GeV"]>10*late["T_dom_without_decay_GeV"]
    assert [r["late"]["passes"] for r in report["variations"]]==[False,True,True]
    for v in report["tadpole_checks"]+[v["vacuum"] for v in report["variations"]]:
        assert v["inertia"]==[99,3,0]
    assert report["goldstino"]["allowed_fraction_of_thermal"]<2.e-6
    assert report["gate_ledger"]=={f"G{i}":"OPEN" for i in range(1,9)}
    assert {k for k,v in report["terminal_decision"].items() if v}=={
        "projected_operator_allowed","local_projected_stability",
        "conditional_AB_removal","thermal_stable_gravitino_excess"}
    assert report["terminal_decision"]["closed_gates"]==[]
