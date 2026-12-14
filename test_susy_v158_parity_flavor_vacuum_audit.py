import json
import re
import xml.etree.ElementTree as ET

import numpy as np
import pytest

import susy_v158_parity_flavor_vacuum_audit as audit


def test_bound_report_and_scope():
    report = audit.build_report()
    assert report==json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert report["core_sha256"]==audit.common.canonical_sha(report)
    assert len(report["artifact_hashes"])==12
    doc = audit.OUT_MD.read_text(encoding="utf-8")
    assert doc==audit.render_markdown(report)
    svg = audit.OUT_SVG.read_text(encoding="utf-8")
    assert svg==audit.render_figure(report) and audit.OUT_SVG.name in doc
    assert len(ET.fromstring(svg).findall(".//{*}circle"))==6
    for path in re.findall(r"\]\(([^)]+\.(?:md|json))\)",doc):
        assert (audit.ROOT/path).is_file()

    v = report["vacuum"]
    assert len(v["cases"])==7
    assert 500<report["equality_temperature_GeV"]<650
    assert 0<report["energy_over_plateau"]<1.e-16
    for case in v["cases"]:
        for row in case["branches"]:
            assert row["positive"]==76 and row["lightest_GeV"]>900
            assert abs(row["vevs_GeV"]["A"])+abs(row["vevs_GeV"]["B"])<1.e-24
        mixed,plus,minus = case["branches"]
        assert mixed["vevs_GeV"]["C"]>9500
        assert plus["vevs_GeV"]["T"]>0>minus["vevs_GeV"]["T"]
        assert abs(plus["vevs_GeV"]["C"])+abs(minus["vevs_GeV"]["C"])<1.e-24
    assert all(x["gap_GeV4"]>1.e12 for x in v["cases"][:4])
    assert v["cases"][1]["mixed_over_radiation"]==pytest.approx(.09306,abs=1.e-5)
    assert v["cases"][6]["mixed_over_radiation"]<0
    assert v["mass_scan"][-1]["energy_GeV4"]>7000*v["radiation_GeV4"]
    lo,hi = report["matching"]["rows"]
    assert lo["delta_d_C"]==hi["delta_d_C"]==.25
    assert hi["retained_GeV4"]/lo["retained_GeV4"]==pytest.approx(1.e6)
    assert abs(lo["higher_F_at_zero_GeV4"])<1.e6
    nu = report["neutrinos"]
    assert max(nu["magnitudes"])<1 and nu["mixing_error"]<1.e-12
    assert max(report["running"]["high"])<.55
    assert np.isclose(sum(nu["masses_eV"]),.060061,atol=1.e-6)
    assert report["gate_ledger"]=={f"G{i}":"OPEN" for i in range(1,9)}
    assert {k for k,v in report["terminal_decision"].items() if v}=={
        "parity_trial_permits_portal","dirac_fit_representable","mixed_lowest_of_tested_central_branches",
        "retained_curvature_positive","early_energy_test_passes"}
    assert report["terminal_decision"]["closed_gates"]==[]
