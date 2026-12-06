"""Preserve 34 historical routes; append the V107 zero-slope tail confinement."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

import susy_v91_multipath_g1_frontier_master_audit as common

ROOT = Path(__file__).resolve().parent
OUT_JSON = ROOT/"SUSY_V107_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.json"
OUT_MD = ROOT/"SUSY_V107_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.md"
TEST_PATH = ROOT/"test_susy_v107_multipath_g1_frontier_master_audit.py"
PREVIOUS_PATH = ROOT/"SUSY_V106_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.json"
ROUTE_PATH = ROOT/"SUSY_V107_Q2_ZERO_SLOPE_TAIL_AUDIT.json"
EXPECTED_CORES = {"v106_master": "e1788f1d857ecf256bdde64b31e0ed4f1ee78431e35ee7e80111cdfd361526be", "v107_route": "dbfd4c96e66ac7db7e27bd28699aa8137d041b1f76463d56e139d24d7e98b26c"}
NEXT_ID = "F108_CHART4_COMMON_ZEROS_REGULAR_CHARTS_Q1_AND_COVARIANT_ACTION_REPAIR"
canonical_sha, file_sha, load_bound = common.canonical_sha, common.file_sha, common.load_bound


def content():
    previous = load_bound(PREVIOUS_PATH, EXPECTED_CORES["v106_master"])
    route = load_bound(ROUTE_PATH, EXPECTED_CORES["v107_route"])
    if route["input_core_hashes"]["v106_master"] != EXPECTED_CORES["v106_master"] or route["parent_obligation"] != previous["next_required_action"]["id"]:
        raise RuntimeError("the V107 parent edge or obligation changed")
    if route["next_required_action"]["id"] != NEXT_ID:
        raise RuntimeError("the F108 obligation changed")
    for report, base in ((previous, "susy_v106_multipath_g1_frontier_master_audit"), (route, "susy_v107_q2_zero_slope_tail_audit")):
        for name, pin in ((base+".py", "generator_sha256"), ("test_"+base+".py", "test_sha256")):
            if file_sha(ROOT/name) != report["artifact_hashes"][pin]:
                raise RuntimeError("bound integration source/test changed: "+name)
    for name, value in route["artifact_hashes"].items():
        if name.endswith(".py") and file_sha(ROOT/name) != value:
            raise RuntimeError("bound F107 helper source/test changed: "+name)
    helper = route["q2_zero_slope_tails"]
    if helper.get("core_sha256") != canonical_sha(helper):
        raise RuntimeError("noncanonical F107 helper")
    rows = copy.deepcopy(previous["route_matrix"])
    if len(rows) != 34 or [r["ordinal"] for r in rows] != list(range(1, 35)):
        raise RuntimeError("the complete 34-route historical record is required")
    tails = helper["zero_slope_tails"]
    if tails["zero_slope_excluded"] or not tails["recovered_v106_ell3_and_mu4_cores"]:
        raise RuntimeError("zero-slope exclusion or lost V106 cores")
    if len(tails["necessary_h_free_cores"]) != 9 or len(tails["p_resultants_against_ell3"]) != 8:
        raise RuntimeError("the complete tail atlas is required")
    decision = route["terminal_decision"]
    if any(decision[k] for k in ("Q2_solved", "Q2_excluded", "same_action_microscopic_parent_accepted", "theory_complete")) or decision["closed_gates"]:
        raise RuntimeError("no section or physical completion is accepted here")
    if set(route["gate_ledger"]) != {"G"+str(i) for i in range(1, 9)} or not all(v.startswith("OPEN:") for v in route["gate_ledger"].values()):
        raise RuntimeError("all branch gates remain open")
    rows.append({"ordinal": 35, "route_id": "B107", "name": "Q2 zero-slope nine-core tail atlas with eight nonzero p-resultants against ell_3",
                 "accepted": False, "same_action_microscopic_completion": False,
                 "selected_exact_scaffolds": [
                     "the V106 ell_4 linear identity is retained, so zero-slope still determines a unique h",
                     "all nine Res_h(ell_4, ell_i/mu_j) cores are constructed; ell_3 and mu_4 recover the V106 hashes; none is a unit on Q2",
                     "each of the other eight cores has a nonzero p-resultant against ell_3, recovering the V106 mu4 witnesses 1,80,6,52",
                     "regular charts 4,3,2,1,0, Q1, target sections, rank and same-action physical repair remain unsolved",
                 ]})
    if any(r["accepted"] for r in rows):
        raise RuntimeError("no accepted extension exists in this ledger")
    card = copy.deepcopy(previous["consolidated_theory_card"])
    card.update({
        "accepted_extension_count": 0,
        "q2_zero_slope_tails": {
            "source": "V107 zero-slope tail certificate", "helper_core_sha256": helper["core_sha256"],
            "nine_h_free_cores": True, "eight_p_resultants_against_ell3": True,
            "v106_ell3_mu4_recovered": True, "zero_slope_confined_not_excluded": True,
            "Q2_solved": False, "Q2_excluded": False,
        },
        "all_original_quartic_sections_excluded": False, "all_original_rational_sections_excluded": False,
        "actual_original_nonzero_section_constructed": False, "actual_target_sections_constructed": False,
        "actual_original_MW_free_rank": None, "experimental_confirmation": False,
    })
    criteria = copy.deepcopy(previous["acceptance_criteria"])
    for row in criteria:
        if row["id"] == "A3":
            row["status"] = "Q2_ZERO_SLOPE_NINE_CORES__CHART4_AND_Q1_UNSOLVED"
    return {"schema": "susy_v107_multipath_g1_frontier_master_v1", "version": "V107",
            "status": "V107_MASTER__ZERO_SLOPE_NINE_CORES_AND_EIGHT_P_RESULTANTS__ALL_BRANCH_GATES_OPEN",
            "input_core_hashes": copy.deepcopy(EXPECTED_CORES),
            "lineage": {"parent_master": "V106", "new_route": "B107", "parent_route_count": 34,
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
        raise RuntimeError("noncanonical V107 master")
    body = copy.deepcopy(out)
    body.pop("core_sha256")
    if body != content():
        raise RuntimeError("V107 master differs from its bound evidence")


def render_markdown(out):
    parts = ["# SUSY V107 multipath frontier master", "Status: "+out["status"], "Core SHA256: "+out["core_sha256"],
             "All 34 historical route records are preserved exactly. B107 is appended as unaccepted route 35. All G1-G8 remain OPEN and canonical V21 scope is unchanged.",
             "## What V107 proves",
             "The V106 fact that ell_4 is genuinely linear on Q2 is retained. The zero-slope chart therefore still determines a unique h. V107 constructs all nine h-free cores Res_h(ell_4, ell_i) and Res_h(ell_4, mu_j). The ell_3 and mu_4 cores recover the V106 hashes. None is a unit on Q2.",
             "Each of the other eight cores has a nonzero p-resultant against the ell_3 core, with fixed degrees attained at t=2,3,5,7. The mu_4 row recovers 1,80,6,52. Zero-slope is confined to the common zeros of nine nonzero (t,p) polynomials and is not excluded.",
             "Regular chart 4, charts 3,2,1,0 and Q1 are untouched. Original rank stays 0..11 and torsion order 1; no section, covariant action, vacuum or empirical confirmation is established.",
             "## Next obligation", out["next_required_action"]["id"], out["next_required_action"]["primary"], out["next_required_action"]["parallel"],
             "[Detailed V107 derivation](SUSY_V107_Q2_ZERO_SLOPE_TAIL_AUDIT.md)", "## Primary sources"]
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
    print(json.dumps({"version": "V107", "core_sha256": out["core_sha256"], "route_count": len(out["route_matrix"]), "closed_gates": [], "next": NEXT_ID}, indent=2))


if __name__ == "__main__":
    main()
