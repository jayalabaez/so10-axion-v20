import json
import re
import xml.etree.ElementTree as ET

import pytest

import susy_v161_flavor_rotation_audit as audit


def test_bound_report_and_artifacts():
    report = audit.build_report()
    assert report==json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert report["core_sha256"]==audit.common.canonical_sha(report)
    assert len(report["artifact_hashes"])==10
    doc = audit.OUT_MD.read_text(encoding="utf-8")
    assert doc==audit.render_markdown(report)
    svg = audit.OUT_SVG.read_text(encoding="utf-8")
    assert svg==audit.render_figure(report) and audit.OUT_SVG.name in doc
    assert len(ET.fromstring(svg).findall(".//{*}circle"))==4
    for path in re.findall(r"\]\(([^)]+\.(?:md|json))\)",doc):
        assert (audit.ROOT/path).is_file()


def test_scales_and_decision():
    report = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    d = report["determinant"]
    assert 0<d["fraction"]<.001 and d["with_mu_fraction"]>4.e22
    assert d["upper_bound_GeV4"]<d["all_angle_bound_GeV4"]<report["reference_Lambda_GeV4"]
    assert all(0<t["euclidean"]<d["all_angle_bound_GeV4"] for t in d["samples"])
    assert d["samples"][-1]["euclidean"]>d["upper_bound_GeV4"]
    for row in d["cases"]:
        assert row["paired"]["euclidean"]==pytest.approx(2.3265e-50,rel=1.e-5,abs=0)
        assert row["paired"]["minimum_scalar_GeV"]>7200
        assert row["with_mu"]["finite"][1]<-1.e-24
    assert report["protection"]["common_cost_GeV4"][1]<-5.e13
    assert report["protection"]["common_st4_change_GeV4"]>1.e16
    assert report["gate_ledger"]=={f"G{i}":"OPEN" for i in range(1,9)}
    assert {k for k,v in report["terminal_decision"].items() if v}=={
        "isolated_orientation_below_reference","positive_matched_scalar_spectrum",
        "continuous_rotation_obstructed_in_projection","initial_tau_assignments_excluded_up_to_10TeV_in_projection"}
    assert report["terminal_decision"]["closed_gates"]==[]
