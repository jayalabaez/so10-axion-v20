import json
import re
import xml.etree.ElementTree as ET

import susy_v163_two_field_screening_audit as audit


def test_bound_reproduction_and_documents():
    r = audit.build_report()
    assert r==json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert r["core_sha256"]==audit.common.canonical_sha(r)
    assert len(r["artifact_hashes"])==11
    doc = audit.OUT_MD.read_text(encoding="utf-8")
    assert doc==audit.render_markdown(r) and audit.OUT_SVG.name in doc
    for path in re.findall(r"\]\(([^)]+\.(?:md|json))\)",doc):
        assert (audit.ROOT/path).is_file()
    svg = audit.OUT_SVG.read_text(encoding="utf-8")
    assert svg==audit.render_figure(r)
    assert len(ET.fromstring(svg).findall(".//{*}rect"))==6


def test_conclusion_and_gates():
    r = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert r["gate_ledger"]=={f"G{i}":"OPEN" for i in range(1,9)}
    assert r["terminal_decision"]["closed_gates"]==[]
    assert {k for k,v in r["terminal_decision"].items() if v}=={
        "constant_translation_identity","local_late_checks_pass",
        "conventional_duration_excluded_in_class","close_tested_research_direction"}
    assert all(x["minimum_K"]>0 and x["minimum_F"]>0 for x in r["evolution"]["response"])
    assert r["era"]["bounds"]["maximum_N"]<1.67
    assert r["vacuum"]["late"]["speed_squared"]==.2
    assert r["vacuum"]["shifts"][1]["delta_s"]>4.e81
