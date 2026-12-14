import json
import re
import xml.etree.ElementTree as ET

import susy_v156_inflation_and_flavor_audit as audit


def test_bound_report_and_scope():
    report = audit.build_report()
    assert report==json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert report["core_sha256"]==audit.common.canonical_sha(report)
    assert len(report["artifact_hashes"])==14
    doc = audit.OUT_MD.read_text(encoding="utf-8")
    assert doc==audit.render_markdown(report)
    svg = audit.OUT_SVG.read_text(encoding="utf-8")
    assert svg==audit.render_figure(report) and audit.OUT_SVG.name in doc
    assert len(ET.fromstring(svg).findall(".//{*}circle"))==6
    for path in re.findall(r"\]\(([^)]+\.md)\)",doc):
        assert (audit.ROOT/path).is_file()

    direct = report["direct"]
    assert 6<direct["max_current_zero_contact"]<7
    assert direct["projected"][1]["pair_branch"]<direct["max_branch"]<direct["projected"][3]["pair_branch"]
    checks = report["linear_checks"]
    assert len(checks)==4
    for row in checks:
        a,b,c = row["crossings"]
        assert max(a["linear_energy_ratio"],b["linear_energy_ratio"])<1.e-5
        assert 50<c["linear_energy_ratio"]<80
        assert 0<row["width_times_return_time"]<1.e-12

    check = report["consistency"]
    assert check["original_shift_over_radiation"]>1.e5
    assert abs(check["holomorphic"]["vacuum_change_GeV4"])<1.e-12
    four,six = check["neutral_pairs"]
    assert 22<four["change_over_radiation"]<23
    assert 0<six["change_over_radiation"]<1.e-15
    assert check["diagonal_metric_change_GeV4"]<0
    assert 0<check["coefficient_for_radiation_equality"]<1.e-5
    assert check["diagonal_over_radiation"]>1.e5
    assert report["gate_ledger"]=={f"G{i}":"OPEN" for i in range(1,9)}
    assert {k for k,v in report["terminal_decision"].items() if v}=={
        "pivot_fit_conditional","linear_treatment_breaks_down",
        "two_body_example_under_V155_allowance","dirac_mixing_reconstructed",
        "local_flavor_inertia_positive_mod_gauge"}
    assert report["terminal_decision"]["closed_gates"]==[]
