import json
import re
import xml.etree.ElementTree as ET

import pytest

import susy_v162_vacuum_clock_audit as audit


def test_bound_and_reproducible():
    r = audit.build_report()
    assert r==json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert r["core_sha256"]==audit.common.canonical_sha(r)
    assert len(r["artifact_hashes"])==10
    doc = audit.OUT_MD.read_text(encoding="utf-8")
    assert doc==audit.render_markdown(r) and audit.OUT_SVG.name in doc
    for path in re.findall(r"\]\(([^)]+\.(?:md|json))\)",doc):
        assert (audit.ROOT/path).is_file()
    svg = audit.OUT_SVG.read_text(encoding="utf-8")
    assert svg==audit.render_figure(r)
    assert len(ET.fromstring(svg).findall(".//{*}polyline"))==3


def test_retirement_and_scope():
    r = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert r["retired"]["version"]=="V161"
    assert r["gate_ledger"]=={f"G{i}":"OPEN" for i in range(1,9)}
    assert r["terminal_decision"]["closed_gates"]==[]
    assert {k for k,v in r["terminal_decision"].items() if v}=={
        "constant_source_identity","stable_late_point_in_projection",
        "dust_history_excluded_for_log_clock","connected_family_bound_under_stated_assumptions"}
    q = r["thresholds"]
    assert q["h_GeV"]==pytest.approx(1.189927234e-42,rel=1.e-8,abs=0)
    assert q["rows"][2]["log10_speed"]<-1.e81
    assert q["rows"][3]["log10_speed"]>1.e82
    hist = r["history"]
    assert not hist["zero_current_today"]["healthy"]
    assert .12<hist["dust"]["z_limit"]<hist["all_beta_z_upper"]<.64
    assert r["extension"]["benchmark"]["maximum_span"]==41
    assert r["extension"]["required_to_allowed"]>1.e80
