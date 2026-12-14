import json
import re
import xml.etree.ElementTree as ET

import pytest

import susy_v160_pairing_and_inflation_audit as audit


def test_bound_report_and_decision():
    report = audit.build_report()
    assert report==json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert report["core_sha256"]==audit.common.canonical_sha(report)
    assert len(report["artifact_hashes"])==12
    doc = audit.OUT_MD.read_text(encoding="utf-8")
    assert doc==audit.render_markdown(report)
    svg = audit.OUT_SVG.read_text(encoding="utf-8")
    assert svg==audit.render_figure(report) and audit.OUT_SVG.name in doc
    assert len(ET.fromstring(svg).findall(".//{*}circle"))==4
    for path in re.findall(r"\]\(([^)]+\.(?:md|json))\)",doc):
        assert (audit.ROOT/path).is_file()
    pair = report["pairing"]
    assert pair["positive"]==76
    assert pair["cases"]["matched"]["block_defect_GeV2"]<1.e-80
    assert max(map(abs,pair["cases"]["matched"]["thresholds_GeV4"]))<1.e-70
    assert pair["cases"]["ratio"]["supertrace4_GeV4"]>1.e-6
    portal = report["portal"]
    assert 3.e-13<portal["lower_bound_GeV4"]<3.2e-13
    assert abs(portal["rigid"]["thresholds_GeV4"][1])<1.e-60
    assert all(row["slope_GeV4"]<0 and row["minimum_scalar_GeV"]>0 for row in portal["cases"])
    assert sum(portal["cases"][0]["masses_eV"])==pytest.approx(.060061,abs=1.e-6)
    info = report["inflation"]
    assert 24<info["pre_pivot"]<25 and info["coupling"]["one_percent_g"]<2.e-14
    assert [r["collapse"] for r in info["spheres"]]==[True,True,True,False,False]
    assert info["spectator"][1]["pivot_ratio"]<1<info["spectator"][2]["pivot_ratio"]
    cases = report["domains"]
    assert len(cases)==7 and cases[2]["n"]==48
    for row in cases:
        lo = [q["clear_lower"] for q in row["radii"]]
        hi = [q["clear_upper"] for q in row["radii"]]
        assert all(0<=a<=b<=1 for a,b in zip(lo,hi))
        assert lo==sorted(lo,reverse=True) and hi==sorted(hi,reverse=True)
    assert cases[2]["radii"][0]["clear_lower"]>.9
    assert cases[2]["radii"][-1]["clear_upper"]<.25
    assert report["gate_ledger"]=={f"G{i}":"OPEN" for i in range(1,9)}
    assert {k for k,v in report["terminal_decision"].items() if v}=={
        "isolated_pairing_solution","local_curvature_positive","mediator_class_excluded",
        "portal_obstruction_in_projection"}
    assert report["terminal_decision"]["closed_gates"]==[]
