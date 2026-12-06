"""Preserve 37 historical routes; append the V110 chart-1 unique-h confinement."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

import susy_v91_multipath_g1_frontier_master_audit as common

ROOT = Path(__file__).resolve().parent
OUT_JSON = ROOT/"SUSY_V110_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.json"
OUT_MD = ROOT/"SUSY_V110_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.md"
TEST_PATH = ROOT/"test_susy_v110_multipath_g1_frontier_master_audit.py"
PREVIOUS_PATH = ROOT/"SUSY_V109_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.json"
ROUTE_PATH = ROOT/"SUSY_V110_Q2_CHART1_UNIQUE_H_AUDIT.json"
EXPECTED_CORES = {"v109_master": "eb70d089173c490abd0f334b8c19740c84cd05dacd642064a9116d727f4a7b7c", "v110_route": "fc1e1616dec6fe21e909a8490fa79b2fc7ea05cfd4084344a981d28cd68b0f3d"}
NEXT_ID = "F111_REMAINING_REGULAR_CHARTS_CHART4_Q1_AND_COVARIANT_ACTION_REPAIR"
canonical_sha, file_sha, load_bound = common.canonical_sha, common.file_sha, common.load_bound


def content():
    previous = load_bound(PREVIOUS_PATH, EXPECTED_CORES["v109_master"])
    route = load_bound(ROUTE_PATH, EXPECTED_CORES["v110_route"])
    if route["input_core_hashes"]["v109_master"] != EXPECTED_CORES["v109_master"] or route["parent_obligation"] != previous["next_required_action"]["id"]:
        raise RuntimeError("the V110 parent edge or obligation changed")
    if route["next_required_action"]["id"] != NEXT_ID:
        raise RuntimeError("the F111 obligation changed")
    for report, base in ((previous, "susy_v109_multipath_g1_frontier_master_audit"), (route, "susy_v110_q2_chart1_unique_h_audit")):
        for name, pin in ((base+".py", "generator_sha256"), ("test_"+base+".py", "test_sha256")):
            if file_sha(ROOT/name) != report["artifact_hashes"][pin]:
                raise RuntimeError("bound integration source/test changed: "+name)
    for name, value in route["artifact_hashes"].items():
        if name.endswith(".py") and file_sha(ROOT/name) != value:
            raise RuntimeError("bound F110 helper source/test changed: "+name)
    helper = route["q2_chart1_unique_h"]
    if helper.get("core_sha256") != canonical_sha(helper):
        raise RuntimeError("noncanonical F110 helper")
    rows = copy.deepcopy(previous["route_matrix"])
    if len(rows) != 37 or [r["ordinal"] for r in rows] != list(range(1, 38)):
        raise RuntimeError("the complete 37-route historical record is required")
    chart = helper["regular_chart_1"]
    if chart["chart_excluded"] or chart["chart_solved"] or not chart["recovered_v107_ell3_ell2_mu4_mu3_mu2_cores"]:
        raise RuntimeError("chart-1 exclusion, solution, or lost V107 cores")
    if not chart["two_p_resultants_against_ell3_nonzero"]:
        raise RuntimeError("the complete chart-1 p-resultant atlas is required")
    decision = route["terminal_decision"]
    if any(decision[k] for k in ("Q2_solved", "Q2_excluded", "same_action_microscopic_parent_accepted", "theory_complete")) or decision["closed_gates"]:
        raise RuntimeError("no section or physical completion is accepted here")
    if set(route["gate_ledger"]) != {"G"+str(i) for i in range(1, 9)} or not all(v.startswith("OPEN:") for v in route["gate_ledger"].values()):
        raise RuntimeError("all branch gates remain open")
    rows.append({"ordinal": 38, "route_id": "B110", "name": "Q2 regular chart 1 unique-h reduction with two nonzero p-resultants against ell_3",
                 "accepted": False, "same_action_microscopic_completion": False,
                 "selected_exact_scaffolds": [
                     "on ell_4=0 the unique h is retained; chart 1 also requires ell_3=ell_2=0, after which C14,C13,C12 force mu_4=mu_3=mu_2=0",
                     "the remaining R1,C10 conditions are formed from V107 linear evaluations; five V107 cores are recovered by hash",
                     "each of those two uncleared polynomials has a nonzero p-resultant against ell_3, with R1 witnesses 95,29,87,34",
                     "chart 0, chart-4 common zeros, charts 3,2, zero-slope, Q1, target sections, rank and same-action physical repair remain unsolved",
                 ]})
    if any(r["accepted"] for r in rows):
        raise RuntimeError("no accepted extension exists in this ledger")
    card = copy.deepcopy(previous["consolidated_theory_card"])
    card.update({
        "accepted_extension_count": 0,
        "q2_chart1_unique_h": {
            "source": "V110 chart-1 unique-h certificate", "helper_core_sha256": helper["core_sha256"],
            "unique_h_from_ell4": True, "reduced_to_five_parent_cores_and_two_conditions": True,
            "v107_ell3_ell2_mu4_mu3_mu2_recovered": True, "two_p_resultants_against_ell3_nonzero": True,
            "chart1_confined_not_excluded": True, "Q2_solved": False, "Q2_excluded": False,
        },
        "all_original_quartic_sections_excluded": False, "all_original_rational_sections_excluded": False,
        "actual_original_nonzero_section_constructed": False, "actual_target_sections_constructed": False,
        "actual_original_MW_free_rank": None, "experimental_confirmation": False,
    })
    criteria = copy.deepcopy(previous["acceptance_criteria"])
    for row in criteria:
        if row["id"] == "A3":
            row["status"] = "Q2_CHART1_UNIQUE_H_CONFINED__CHART_0_CHART4_AND_Q1_UNSOLVED"
    return {"schema": "susy_v110_multipath_g1_frontier_master_v1", "version": "V110",
            "status": "V110_MASTER__CHART1_UNIQUE_H_CONFINED_NOT_EXCLUDED__ALL_BRANCH_GATES_OPEN",
            "input_core_hashes": copy.deepcopy(EXPECTED_CORES),
            "lineage": {"parent_master": "V109", "new_route": "B110", "parent_route_count": 37,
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
        raise RuntimeError("noncanonical V110 master")
    body = copy.deepcopy(out)
    body.pop("core_sha256")
    if body != content():
        raise RuntimeError("V110 master differs from its bound evidence")


def render_markdown(out):
    parts = ["# SUSY V110 multipath frontier master", "Status: "+out["status"], "Core SHA256: "+out["core_sha256"],
             "All 37 historical route records are preserved exactly. B110 is appended as unaccepted route 38. All G1-G8 remain OPEN and canonical V21 scope is unchanged.",
             "## What V110 proves",
             "Regular chart 1 is ell_4=ell_3=ell_2=0 with ell_1 nonzero. The V106 unique-h identity is retained. On that locus C14, C13 and C12 force mu_4=mu_3=mu_2=0.",
             "The remaining conditions are R1 and C10 at that unique h. They are formed from the V107 linear evaluations; five V107 cores are recovered by hash. Their uncleared p-degrees 37,38 are attained at t=2,3,5,7. Each specialized Sylvester determinant against ell_3 is nonzero. The R1 witnesses are 95,29,87,34. Chart 1 is confined to those common zeros and is not proved empty.",
             "Chart 0, chart-4 common zeros, charts 3,2, zero-slope and Q1 are untouched. Original rank stays 0..11 and torsion order 1; no section, covariant action, vacuum or empirical confirmation is established.",
             "## Next obligation", out["next_required_action"]["id"], out["next_required_action"]["primary"], out["next_required_action"]["parallel"],
             "[Detailed V110 derivation](SUSY_V110_Q2_CHART1_UNIQUE_H_AUDIT.md)", "## Primary sources"]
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
    print(json.dumps({"version": "V110", "core_sha256": out["core_sha256"], "route_count": len(out["route_matrix"]), "closed_gates": [], "next": NEXT_ID}, indent=2))


if __name__ == "__main__":
    main()
