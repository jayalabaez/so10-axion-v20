"""F109 route audit: bind regular chart 2 unique-h confinement to the V108 frontier."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

import susy_v91_multipath_g1_frontier_master_audit as common
import v109_q2_chart2_unique_h_audit as helper

ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V109_Q2_CHART2_UNIQUE_H_AUDIT"
OUT_JSON, OUT_MD = (ROOT/(STEM+extension) for extension in (".json", ".md"))
TEST_PATH = ROOT/"test_susy_v109_q2_chart2_unique_h_audit.py"
PARENTS = copy.deepcopy(helper.PARENTS)
NEXT_ID = "F110_REMAINING_REGULAR_CHARTS_CHART4_Q1_AND_COVARIANT_ACTION_REPAIR"
STATUS = "V109_CHART2_UNIQUE_H_CONFINED_NOT_EXCLUDED__ALL_GATES_OPEN"
canonical_sha, file_sha = common.canonical_sha, common.file_sha


def crosscheck(inputs, certificate):
    parent = inputs["v108_route"]["q2_chart3_unique_h"]
    if certificate["bound_v108_helper_core"] != helper.PARENT_HELPER_CORE:
        raise RuntimeError("F109 helper does not bind the V108 certificate")
    if certificate["preserved_frontier"] != parent["preserved_frontier"]:
        raise RuntimeError("the original rank/torsion frontier changed")
    chart = certificate["regular_chart_2"]
    if chart["recovered_ell3_core_sha256"] != helper.ELL3_CORE_SHA:
        raise RuntimeError("the V107 ell3 core was not recovered")
    if chart["recovered_mu4_core_sha256"] != helper.MU4_CORE_SHA or chart["recovered_mu3_core_sha256"] != helper.MU3_CORE_SHA:
        raise RuntimeError("the V107 mu4 or mu3 core was not recovered")
    if chart["chart_solved"] or chart["chart_excluded"]:
        raise RuntimeError("chart 2 may be neither solved nor excluded")
    if [row["R2_Res_p_against_ell3_mod101"] for row in chart["witnesses"]] != [52, 66, 99, 41]:
        raise RuntimeError("the chart-2 R2 witnesses changed")
    if certificate["untouched_charts"]["Q1_advanced"] or certificate["untouched_charts"]["regular_chart_4_common_zeros_decided"]:
        raise RuntimeError("untouched charts were silently decided")
    for key in ("Q2_solved", "Q2_excluded", "theory_complete"):
        if certificate["terminal_decision"][key]:
            raise RuntimeError("unsupported section or theory promotion")
    return {"identical_original_member_and_rank_torsion_frontier": True,
            "chart2_reduced_to_ell3_mu4_mu3_plus_three_unique_h_conditions": True,
            "v107_ell3_mu4_mu3_cores_recovered": True,
            "three_nonzero_p_resultants_against_ell3": True,
            "no_gate_or_physical_parent_accepted": True}


def content():
    inputs = helper.load_inputs()
    certificate = helper.build_certificate()
    if certificate.get("core_sha256") != canonical_sha(certificate):
        raise RuntimeError("noncanonical F109 helper")
    gates = copy.deepcopy(inputs["v108_route"]["gate_ledger"])
    gates["G8"] = ("OPEN: on regular chart 2, ell_4=0 fixes a unique h and ell_3=0 is required. Then C24 and C23 "
                   "force mu_4=mu_3=0. The remaining R2,C21,C20 conditions at that h have nonzero p-resultants "
                   "against the V107 ell_3 core (R2 witnesses 52,66,99,41 mod101). Chart 2 is confined, not excluded. "
                   "Chart 4, charts 3,1,0, zero-slope, Q1, target37/148 tails and exact rank remain unsolved.")
    return {
        "schema": "susy_v109_q2_chart2_unique_h_route_v1", "version": "V109", "status": STATUS,
        "input_core_hashes": {k: v[1] for k, v in PARENTS.items()},
        "scope": "Separate SUSY/C8 branch. Canonical V21 physical evidence, frozen historical files and all open gates are preserved. Correctness is not inferred from canonical hashes or self-consistent snapshots.",
        "parent_obligation": helper.PARENT_OBLIGATION,
        "q2_chart2_unique_h": certificate,
        "cross_sector_scope_checks": crosscheck(inputs, certificate),
        "terminal_decision": copy.deepcopy(certificate["terminal_decision"]),
        "gate_ledger": gates,
        "next_required_action": {
            "id": NEXT_ID,
            "primary": "Open regular charts 1,0 by the same unique-h method, or compute a fixed-degree resultant chain for the four chart-4 projection polynomials, or advance Q1. A further t-resultant may confine or exclude a chart only with universal degrees; an X=1 emptiness inference is not a generic certificate. No isolated modular no-point search or equation count certifies emptiness.",
            "parallel": "The full physics obligation remains unchanged: construct actual globally normal-covariant tensors or a lifted diagonal structure, then a same-action QK/F/D vacuum, full Gammahat anomaly/inflow and Higgs-zero matching. Solve the height37/148 global tails with primitivity and complete the soft spectrum, unification and cosmology. A formal tensor line or inverse eta character is not a constructed physical repair.",
        },
        "artifact_hashes": {"generator_sha256": file_sha(Path(__file__)), "test_sha256": file_sha(TEST_PATH),
                            "v109_q2_chart2_unique_h_audit.py": file_sha(ROOT/"v109_q2_chart2_unique_h_audit.py"),
                            "test_v109_q2_chart2_unique_h_audit.py": file_sha(ROOT/"test_v109_q2_chart2_unique_h_audit.py")},
        "primary_sources": copy.deepcopy(certificate["primary_sources"]),
    }


def build_report():
    out = content()
    out["core_sha256"] = canonical_sha(out)
    return out


def validate_report(out):
    if out.get("core_sha256") != canonical_sha(out):
        raise RuntimeError("noncanonical V109 route")
    body = copy.deepcopy(out)
    body.pop("core_sha256")
    if body != content():
        raise RuntimeError("V109 route differs from its fresh derivation")


def render_markdown(out):
    sections = [
        "# SUSY V109: regular chart 2 after unique h",
        "Status: "+out["status"], "Core SHA256: "+out["core_sha256"],
        "All G1-G8 remain OPEN. This checkpoint opens the V105 regular chart with first nonzero ell_2. It does not solve Q2, exclude Q2, construct a physical target, or complete the theory.",
        "## Chart 2 collapses to ell_3=mu_4=mu_3=0 plus three unique-h equations",
        "Regular chart 2 is ell_4=ell_3=0 and ell_2 nonzero. V106 already proved that ell_4=0 fixes a unique h on Q2. On that locus C24=ell_2 mu_4 and, once ell_3=0, C23=ell_2 mu_3. Thus C24=C23=0 iff mu_4=mu_3=0. The remaining conditions are R2=C21=C20=0 at that unique h.",
        "A1 and A0 are independent of h. The three remaining polynomials are therefore explicit combinations of the V107 linear evaluations, with clearing a^4 R2, a^4 C21 and a^5 C20. The V107 ell_3, mu_4 and mu_3 cores are recovered by hash.",
        "## Three nonzero p-resultants against ell_3",
        "The uncleared p-degrees of R2, C21, C20 are 35, 33, 37 and are attained at t=2,3,5,7. Each specialized Sylvester determinant against the ell_3 core is nonzero, and the four t-values are not constant. The R2 witnesses are 52,66,99,41. Chart 2 therefore lies in the common zeros of P_ell3, P_mu4, P_mu3 and three further nonzero (t,p) conditions. That locus is not proved empty. Charts 3,1,0, chart 4, zero-slope and Q1 are untouched.",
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
    print(json.dumps({"version": "V109", "core_sha256": out["core_sha256"], "closed_gates": [], "next": NEXT_ID}, indent=2))


if __name__ == "__main__":
    main()
