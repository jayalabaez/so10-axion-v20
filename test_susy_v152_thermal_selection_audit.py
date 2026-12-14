import json
import re
import xml.etree.ElementTree as ET

import susy_v152_thermal_selection_audit as audit


def test_bound_report_and_scope():
    report = audit.build_report()
    assert report==json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert report["core_sha256"]==audit.common.canonical_sha(report)
    assert len(report["artifact_hashes"])==10
    text = audit.OUT_MD.read_text(encoding="utf-8")
    assert text==audit.render_markdown(report)
    svg = audit.OUT_SVG.read_text(encoding="utf-8")
    assert svg==audit.render_figure(report) and audit.OUT_SVG.name in text
    plot = ET.fromstring(svg)
    assert len(plot.findall(".//{*}polyline"))==3
    assert len(plot.findall(".//{*}circle"))==2
    for name in re.findall(r"\]\(([^)]+\.md)\)",text):
        assert (audit.ROOT/name).is_file()
    trace = report["history"]
    cold = report["cold_window"]
    assert 8.e7<cold["T_max_GeV"]<8.1e7
    assert cold["slope_at_0_upper"]<0<cold["slope_at_1_lower"]
    assert cold["action_bounds"][0]["S3_over_T"]>1.5e8
    full,quarter,ideal,empty,screened = [v["folds"] for v in trace["gaps"]]
    assert not ideal and not empty
    assert full[0]["t"]<quarter[0]["t"]<quarter[1]["t"]<full[1]["t"]
    assert abs(screened[0]["t"]-full[0]["t"])<.01
    row = next(s for s in trace["snapshots"] if s["t"]==.75)
    assert len(row["ideal"])==2 and not row["tilted"]
    (x,kind), = trace["roots_with_rings_at_075"]
    assert kind=="min" and 53<x<54
    assert max(report["slope_plot"]["leading"])<0
    p = trace["response_at_075"]
    assert p["with_gauge_rings"]<0<p["with_electric"]<row["critical"]<p["leading"]
    assert report["gate_ledger"]=={f"G{i}":"OPEN" for i in range(1,9)}
    d = report["terminal_decision"]
    assert {k for k,v in d.items() if v}=={
        "conditional_cold_local_minimum","conditional_reduced_O3_lower_bound",
        "leading_pressure_removes_inner_minimum_in_band"}
    assert not d["thermal_selection_established"] and not d["reheat_limit_established"]
    assert d["closed_gates"]==[]
