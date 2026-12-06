"""Preserve 35 historical routes; append the V108 chart-3 unique-h confinement."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

import susy_v91_multipath_g1_frontier_master_audit as common

ROOT = Path(__file__).resolve().parent
OUT_JSON = ROOT/"SUSY_V108_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.json"
OUT_MD = ROOT/"SUSY_V108_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.md"
TEST_PATH = ROOT/"test_susy_v108_multipath_g1_frontier_master_audit.py"
PREVIOUS_PATH = ROOT/"SUSY_V107_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.json"
ROUTE_PATH = ROOT/"SUSY_V108_Q2_CHART3_UNIQUE_H_AUDIT.json"
EXPECTED_CORES = {"v107_master": "0ca298c85f2512f68e92819661d89715a976686c4cb738641dd8d03854f84ae5", "v108_route": "16eeab3be18829ae2da01eaeae4fdde2881d3fda46aaee0c989415b0c49f4afb"}
NEXT_ID = "F109_REMAINING_REGULAR_CHARTS_CHART4_Q1_AND_COVARIANT_ACTION_REPAIR"
canonical_sha, file_sha, load_bound = common.canonical_sha, common.file_sha, common.load_bound


def content():
    previous = load_bound(PREVIOUS_PATH, EXPECTED_CORES["v107_master"])
    route = load_bound(ROUTE_PATH, EXPECTED_CORES["v108_route"])
    if route["input_core_hashes"]["v107_master"] != EXPECTED_CORES["v107_master"] or route["parent_obligation"] != previous["next_required_action"]["id"]:
        raise RuntimeError("the V108 parent edge or obligation changed")
    if route["next_required_action"]["id"] != NEXT_ID:
        raise RuntimeError("the F109 obligation changed")
    for report, base in ((previous, "susy_v107_multipath_g1_frontier_master_audit"), (route, "susy_v108_q2_chart3_unique_h_audit")):
        for name, pin in ((base+".py", "generator_sha256"), ("test_"+base+".py", "test_sha256")):
            if file_sha(ROOT/name) != report["artifact_hashes"][pin]:
                raise RuntimeError("bound integration source/test changed: "+name)
    for name, value in route["artifact_hashes"].items():
        if name.endswith(".py") and file_sha(ROOT/name) != value:
            raise RuntimeError("bound F108 helper source/test changed: "+name)
    helper = route["q2_chart3_unique_h"]
    if helper.get("core_sha256") != canonical_sha(helper):
        raise RuntimeError("noncanonical F108 helper")
    rows = copy.deepcopy(previous["route_matrix"])
    if len(rows) != 35 or [r["ordinal"] for r in rows] != list(range(1, 36)):
        raise RuntimeError("the complete 35-route historical record is required")
    chart = helper["regular_chart_3"]
    if chart["chart_excluded"] or chart["chart_solved"] or not chart["recovered_v107_mu4_core"]:
        raise RuntimeError("chart-3 exclusion, solution, or lost V107 mu4 core")
    if not chart["four_p_resultants_against_mu4_nonzero"]:
        raise RuntimeError("the complete chart-3 p-resultant atlas is required")
    decision = route["terminal_decision"]
    if any(decision[k] for k in ("Q2_solved", "Q2_excluded", "same_action_microscopic_parent_accepted", "theory_complete")) or decision["closed_gates"]:
        raise RuntimeError("no section or physical completion is accepted here")
    if set(route["gate_ledger"]) != {"G"+str(i) for i in range(1, 9)} or not all(v.startswith("OPEN:") for v in route["gate_ledger"].values()):
        raise RuntimeError("all branch gates remain open")
    rows.append({"ordinal": 36, "route_id": "B108", "name": "Q2 regular chart 3 unique-h reduction with four nonzero p-resultants against mu_4",
                 "accepted": False, "same_action_microscopic_completion": False,
                 "selected_exact_scaffolds": [
                     "on ell_4=0 the unique h is retained; R4 and C43 then force mu_4=0, while C42,C41,C40 vanish automatically",
                     "the remaining R3,C32,C31,C30 conditions are formed from V107 linear evaluations; the mu_4 core hash is recovered",
                     "each of those four uncleared polynomials has a nonzero p-resultant against mu_4, with R3 witnesses 17,46,3,76",
                     "charts 2,1,0, chart-4 common zeros, zero-slope, Q1, target sections, rank and same-action physical repair remain unsolved",
                 ]})
    if any(r["accepted"] for r in rows):
        raise RuntimeError("no accepted extension exists in this ledger")
    card = copy.deepcopy(previous["consolidated_theory_card"])
    card.update({
        "accepted_extension_count": 0,
        "q2_chart3_unique_h": {
            "source": "V108 chart-3 unique-h certificate", "helper_core_sha256": helper["core_sha256"],
            "unique_h_from_ell4": True, "reduced_to_mu4_and_four_conditions": True,
            "v107_mu4_core_recovered": True, "four_p_resultants_against_mu4_nonzero": True,
            "chart3_confined_not_excluded": True, "Q2_solved": False, "Q2_excluded": False,
        },
        "all_original_quartic_sections_excluded": False, "all_original_rational_sections_excluded": False,
        "actual_original_nonzero_section_constructed": False, "actual_target_sections_constructed": False,
        "actual_original_MW_free_rank": None, "experimental_confirmation": False,
    })
    criteria = copy.deepcopy(previous["acceptance_criteria"])
    for row in criteria:
        if row["id"] == "A3":
            row["status"] = "Q2_CHART3_UNIQUE_H_CONFINED__CHARTS_2_1_0_CHART4_AND_Q1_UNSOLVED"
    return {"schema": "susy_v108_multipath_g1_frontier_master_v1", "version": "V108",
            "status": "V108_MASTER__CHART3_UNIQUE_H_CONFINED_NOT_EXCLUDED__ALL_BRANCH_GATES_OPEN",
            "input_core_hashes": copy.deepcopy(EXPECTED_CORES),
            "lineage": {"parent_master": "V107", "new_route": "B108", "parent_route_count": 35,
                        "parent_route_matrix_sha256": canonical_sha(previous["route_matrix"]),
                        "canonical_V21_gate_scope_unchanged": True, "this_master_gate_scope": "separate SUSY/C8 completion branch"},
            "route_matrix": rows, "acceptance_criteria": criteria, "consolidated_theory_card": card,
            "cross_sector_scope_checks": copy.deepcopy(route["cross_sector_scope_checks"]),
            "strict_master_decision": copy.deepcopy(decision), "gate_ledger": copy.deepcopy(route["gate_ledger"]),
            "next_required_action": copy.deepcopy(route["next_required_action"]), "primary_sources": copy.deepcopy(route["primary_sources"]),
            "artifact_hashes": {"generator_sha256": file_sha(Path(__file__)), "test_sha256": file_sha(TEST_PATH)}}


def build_report():
    out = content()
    out["core_sha256"] = canonical_sha(out)
    return out


def validate_report(out):
    if out.get("core_sha256") != canonical_sha(out):
        raise RuntimeError("noncanonical V108 master")
    body = copy.deepcopy(out)
    body.pop("core_sha256")
    if body != content():
        raise RuntimeError("V108 master differs from its bound evidence")


def render_markdown(out):
    parts = ["# SUSY V108 multipath frontier master", "Status: "+out["status"], "Core SHA256: "+out["core_sha256"],
             "All 35 historical route records are preserved exactly. B108 is appended as unaccepted route 36. All G1-G8 remain OPEN and canonical V21 scope is unchanged.",
             "## What V108 proves",
             "Regular chart 3 is ell_4=0 with ell_3 nonzero. The V106 unique-h identity is retained. On that locus R4=A2 mu_4^2 with A2 nonzero, so R4 vanishes iff mu_4 vanishes. C43=-ell_3 mu_4, so C43 vanishes iff mu_4 does. C42, C41 and C40 vanish automatically once both ell_4 and mu_4 vanish.",
             "The remaining conditions are R3, C32, C31 and C30 at that unique h. They are formed from the V107 linear evaluations; the mu_4 core hash is recovered. Their uncleared p-degrees 31,30,31,33 are attained at t=2,3,5,7. Each specialized Sylvester determinant against mu_4 is nonzero. The R3 witnesses are 17,46,3,76. Chart 3 is confined to those common zeros and is not proved empty.",
             "Charts 2,1,0, chart-4 common zeros, zero-slope and Q1 are untouched. Original rank stays 0..11 and torsion order 1; no section, covariant action, vacuum or empirical confirmation is established.",
             "## Next obligation", out["next_required_action"]["id"], out["next_required_action"]["primary"], out["next_required_action"]["parallel"],
             "[Detailed V108 derivation](SUSY_V108_Q2_CHART3_UNIQUE_H_AUDIT.md)", "## Primary sources"]
    return "\n\n".join(parts)+"\n\n"+"\n".join("- ["+r["use"]+"]("+r["url"]+")" for r in out["primary_sources"])+"\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    out = build_report()
    validate_report(out)
    if args.write:
        OUT_JSON.write_text(json.dumps(out, sort_keys=True, indent=2)+"\n", encoding="utf-8", newline="\n")
        OUT_MD.write_text(render_markdown(out), encoding="utf-8", newline="\n")
    print(json.dumps({"version": "V108", "core_sha256": out["core_sha256"], "route_count": len(out["route_matrix"]), "closed_gates": [], "next": NEXT_ID}, indent=2))


if __name__ == "__main__":
    main()
