"""Preserve 38 historical routes; append the V111 chart-0 unique-h confinement."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

import susy_v91_multipath_g1_frontier_master_audit as common

ROOT = Path(__file__).resolve().parent
OUT_JSON = ROOT/"SUSY_V111_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.json"
OUT_MD = ROOT/"SUSY_V111_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.md"
TEST_PATH = ROOT/"test_susy_v111_multipath_g1_frontier_master_audit.py"
PREVIOUS_PATH = ROOT/"SUSY_V110_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.json"
ROUTE_PATH = ROOT/"SUSY_V111_Q2_CHART0_UNIQUE_H_AUDIT.json"
EXPECTED_CORES = {"v110_master": "3c8a2ef7655f6ed3c080a704467f60eba075c3f42cbc086bb852b0047d2fa33b", "v111_route": "e005d99e228a3b1c79cdf42b7f089891ce82efa1eb50c6f8b5f5618146b7c6e9"}
NEXT_ID = "F112_CHART4_COMMON_ZEROS_Q1_AND_COVARIANT_ACTION_REPAIR"
canonical_sha, file_sha, load_bound = common.canonical_sha, common.file_sha, common.load_bound


def content():
    previous = load_bound(PREVIOUS_PATH, EXPECTED_CORES["v110_master"])
    route = load_bound(ROUTE_PATH, EXPECTED_CORES["v111_route"])
    if route["input_core_hashes"]["v110_master"] != EXPECTED_CORES["v110_master"] or route["parent_obligation"] != previous["next_required_action"]["id"]:
        raise RuntimeError("the V111 parent edge or obligation changed")
    if route["next_required_action"]["id"] != NEXT_ID:
        raise RuntimeError("the F112 obligation changed")
    for report, base in ((previous, "susy_v110_multipath_g1_frontier_master_audit"), (route, "susy_v111_q2_chart0_unique_h_audit")):
        for name, pin in ((base+".py", "generator_sha256"), ("test_"+base+".py", "test_sha256")):
            if file_sha(ROOT/name) != report["artifact_hashes"][pin]:
                raise RuntimeError("bound integration source/test changed: "+name)
    for name, value in route["artifact_hashes"].items():
        if name.endswith(".py") and file_sha(ROOT/name) != value:
            raise RuntimeError("bound F111 helper source/test changed: "+name)
    helper = route["q2_chart0_unique_h"]
    if helper.get("core_sha256") != canonical_sha(helper):
        raise RuntimeError("noncanonical F111 helper")
    rows = copy.deepcopy(previous["route_matrix"])
    if len(rows) != 38 or [r["ordinal"] for r in rows] != list(range(1, 39)):
        raise RuntimeError("the complete 38-route historical record is required")
    chart = helper["regular_chart_0"]
    if chart["chart_excluded"] or chart["chart_solved"] or not chart["recovered_v107_ell3_ell2_ell1_mu4_mu3_mu2_mu1_cores"]:
        raise RuntimeError("chart-0 exclusion, solution, or lost V107 cores")
    if not chart["one_p_resultant_against_ell3_nonzero"]:
        raise RuntimeError("the complete chart-0 p-resultant atlas is required")
    decision = route["terminal_decision"]
    if any(decision[k] for k in ("Q2_solved", "Q2_excluded", "same_action_microscopic_parent_accepted", "theory_complete")) or decision["closed_gates"]:
        raise RuntimeError("no section or physical completion is accepted here")
    if set(route["gate_ledger"]) != {"G"+str(i) for i in range(1, 9)} or not all(v.startswith("OPEN:") for v in route["gate_ledger"].values()):
        raise RuntimeError("all branch gates remain open")
    rows.append({"ordinal": 39, "route_id": "B111", "name": "Q2 regular chart 0 unique-h reduction with one nonzero p-resultant against ell_3",
                 "accepted": False, "same_action_microscopic_completion": False,
                 "selected_exact_scaffolds": [
                     "on ell_4=0 the unique h is retained; chart 0 also requires ell_3=ell_2=ell_1=0, after which C0j force mu_4=mu_3=mu_2=mu_1=0",
                     "the remaining R0 condition is formed from V107 linear evaluations as a^6 R0; seven V107 cores are recovered by hash",
                     "uncleared R0 has a nonzero p-resultant against ell_3, with witnesses 42,23,1,85",
                     "chart-4 common zeros, charts 3,2,1, zero-slope, Q1, target sections, rank and same-action physical repair remain unsolved",
                 ]})
    if any(r["accepted"] for r in rows):
        raise RuntimeError("no accepted extension exists in this ledger")
    card = copy.deepcopy(previous["consolidated_theory_card"])
    card.update({
        "accepted_extension_count": 0,
        "q2_chart0_unique_h": {
            "source": "V111 chart-0 unique-h certificate", "helper_core_sha256": helper["core_sha256"],
            "unique_h_from_ell4": True, "reduced_to_seven_parent_cores_and_R0": True,
            "v107_seven_parent_cores_recovered": True, "one_p_resultant_against_ell3_nonzero": True,
            "chart0_confined_not_excluded": True, "Q2_solved": False, "Q2_excluded": False,
        },
        "all_original_quartic_sections_excluded": False, "all_original_rational_sections_excluded": False,
        "actual_original_nonzero_section_constructed": False, "actual_target_sections_constructed": False,
        "actual_original_MW_free_rank": None, "experimental_confirmation": False,
    })
    criteria = copy.deepcopy(previous["acceptance_criteria"])
    for row in criteria:
        if row["id"] == "A3":
            row["status"] = "Q2_CHART0_UNIQUE_H_CONFINED__CHART4_AND_Q1_UNSOLVED"
    return {"schema": "susy_v111_multipath_g1_frontier_master_v1", "version": "V111",
            "status": "V111_MASTER__CHART0_UNIQUE_H_CONFINED_NOT_EXCLUDED__ALL_BRANCH_GATES_OPEN",
            "input_core_hashes": copy.deepcopy(EXPECTED_CORES),
            "lineage": {"parent_master": "V110", "new_route": "B111", "parent_route_count": 38,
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
        raise RuntimeError("noncanonical V111 master")
    body = copy.deepcopy(out)
    body.pop("core_sha256")
    if body != content():
        raise RuntimeError("V111 master differs from its bound evidence")


def render_markdown(out):
    parts = ["# SUSY V111 multipath frontier master", "Status: "+out["status"], "Core SHA256: "+out["core_sha256"],
             "All 38 historical route records are preserved exactly. B111 is appended as unaccepted route 39. All G1-G8 remain OPEN and canonical V21 scope is unchanged.",
             "## What V111 proves",
             "Regular chart 0 is ell_4=ell_3=ell_2=ell_1=0 with ell_0 nonzero. The V106 unique-h identity is retained. On that locus C04, C03, C02 and C01 force mu_4=mu_3=mu_2=mu_1=0.",
             "The remaining condition is R0 at that unique h, formed as a^6 R0 from the V107 linear evaluations. Seven V107 cores are recovered by hash. The uncleared R0 p-degree 45 is attained at t=2,3,5,7. The specialized Sylvester determinants against ell_3 are 42,23,1,85. Chart 0 is confined to those common zeros and is not proved empty.",
             "Chart-4 common zeros, charts 3,2,1, zero-slope and Q1 are untouched. Original rank stays 0..11 and torsion order 1; no section, covariant action, vacuum or empirical confirmation is established.",
             "## Next obligation", out["next_required_action"]["id"], out["next_required_action"]["primary"], out["next_required_action"]["parallel"],
             "[Detailed V111 derivation](SUSY_V111_Q2_CHART0_UNIQUE_H_AUDIT.md)", "## Primary sources"]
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
    print(json.dumps({"version": "V111", "core_sha256": out["core_sha256"], "route_count": len(out["route_matrix"]), "closed_gates": [], "next": NEXT_ID}, indent=2))


if __name__ == "__main__":
    main()
