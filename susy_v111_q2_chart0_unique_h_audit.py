"""F111 route audit: bind regular chart 0 unique-h confinement to the V110 frontier."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

import susy_v91_multipath_g1_frontier_master_audit as common
import v111_q2_chart0_unique_h_audit as helper

ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V111_Q2_CHART0_UNIQUE_H_AUDIT"
OUT_JSON, OUT_MD = (ROOT/(STEM+extension) for extension in (".json", ".md"))
TEST_PATH = ROOT/"test_susy_v111_q2_chart0_unique_h_audit.py"
PARENTS = copy.deepcopy(helper.PARENTS)
NEXT_ID = "F112_CHART4_COMMON_ZEROS_Q1_AND_COVARIANT_ACTION_REPAIR"
STATUS = "V111_CHART0_UNIQUE_H_CONFINED_NOT_EXCLUDED__ALL_GATES_OPEN"
canonical_sha, file_sha = common.canonical_sha, common.file_sha


def crosscheck(inputs, certificate):
    parent = inputs["v110_route"]["q2_chart1_unique_h"]
    if certificate["bound_v110_helper_core"] != helper.PARENT_HELPER_CORE:
        raise RuntimeError("F111 helper does not bind the V110 certificate")
    if certificate["preserved_frontier"] != parent["preserved_frontier"]:
        raise RuntimeError("the original rank/torsion frontier changed")
    chart = certificate["regular_chart_0"]
    if chart["recovered_ell3_core_sha256"] != helper.ELL3_CORE_SHA or chart["recovered_ell1_core_sha256"] != helper.ELL1_CORE_SHA:
        raise RuntimeError("the V107 ell3 or ell1 core was not recovered")
    if chart["chart_solved"] or chart["chart_excluded"]:
        raise RuntimeError("chart 0 may be neither solved nor excluded")
    if [row["R0_Res_p_against_ell3_mod101"] for row in chart["witnesses"]] != [42, 23, 1, 85]:
        raise RuntimeError("the chart-0 R0 witnesses changed")
    if certificate["untouched_charts"]["Q1_advanced"] or certificate["untouched_charts"]["regular_chart_4_common_zeros_decided"]:
        raise RuntimeError("untouched charts were silently decided")
    for key in ("Q2_solved", "Q2_excluded", "theory_complete"):
        if certificate["terminal_decision"][key]:
            raise RuntimeError("unsupported section or theory promotion")
    return {"identical_original_member_and_rank_torsion_frontier": True,
            "chart0_reduced_to_seven_parent_cores_plus_R0": True,
            "v107_ell3_ell2_ell1_mu4_mu3_mu2_mu1_cores_recovered": True,
            "one_nonzero_p_resultant_against_ell3": True,
            "no_gate_or_physical_parent_accepted": True}


def content():
    inputs = helper.load_inputs()
    certificate = helper.build_certificate()
    if certificate.get("core_sha256") != canonical_sha(certificate):
        raise RuntimeError("noncanonical F111 helper")
    gates = copy.deepcopy(inputs["v110_route"]["gate_ledger"])
    gates["G8"] = ("OPEN: on regular chart 0, ell_4=0 fixes a unique h and ell_3=ell_2=ell_1=0 are required. Then "
                   "C04,C03,C02,C01 force mu_4=mu_3=mu_2=mu_1=0. The remaining R0 condition at that h has a nonzero "
                   "p-resultant against the V107 ell_3 core (R0 witnesses 42,23,1,85 mod101). Chart 0 is confined, "
                   "not excluded. Chart 4, charts 3,2,1, zero-slope, Q1, target37/148 tails and exact rank remain unsolved.")
    return {
        "schema": "susy_v111_q2_chart0_unique_h_route_v1", "version": "V111", "status": STATUS,
        "input_core_hashes": {k: v[1] for k, v in PARENTS.items()},
        "scope": "Separate SUSY/C8 branch. Canonical V21 physical evidence, frozen historical files and all open gates are preserved. Correctness is not inferred from canonical hashes or self-consistent snapshots.",
        "parent_obligation": helper.PARENT_OBLIGATION,
        "q2_chart0_unique_h": certificate,
        "cross_sector_scope_checks": crosscheck(inputs, certificate),
        "terminal_decision": copy.deepcopy(certificate["terminal_decision"]),
        "gate_ledger": gates,
        "next_required_action": {
            "id": NEXT_ID,
            "primary": "Compute a fixed-degree resultant chain for the four chart-4 projection polynomials, or advance Q1, or impose the remaining zero-slope tails on their confined (t,p) locus. A further t-resultant may confine or exclude a chart only with universal degrees; an X=1 emptiness inference is not a generic certificate. No isolated modular no-point search or equation count certifies emptiness.",
            "parallel": "The full physics obligation remains unchanged: construct actual globally normal-covariant tensors or a lifted diagonal structure, then a same-action QK/F/D vacuum, full Gammahat anomaly/inflow and Higgs-zero matching. Solve the height37/148 global tails with primitivity and complete the soft spectrum, unification and cosmology. A formal tensor line or inverse eta character is not a constructed physical repair.",
        },
        "artifact_hashes": {"generator_sha256": file_sha(Path(__file__)), "test_sha256": file_sha(TEST_PATH),
                            "v111_q2_chart0_unique_h_audit.py": file_sha(ROOT/"v111_q2_chart0_unique_h_audit.py"),
                            "test_v111_q2_chart0_unique_h_audit.py": file_sha(ROOT/"test_v111_q2_chart0_unique_h_audit.py")},
        "primary_sources": copy.deepcopy(certificate["primary_sources"]),
    }


def build_report():
    out = content()
    out["core_sha256"] = canonical_sha(out)
    return out


def validate_report(out):
    if out.get("core_sha256") != canonical_sha(out):
        raise RuntimeError("noncanonical V111 route")
    body = copy.deepcopy(out)
    body.pop("core_sha256")
    if body != content():
        raise RuntimeError("V111 route differs from its fresh derivation")


def render_markdown(out):
    sections = [
        "# SUSY V111: regular chart 0 after unique h",
        "Status: "+out["status"], "Core SHA256: "+out["core_sha256"],
        "All G1-G8 remain OPEN. This checkpoint opens the V105 regular chart with first nonzero ell_0. It does not solve Q2, exclude Q2, construct a physical target, or complete the theory.",
        "## Chart 0 collapses to seven parent cores plus R0",
        "Regular chart 0 is ell_4=ell_3=ell_2=ell_1=0 and ell_0 nonzero. V106 already proved that ell_4=0 fixes a unique h on Q2. On that locus C04=ell_0 mu_4, and once ell_3=ell_2=ell_1=0 one has C03=ell_0 mu_3, C02=ell_0 mu_2 and C01=ell_0 mu_1. Thus those vanishings force mu_4=mu_3=mu_2=mu_1=0. The remaining condition is R0=0 at that unique h.",
        "A1 and A0 are independent of h. R0 is therefore the explicit combination A2 ev(mu_0)^2 - A1 a ev(ell_0) ev(mu_0) + A0 a^2 ev(ell_0)^2, which is a^6 R0. Seven V107 cores are recovered by hash.",
        "## One nonzero p-resultant against ell_3",
        "The uncleared p-degree of R0 is 45 and is attained at t=2,3,5,7. The specialized Sylvester determinants against the ell_3 core are 42,23,1,85, hence nonzero and nonconstant in t. Chart 0 therefore lies in the common zeros of seven parent cores and one further nonzero (t,p) condition. That locus is not proved empty. Charts 3,2,1, chart 4, zero-slope and Q1 are untouched.",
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
    print(json.dumps({"version": "V111", "core_sha256": out["core_sha256"], "closed_gates": [], "next": NEXT_ID}, indent=2))


if __name__ == "__main__":
    main()
