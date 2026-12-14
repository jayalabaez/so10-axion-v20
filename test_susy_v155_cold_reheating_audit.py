import json
import re
import xml.etree.ElementTree as ET

import susy_v155_cold_reheating_audit as audit


def test_bound_report_and_scope():
    report = audit.build_report()
    assert report==json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert report["core_sha256"]==audit.common.canonical_sha(report)
    assert len(report["artifact_hashes"])==12
    doc = audit.OUT_MD.read_text(encoding="utf-8")
    assert doc==audit.render_markdown(report)
    svg = audit.OUT_SVG.read_text(encoding="utf-8")
    assert svg==audit.render_figure(report) and audit.OUT_SVG.name in doc
    assert len(ET.fromstring(svg).findall(".//{*}circle"))==12
    for path in re.findall(r"\]\(([^)]+\.md)\)",doc):
        assert (audit.ROOT/path).is_file()
    r = report["reheating"]
    assert 2400<r["instant_crossing_GeV"]<r["rescaled_crossing_GeV"]<r["finite_crossing_GeV"]<3400
    for row in r["reference"]:
        assert row["peak_T_GeV"]>row["TR_GeV"] and row["scatter_total"]>0
        assert abs(sum(row["decays"])+row["scatter_total"]+row["nlsp"]["late_yield"]
                   -row["total"])<1.e-17
    base = r["reference"][1]
    assert .01<base["fraction"]<.015 and 1.e-6<base["pair_branch_room"]<1.6e-6
    assert base["oscillator"]["two_body_yield_upper"]<2.e-12
    assert r["reference"][-1]["pair_branch_room"]==0
    flavor = report["wall_alternative"]
    assert not any(flavor["local_traces"].values())
    assert [v["late"]["passes"] for v in flavor["benchmarks"]]==[False,True]
    assert report["gate_ledger"]=={f"G{i}":"OPEN" for i in range(1,9)}
    assert {k for k,v in report["terminal_decision"].items() if v}=={
        "cold_partial_budget_example","flavor_sign_forbids_linear_sources","local_flavor_traces_cancel"}
    assert not report["terminal_decision"]["closed_gates"]
