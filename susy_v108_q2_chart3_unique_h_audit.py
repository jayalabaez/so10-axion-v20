"""F108 route audit: bind regular chart 3 unique-h confinement to the V107 frontier."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

import susy_v91_multipath_g1_frontier_master_audit as common
import v108_q2_chart3_unique_h_audit as helper

ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V108_Q2_CHART3_UNIQUE_H_AUDIT"
OUT_JSON, OUT_MD = (ROOT/(STEM+extension) for extension in (".json", ".md"))
TEST_PATH = ROOT/"test_susy_v108_q2_chart3_unique_h_audit.py"
PARENTS = copy.deepcopy(helper.PARENTS)
NEXT_ID = "F109_REMAINING_REGULAR_CHARTS_CHART4_Q1_AND_COVARIANT_ACTION_REPAIR"
STATUS = "V108_CHART3_UNIQUE_H_CONFINED_NOT_EXCLUDED__ALL_GATES_OPEN"
canonical_sha, file_sha = common.canonical_sha, common.file_sha


def crosscheck(inputs, certificate):
    parent = inputs["v107_route"]["q2_zero_slope_tails"]
    if certificate["bound_v107_helper_core"] != helper.PARENT_HELPER_CORE:
        raise RuntimeError("F108 helper does not bind the V107 certificate")
    if certificate["preserved_frontier"] != parent["preserved_frontier"]:
        raise RuntimeError("the original rank/torsion frontier changed")
    chart = certificate["regular_chart_3"]
    if chart["recovered_mu4_core_sha256"] != helper.MU4_CORE_SHA:
        raise RuntimeError("the V107 mu4 core was not recovered")
    if chart["chart_solved"] or chart["chart_excluded"]:
        raise RuntimeError("chart 3 may be neither solved nor excluded")
    if [row["R3_Res_p_against_mu4_mod101"] for row in chart["witnesses"]] != [17, 46, 3, 76]:
        raise RuntimeError("the chart-3 R3 witnesses changed")
    if certificate["untouched_charts"]["Q1_advanced"] or certificate["untouched_charts"]["regular_chart_4_common_zeros_decided"]:
        raise RuntimeError("untouched charts were silently decided")
    for key in ("Q2_solved", "Q2_excluded", "theory_complete"):
        if certificate["terminal_decision"][key]:
            raise RuntimeError("unsupported section or theory promotion")
    return {"identical_original_member_and_rank_torsion_frontier": True,
            "chart3_reduced_to_mu4_plus_four_unique_h_conditions": True,
            "v107_mu4_core_recovered": True,
            "four_nonzero_p_resultants_against_mu4": True,
            "no_gate_or_physical_parent_accepted": True}


def content():
    inputs = helper.load_inputs()
    certificate = helper.build_certificate()
    if certificate.get("core_sha256") != canonical_sha(certificate):
        raise RuntimeError("noncanonical F108 helper")
    gates = copy.deepcopy(inputs["v107_route"]["gate_ledger"])
    gates["G8"] = ("OPEN: on regular chart 3, ell_4=0 fixes a unique h and forces mu_4=0. The remaining "
                   "R3,C32,C31,C30 conditions at that h have nonzero p-resultants against the V107 mu_4 core "
                   "(R3 witnesses 17,46,3,76 mod101). Chart 3 is confined, not excluded. Chart 4, charts 2,1,0, "
                   "zero-slope, Q1, target37/148 tails and exact rank remain unsolved.")
    return {
        "schema": "susy_v108_q2_chart3_unique_h_route_v1", "version": "V108", "status": STATUS,
        "input_core_hashes": {k: v[1] for k, v in PARENTS.items()},
        "scope": "Separate SUSY/C8 branch. Canonical V21 physical evidence, frozen historical files and all open gates are preserved. Correctness is not inferred from canonical hashes or self-consistent snapshots.",
        "parent_obligation": helper.PARENT_OBLIGATION,
        "q2_chart3_unique_h": certificate,
        "cross_sector_scope_checks": crosscheck(inputs, certificate),
        "terminal_decision": copy.deepcopy(certificate["terminal_decision"]),
        "gate_ledger": gates,
        "next_required_action": {
            "id": NEXT_ID,
            "primary": "Open regular charts 2,1,0 by the same unique-h method, or compute a fixed-degree resultant chain for the four chart-4 projection polynomials, or advance Q1. A further t-resultant may confine or exclude a chart only with universal degrees; an X=1 emptiness inference is not a generic certificate. No isolated modular no-point search or equation count certifies emptiness.",
            "parallel": "The full physics obligation remains unchanged: construct actual globally normal-covariant tensors or a lifted diagonal structure, then a same-action QK/F/D vacuum, full Gammahat anomaly/inflow and Higgs-zero matching. Solve the height37/148 global tails with primitivity and complete the soft spectrum, unification and cosmology. A formal tensor line or inverse eta character is not a constructed physical repair.",
        },
        "artifact_hashes": {"generator_sha256": file_sha(Path(__file__)), "test_sha256": file_sha(TEST_PATH),
                            "v108_q2_chart3_unique_h_audit.py": file_sha(ROOT/"v108_q2_chart3_unique_h_audit.py"),
                            "test_v108_q2_chart3_unique_h_audit.py": file_sha(ROOT/"test_v108_q2_chart3_unique_h_audit.py")},
        "primary_sources": copy.deepcopy(certificate["primary_sources"]),
    }


def build_report():
    out = content()
    out["core_sha256"] = canonical_sha(out)
    return out


def validate_report(out):
    if out.get("core_sha256") != canonical_sha(out):
        raise RuntimeError("noncanonical V108 route")
    body = copy.deepcopy(out)
    body.pop("core_sha256")
    if body != content():
        raise RuntimeError("V108 route differs from its fresh derivation")


def render_markdown(out):
    chart = out["q2_chart3_unique_h"]["regular_chart_3"]
    sections = [
        "# SUSY V108: regular chart 3 after unique h",
        "Status: "+out["status"], "Core SHA256: "+out["core_sha256"],
        "All G1-G8 remain OPEN. This checkpoint opens the V105 regular chart with first nonzero ell_3. It does not solve Q2, exclude Q2, construct a physical target, or complete the theory.",
        "## Chart 3 collapses to mu_4=0 plus four unique-h equations",
        "Regular chart 3 is ell_4=0 and ell_3 nonzero. V106 already proved that ell_4=0 fixes a unique h on Q2. On that locus R4=A2 mu_4^2 with A2 nonzero, so R4 vanishes iff mu_4 vanishes. C43=-ell_3 mu_4, so C43 vanishes iff mu_4 does. C42, C41 and C40 vanish automatically once both ell_4 and mu_4 vanish. The remaining conditions are R3=C32=C31=C30=0 at that unique h.",
        "A1 and A0 are independent of h. The four remaining polynomials are therefore explicit combinations of the V107 linear evaluations of ell_i and mu_j. The V107 mu_4 core is recovered by hash.",
        "## Four nonzero p-resultants against mu_4",
        "The uncleared p-degrees of R3, C32, C31, C30 are 31, 30, 31, 33, five more than the M^5-cleared cores, and are attained at t=2,3,5,7. Each specialized Sylvester determinant against the mu_4 core is nonzero, and the four t-values are not constant. The R3 witnesses are 17,46,3,76. Chart 3 therefore lies in the common zeros of P_mu4 and four further nonzero (t,p) conditions. That locus is not proved empty. The overlap ell_3=0 is the zero-slope chart and is not decided here. Chart 4, charts 2,1,0 and Q1 are untouched.",
        "## Unchanged physics and next obligation",
        "Original rank bounds 0..11, torsion order 1, both height-37/148 target systems, and the normal-covariance/anomaly obstructions retain their previous scope.",
        out["next_required_action"]["id"], out["next_required_action"]["primary"], out["next_required_action"]["parallel"],
        "## Primary sources",
    ]
    return "\n\n".join(sections)+"\n\n"+"\n".join("- ["+r["use"]+"]("+r["url"]+")" for r in out["primary_sources"])+"\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    out = build_report()
    validate_report(out)
    if args.write:
        OUT_JSON.write_text(json.dumps(out, sort_keys=True, indent=2)+"\n", encoding="utf-8", newline="\n")
        OUT_MD.write_text(render_markdown(out), encoding="utf-8", newline="\n")
    print(json.dumps({"version": "V108", "core_sha256": out["core_sha256"], "closed_gates": [], "next": NEXT_ID}, indent=2))


if __name__ == "__main__":
    main()
