"""Preserve 36 historical routes; append the V109 chart-2 unique-h confinement."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

import susy_v91_multipath_g1_frontier_master_audit as common

ROOT = Path(__file__).resolve().parent
OUT_JSON = ROOT/"SUSY_V109_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.json"
OUT_MD = ROOT/"SUSY_V109_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.md"
TEST_PATH = ROOT/"test_susy_v109_multipath_g1_frontier_master_audit.py"
PREVIOUS_PATH = ROOT/"SUSY_V108_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.json"
ROUTE_PATH = ROOT/"SUSY_V109_Q2_CHART2_UNIQUE_H_AUDIT.json"
EXPECTED_CORES = {"v108_master": "ca8dbcfca674b942d27999e46b8fab5849e64a8d84758fbd5db4537977dd75ba", "v109_route": "6375a0bea0e7592bed47a8734fbe2604c8fd2ad3cd5f8538c03edd1d880f0dfa"}
NEXT_ID = "F110_REMAINING_REGULAR_CHARTS_CHART4_Q1_AND_COVARIANT_ACTION_REPAIR"
canonical_sha, file_sha, load_bound = common.canonical_sha, common.file_sha, common.load_bound


def content():
    previous = load_bound(PREVIOUS_PATH, EXPECTED_CORES["v108_master"])
    route = load_bound(ROUTE_PATH, EXPECTED_CORES["v109_route"])
    if route["input_core_hashes"]["v108_master"] != EXPECTED_CORES["v108_master"] or route["parent_obligation"] != previous["next_required_action"]["id"]:
        raise RuntimeError("the V109 parent edge or obligation changed")
    if route["next_required_action"]["id"] != NEXT_ID:
        raise RuntimeError("the F110 obligation changed")
    for report, base in ((previous, "susy_v108_multipath_g1_frontier_master_audit"), (route, "susy_v109_q2_chart2_unique_h_audit")):
        for name, pin in ((base+".py", "generator_sha256"), ("test_"+base+".py", "test_sha256")):
            if file_sha(ROOT/name) != report["artifact_hashes"][pin]:
                raise RuntimeError("bound integration source/test changed: "+name)
    for name, value in route["artifact_hashes"].items():
        if name.endswith(".py") and file_sha(ROOT/name) != value:
            raise RuntimeError("bound F109 helper source/test changed: "+name)
    helper = route["q2_chart2_unique_h"]
    if helper.get("core_sha256") != canonical_sha(helper):
        raise RuntimeError("noncanonical F109 helper")
    rows = copy.deepcopy(previous["route_matrix"])
    if len(rows) != 36 or [r["ordinal"] for r in rows] != list(range(1, 37)):
        raise RuntimeError("the complete 36-route historical record is required")
    chart = helper["regular_chart_2"]
    if chart["chart_excluded"] or chart["chart_solved"] or not chart["recovered_v107_ell3_mu4_mu3_cores"]:
        raise RuntimeError("chart-2 exclusion, solution, or lost V107 cores")
    if not chart["three_p_resultants_against_ell3_nonzero"]:
        raise RuntimeError("the complete chart-2 p-resultant atlas is required")
    decision = route["terminal_decision"]
    if any(decision[k] for k in ("Q2_solved", "Q2_excluded", "same_action_microscopic_parent_accepted", "theory_complete")) or decision["closed_gates"]:
        raise RuntimeError("no section or physical completion is accepted here")
    if set(route["gate_ledger"]) != {"G"+str(i) for i in range(1, 9)} or not all(v.startswith("OPEN:") for v in route["gate_ledger"].values()):
        raise RuntimeError("all branch gates remain open")
    rows.append({"ordinal": 37, "route_id": "B109", "name": "Q2 regular chart 2 unique-h reduction with three nonzero p-resultants against ell_3",
                 "accepted": False, "same_action_microscopic_completion": False,
                 "selected_exact_scaffolds": [
                     "on ell_4=0 the unique h is retained; chart 2 also requires ell_3=0, after which C24 and C23 force mu_4=mu_3=0",
                     "the remaining R2,C21,C20 conditions are formed from V107 linear evaluations; the ell_3, mu_4 and mu_3 core hashes are recovered",
                     "each of those three uncleared polynomials has a nonzero p-resultant against ell_3, with R2 witnesses 52,66,99,41",
                     "charts 1,0, chart-4 common zeros, chart 3, zero-slope, Q1, target sections, rank and same-action physical repair remain unsolved",
                 ]})
    if any(r["accepted"] for r in rows):
        raise RuntimeError("no accepted extension exists in this ledger")
    card = copy.deepcopy(previous["consolidated_theory_card"])
    card.update({
        "accepted_extension_count": 0,
        "q2_chart2_unique_h": {
            "source": "V109 chart-2 unique-h certificate", "helper_core_sha256": helper["core_sha256"],
            "unique_h_from_ell4": True, "reduced_to_ell3_mu4_mu3_and_three_conditions": True,
            "v107_ell3_mu4_mu3_recovered": True, "three_p_resultants_against_ell3_nonzero": True,
            "chart2_confined_not_excluded": True, "Q2_solved": False, "Q2_excluded": False,
        },
        "all_original_quartic_sections_excluded": False, "all_original_rational_sections_excluded": False,
        "actual_original_nonzero_section_constructed": False, "actual_target_sections_constructed": False,
        "actual_original_MW_free_rank": None, "experimental_confirmation": False,
    })
    criteria = copy.deepcopy(previous["acceptance_criteria"])
    for row in criteria:
        if row["id"] == "A3":
            row["status"] = "Q2_CHART2_UNIQUE_H_CONFINED__CHARTS_1_0_CHART4_AND_Q1_UNSOLVED"
    return {"schema": "susy_v109_multipath_g1_frontier_master_v1", "version": "V109",
            "status": "V109_MASTER__CHART2_UNIQUE_H_CONFINED_NOT_EXCLUDED__ALL_BRANCH_GATES_OPEN",
            "input_core_hashes": copy.deepcopy(EXPECTED_CORES),
            "lineage": {"parent_master": "V108", "new_route": "B109", "parent_route_count": 36,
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
        raise RuntimeError("noncanonical V109 master")
    body = copy.deepcopy(out)
    body.pop("core_sha256")
    if body != content():
        raise RuntimeError("V109 master differs from its bound evidence")


def render_markdown(out):
    parts = ["# SUSY V109 multipath frontier master", "Status: "+out["status"], "Core SHA256: "+out["core_sha256"],
             "All 36 historical route records are preserved exactly. B109 is appended as unaccepted route 37. All G1-G8 remain OPEN and canonical V21 scope is unchanged.",
             "## What V109 proves",
             "Regular chart 2 is ell_4=ell_3=0 with ell_2 nonzero. The V106 unique-h identity is retained. On that locus C24=ell_2 mu_4 and C23=ell_2 mu_3, so those vanishings force mu_4=mu_3=0.",
             "The remaining conditions are R2, C21 and C20 at that unique h. They are formed from the V107 linear evaluations; the ell_3, mu_4 and mu_3 core hashes are recovered. Their uncleared p-degrees 35,33,37 are attained at t=2,3,5,7. Each specialized Sylvester determinant against ell_3 is nonzero. The R2 witnesses are 52,66,99,41. Chart 2 is confined to those common zeros and is not proved empty.",
             "Charts 1,0, chart-4 common zeros, chart 3, zero-slope and Q1 are untouched. Original rank stays 0..11 and torsion order 1; no section, covariant action, vacuum or empirical confirmation is established.",
             "## Next obligation", out["next_required_action"]["id"], out["next_required_action"]["primary"], out["next_required_action"]["parallel"],
             "[Detailed V109 derivation](SUSY_V109_Q2_CHART2_UNIQUE_H_AUDIT.md)", "## Primary sources"]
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
    print(json.dumps({"version": "V109", "core_sha256": out["core_sha256"], "route_count": len(out["route_matrix"]), "closed_gates": [], "next": NEXT_ID}, indent=2))


if __name__ == "__main__":
    main()
