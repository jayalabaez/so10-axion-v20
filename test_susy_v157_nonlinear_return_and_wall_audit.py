import json
import re
import xml.etree.ElementTree as ET

import pytest

import susy_v157_nonlinear_return_and_wall_audit as audit


def test_bound_report_and_physics():
    report = audit.build_report()
    assert report==json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert report["core_sha256"]==audit.common.canonical_sha(report)
    assert len(report["artifact_hashes"])==12
    doc = audit.OUT_MD.read_text(encoding="utf-8")
    assert doc==audit.render_markdown(report)
    svg = audit.OUT_SVG.read_text(encoding="utf-8")
    assert svg==audit.render_figure(report) and audit.OUT_SVG.name in doc
    assert len(ET.fromstring(svg).findall(".//{*}rect"))==6
    for path in re.findall(r"\]\(([^)]+\.(?:md|json))\)",doc):
        assert (audit.ROOT/path).is_file()

    d = report["dynamics"]
    assert .21<d["earlier_fraction"]<.24
    assert d["history"]["efolds"]<1.e-6
    assert -1<d["history"]["w"]<-.99
    assert 0<d["history"]["dust_ratio"]<.003
    assert d["pulses"][-1]["outer"]<.02
    assert d["pulses"][-1]["gradient"]==pytest.approx(d["pulses"][-2]["gradient"],rel=.02)
    wall = report["wall"]
    assert wall["heavy"]["positive"]==64 and wall["heavy"]["shift_GeV4"]<-1.e30
    assert -45<wall["heavy"]["over_plateau"]<-43
    for case in wall["placements"]:
        assert case["light"]["positive"]==case["both"]["positive"]==64
        assert 0<case["both"]["minimum_mass_GeV"]<1000
        assert case["increment_with_heavy_GeV4"]==pytest.approx(case["light"]["shift_GeV4"],rel=5.e-5)
        for k,contact in zip((1,-1),case["contact_interval"],strict=True):
            assert case["over_radiation"]+contact*wall["d_response_over_radiation"]==pytest.approx(k)
        assert case["contact_interval"][0]<0<case["contact_interval"][1]
        ceiling = case["second_pair_ceiling_GeV"]
        assert abs(case["over_radiation"])*(1+(ceiling/1.e7)**2)==pytest.approx(1.)
        assert ceiling<case["single_pair_ceiling_GeV"]<2.2e7
    assert 3<report["mediator"]["cases"][-1]["absolute_over_isolated_limit"]<4
    assert report["gate_ledger"]=={f"G{i}":"OPEN" for i in range(1,9)}
    assert {k for k,v in report["terminal_decision"].items() if v}=={
        "early_nonlinear_return","restricted_band_dephasing","light_current_below_bath_in_projection",
        "heavy_current_requires_matching"}
    assert report["terminal_decision"]["closed_gates"]==[]
