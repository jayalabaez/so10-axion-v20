import json
import re
import xml.etree.ElementTree as ET

import pytest

import susy_v159_shift_and_flavor_selection_audit as audit


def test_report_scope_and_controls():
    report = audit.build_report()
    assert report==json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert report["core_sha256"]==audit.common.canonical_sha(report)
    assert len(report["artifact_hashes"])==12
    doc = audit.OUT_MD.read_text(encoding="utf-8")
    assert doc==audit.render_markdown(report)
    svg = audit.OUT_SVG.read_text(encoding="utf-8")
    assert svg==audit.render_figure(report) and audit.OUT_SVG.name in doc
    assert len(ET.fromstring(svg).findall(".//{*}path"))>=15
    for path in re.findall(r"\]\(([^)]+\.(?:md|json))\)",doc):
        assert (audit.ROOT/path).is_file()
    g = report["gravity"]
    assert g["total_positive"]==76 and g["base_modes"]["minimum_GeV"]>900
    assert all(abs(r["shift_GeV4"])<1.e-50 for r in g["rigid"]["values"])
    assert abs(g["zero_common"]["supertrace2_GeV2"])<1.e-50
    assert g["zero_common"]["supertrace4_GeV4"]>9.e6
    assert g["trial"]["supertrace4_GeV4"]>3.e7
    assert all(z["delta_GeV4"]>0 for z in g["trial"]["ray"])
    assert 0<g["change_for_loop"]<1.e-20
    assert 5<report["comparison"]["equality_GeV"]<10
    h = report["heating"]
    assert h["portal"]["coefficient_max"][0]<1
    assert h["enhanced"]["equivalent_GeV"]<10<h["thermal"]["critical_GeV"]
    assert h["refined"]["portal_peak_GeV4"]==pytest.approx(h["primary"]["portal_peak_GeV4"],rel=1.e-7)
    assert h["primary"]["exposure"]<1.e-14
    assert .00025<h["required_branch"]<.00029
    assert h["required_branch"]==pytest.approx(h["analytic_branch"],rel=.0001)
    runs = report["spatial"]["runs"]
    assert len(runs[1]["slices"])==3
    assert runs[2]["drift"]<runs[0]["drift"]/10
    assert runs[1]["rows"][-1]["outer"]<.005
    assert runs[-1]["rows"][3]["negative"]<.01
    assert report["gate_ledger"]=={f"G{i}":"OPEN" for i in range(1,9)}
    assert {k for k,v in report["terminal_decision"].items() if v}=={
        "added_tree_energy_zero","local_tree_curvature_positive",
        "universal_splitting_obstruction","reference_portal_insufficient","both_signs_in_cold_trial"}
    assert report["terminal_decision"]["closed_gates"]==[]
