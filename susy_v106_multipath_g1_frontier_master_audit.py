"""Preserve 33 historical routes; append the V106 reconstruction-chart confinement."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

import susy_v91_multipath_g1_frontier_master_audit as common

ROOT = Path(__file__).resolve().parent
OUT_JSON = ROOT/"SUSY_V106_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.json"
OUT_MD = ROOT/"SUSY_V106_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.md"
TEST_PATH = ROOT/"test_susy_v106_multipath_g1_frontier_master_audit.py"
PREVIOUS_PATH = ROOT/"SUSY_V105_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.json"
ROUTE_PATH = ROOT/"SUSY_V106_Q2_RECONSTRUCTION_CHART_AUDIT.json"
EXPECTED_CORES = {"v105_master": "fb349158ceae8970bf288921159b793de7a63f290f74499ca9e3c7e1a2e18c8d", "v106_route": "86725919141794239e1d8bf96bda76897ecb25a09baba325dee1668644b530dc"}
NEXT_ID = "F107_REMAINING_Q2_CHARTS_ZERO_SLOPE_TAILS_Q1_AND_COVARIANT_ACTION_REPAIR"
canonical_sha, file_sha, load_bound = common.canonical_sha, common.file_sha, common.load_bound


def content():
    previous = load_bound(PREVIOUS_PATH, EXPECTED_CORES["v105_master"])
    route = load_bound(ROUTE_PATH, EXPECTED_CORES["v106_route"])
    if route["input_core_hashes"]["v105_master"] != EXPECTED_CORES["v105_master"] or route["parent_obligation"] != previous["next_required_action"]["id"]:
        raise RuntimeError("the V106 parent edge or obligation changed")
    if route["next_required_action"]["id"] != NEXT_ID:
        raise RuntimeError("the F107 obligation changed")
    for report, base in ((previous, "susy_v105_multipath_g1_frontier_master_audit"), (route, "susy_v106_q2_reconstruction_chart_audit")):
        for name, pin in ((base+".py", "generator_sha256"), ("test_"+base+".py", "test_sha256")):
            if file_sha(ROOT/name) != report["artifact_hashes"][pin]:
                raise RuntimeError("bound integration source/test changed: "+name)
    for name, value in route["artifact_hashes"].items():
        if name.endswith(".py") and file_sha(ROOT/name) != value:
            raise RuntimeError("bound F106 helper source/test changed: "+name)
    helper = route["q2_reconstruction_charts"]
    if helper.get("core_sha256") != canonical_sha(helper):
        raise RuntimeError("noncanonical F106 helper")
    rows = copy.deepcopy(previous["route_matrix"])
    if len(rows) != 33 or [r["ordinal"] for r in rows] != list(range(1, 34)):
        raise RuntimeError("the complete 33-route historical record is required")
    if not helper["ell4_genuine_linear_on_Q2"]["a4_never_zero_on_Q2"]:
        raise RuntimeError("the ell_4 unit on Q2 was lost")
    if helper["zero_slope_chart"]["zero_slope_excluded"] or helper["regular_chart_4"]["chart_excluded"]:
        raise RuntimeError("no Q2 chart is excluded here")
    if helper["zero_slope_chart"]["witnesses_mod101"] != [1, 80, 6, 52]:
        raise RuntimeError("zero-slope p-resultant witnesses changed")
    if [row["C43_Res_h_mod101"] for row in helper["regular_chart_4"]["witnesses"]] != [81, 14, 16]:
        raise RuntimeError("the V105 C43 witnesses were not recovered")
    decision = route["terminal_decision"]
    if any(decision[k] for k in ("Q2_solved", "Q2_excluded", "same_action_microscopic_parent_accepted", "theory_complete")) or decision["closed_gates"]:
        raise RuntimeError("no section or physical completion is accepted here")
    if set(route["gate_ledger"]) != {"G"+str(i) for i in range(1, 9)} or not all(v.startswith("OPEN:") for v in route["gate_ledger"].values()):
        raise RuntimeError("all branch gates remain open")
    rows.append({"ordinal": 34, "route_id": "B106", "name": "Q2 ell_4 genuine linear identity, zero-slope p-resultant confinement and chart-4 four-projection atlas",
                 "accepted": False, "same_action_microscopic_completion": False,
                 "selected_exact_scaffolds": [
                     "on Q2, ell_4 = a4 h+b4 with a4 a unit times t^9 M^2, so a4 never vanishes and h is unique on the zero-slope chart",
                     "Res_h(ell_4,ell_3) and Res_h(ell_4,mu_4) have a nonzero 19x19 p-resultant with witnesses 1,80,6,52 mod101; zero-slope is confined, not excluded",
                     "regular chart 4 is confined to the common zeros of four nonzero h-resultants, recovering the corrected C43 values 81,14,16",
                     "regular charts 3,2,1,0, Q1, target sections, rank and same-action physical repair remain unsolved",
                 ]})
    if any(r["accepted"] for r in rows):
        raise RuntimeError("no accepted extension exists in this ledger")
    card = copy.deepcopy(previous["consolidated_theory_card"])
    card.update({
        "accepted_extension_count": 0,
        "q2_core_reduction": {"source": "corrected V105 original-residual certificate, still active", "helper_core_sha256": previous["consolidated_theory_card"]["q2_core_reduction"]["helper_core_sha256"],
                              "Q2_confined_to_proper_subvariety": True, "corrected_determinants_mod101": [81, 14, 16],
                              "all_five_residuals_reconstructed": True, "regular_reconstruction_charts": 5,
                              "zero_slope_original_field_square_condition_retained": True, "Q2_solved": False, "Q2_excluded": False},
        "q2_reconstruction_charts": {
            "source": "V106 reconstruction-chart certificate", "helper_core_sha256": helper["core_sha256"],
            "ell4_genuine_linear_on_Q2": True, "zero_slope_confined_not_excluded": True,
            "zero_slope_p_resultant_mod101": [1, 80, 6, 52],
            "chart4_four_h_resultants_nonzero": True, "chart4_C43_mod101": [81, 14, 16],
            "Q2_solved": False, "Q2_excluded": False,
        },
        "all_original_quartic_sections_excluded": False, "all_original_rational_sections_excluded": False,
        "actual_original_nonzero_section_constructed": False, "actual_target_sections_constructed": False,
        "actual_original_MW_free_rank": None, "experimental_confirmation": False,
    })
    criteria = copy.deepcopy(previous["acceptance_criteria"])
    for row in criteria:
        if row["id"] == "A3":
            row["status"] = "Q2_ELL4_LINEAR__ZERO_SLOPE_AND_CHART4_CONFINED__Q1_Q2_UNSOLVED"
    return {"schema": "susy_v106_multipath_g1_frontier_master_v1", "version": "V106",
            "status": "V106_MASTER__Q2_ELL4_LINEAR__ZERO_SLOPE_AND_CHART4_CONFINED_NOT_EXCLUDED__ALL_BRANCH_GATES_OPEN",
            "input_core_hashes": copy.deepcopy(EXPECTED_CORES),
            "lineage": {"parent_master": "V105", "new_route": "B106", "parent_route_count": 33,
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
        raise RuntimeError("noncanonical V106 master")
    body = copy.deepcopy(out)
    body.pop("core_sha256")
    if body != content():
        raise RuntimeError("V106 master differs from its bound evidence")


def render_markdown(out):
    parts = ["# SUSY V106 multipath frontier master", "Status: "+out["status"], "Core SHA256: "+out["core_sha256"],
             "All 33 historical route records are preserved exactly. B106 is appended as unaccepted route 34. All G1-G8 remain OPEN and canonical V21 scope is unchanged.",
             "## What V106 proves",
             "On the surviving Q2 chart, the V105 coefficient ell_4 is genuinely linear in h: its leading coefficient is exactly a unit times t^9 M^2, hence never zero on Q2. The zero-slope reconstruction chart therefore determines a unique h, and the pair Res_h(ell_4,ell_3), Res_h(ell_4,mu_4) has a nonzero 19-by-19 p-resultant with witnesses 1,80,6,52 modulo 101. Zero-slope is confined to a proper (t,p) subvariety; it is not excluded, because a nonconstant t-resultant does not kill its own roots.",
             "Regular chart 4 is confined to the common zeros of four nonzero h-resultants. The leading pair recovers the corrected V105 values 81,14,16. The remaining three are 25,24,3; 56,89,74; 9,49,48. That common zero is not proved empty. Charts 3,2,1,0 and Q1 are untouched.",
             "## Unchanged physics",
             "The remaining t,p,h equations have not been solved. Original rank stays 0..11 and torsion order 1; no section, rank increase, full covariant action, quantum inflow, vacuum or empirical confirmation is established.",
             "## Next obligation", out["next_required_action"]["id"], out["next_required_action"]["primary"], out["next_required_action"]["parallel"],
             "[Detailed V106 derivation](SUSY_V106_Q2_RECONSTRUCTION_CHART_AUDIT.md)", "## Primary sources"]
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
    print(json.dumps({"version": "V106", "core_sha256": out["core_sha256"], "route_count": len(out["route_matrix"]), "closed_gates": [], "next": NEXT_ID}, indent=2))


if __name__ == "__main__":
    main()
