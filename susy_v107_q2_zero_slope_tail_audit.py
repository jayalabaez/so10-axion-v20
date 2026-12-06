"""F107 route audit: bind the remaining zero-slope tails to the V106 frontier."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

import susy_v91_multipath_g1_frontier_master_audit as common
import v107_q2_zero_slope_tail_audit as helper

ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V107_Q2_ZERO_SLOPE_TAIL_AUDIT"
OUT_JSON, OUT_MD = (ROOT/(STEM+extension) for extension in (".json", ".md"))
TEST_PATH = ROOT/"test_susy_v107_q2_zero_slope_tail_audit.py"
PARENTS = copy.deepcopy(helper.PARENTS)
NEXT_ID = "F108_CHART4_COMMON_ZEROS_REGULAR_CHARTS_Q1_AND_COVARIANT_ACTION_REPAIR"
STATUS = "V107_ZERO_SLOPE_NINE_CORES_AND_EIGHT_P_RESULTANTS__CONFINED_NOT_EXCLUDED__ALL_GATES_OPEN"
canonical_sha, file_sha = common.canonical_sha, common.file_sha


def crosscheck(inputs, certificate):
    parent = inputs["v106_route"]["q2_reconstruction_charts"]
    if certificate["bound_v106_helper_core"] != helper.PARENT_HELPER_CORE:
        raise RuntimeError("F107 helper does not bind the V106 certificate")
    if certificate["preserved_frontier"] != parent["preserved_frontier"]:
        raise RuntimeError("the original rank/torsion frontier changed")
    tails = certificate["zero_slope_tails"]
    if not tails["recovered_v106_ell3_and_mu4_cores"]:
        raise RuntimeError("the V106 zero-slope cores were not recovered")
    if tails["zero_slope_excluded"] or not tails["zero_slope_confined_to_common_zeros_of_nine_polynomials"]:
        raise RuntimeError("zero-slope may be confined, not excluded")
    if len(tails["necessary_h_free_cores"]) != 9 or len(tails["p_resultants_against_ell3"]) != 8:
        raise RuntimeError("the complete nine-core tail atlas is required")
    mu4 = next(r for r in tails["p_resultants_against_ell3"] if r["core"] == "mu4")
    if [v["fixed_Sylvester_determinant_mod101"] for v in mu4["values_mod101"]] != [1, 80, 6, 52]:
        raise RuntimeError("the V106 mu4 p-resultant witnesses were not recovered")
    if certificate["untouched_charts"]["Q1_advanced"] or certificate["untouched_charts"]["regular_chart_4_common_zeros_decided"]:
        raise RuntimeError("untouched charts were silently decided")
    for key in ("Q2_solved", "Q2_excluded", "theory_complete"):
        if certificate["terminal_decision"][key]:
            raise RuntimeError("unsupported section or theory promotion")
    return {"identical_original_member_and_rank_torsion_frontier": True,
            "v106_ell3_mu4_cores_recovered": True,
            "nine_h_free_zero_slope_cores": True,
            "eight_nonzero_p_resultants_against_ell3": True,
            "no_gate_or_physical_parent_accepted": True}


def content():
    inputs = helper.load_inputs()
    certificate = helper.build_certificate()
    if certificate.get("core_sha256") != canonical_sha(certificate):
        raise RuntimeError("noncanonical F107 helper")
    gates = copy.deepcopy(inputs["v106_route"]["gate_ledger"])
    gates["G8"] = ("OPEN: the V106 ell_4 linear identity is retained. The zero-slope chart now has all nine "
                   "h-free Res_h(ell_4, ell_i/mu_j) cores; none is a unit on Q2. Each of the eight new cores has a "
                   "nonzero p-resultant against the ell_3 core, recovering the V106 mu4 witnesses 1,80,6,52. "
                   "Zero-slope is confined to the common zeros of nine polynomials, not excluded. Chart 4, charts 3,2,1,0, "
                   "Q1, target37/148 tails and exact rank remain unsolved.")
    return {
        "schema": "susy_v107_q2_zero_slope_tail_route_v1", "version": "V107", "status": STATUS,
        "input_core_hashes": {k: v[1] for k, v in PARENTS.items()},
        "scope": "Separate SUSY/C8 branch. Canonical V21 physical evidence, frozen historical files and all open gates are preserved. Correctness is not inferred from canonical hashes or self-consistent snapshots.",
        "parent_obligation": helper.PARENT_OBLIGATION,
        "q2_zero_slope_tails": certificate,
        "cross_sector_scope_checks": crosscheck(inputs, certificate),
        "terminal_decision": copy.deepcopy(certificate["terminal_decision"]),
        "gate_ledger": gates,
        "next_required_action": {
            "id": NEXT_ID,
            "primary": "Compute a fixed-degree resultant chain for the common zeros of the four chart-4 projection polynomials, or open regular charts 3,2,1,0 or Q1 by the same method. A further resultant of two already-nonconstant t-resultants may confine or exclude zero-slope only with universal degrees; an X=1 emptiness inference is not a generic certificate. No isolated modular no-point search or equation count certifies emptiness.",
            "parallel": "The full physics obligation remains unchanged: construct actual globally normal-covariant tensors or a lifted diagonal structure, then a same-action QK/F/D vacuum, full Gammahat anomaly/inflow and Higgs-zero matching. Solve the height37/148 global tails with primitivity and complete the soft spectrum, unification and cosmology. A formal tensor line or inverse eta character is not a constructed physical repair.",
        },
        "artifact_hashes": {"generator_sha256": file_sha(Path(__file__)), "test_sha256": file_sha(TEST_PATH),
                            "v107_q2_zero_slope_tail_audit.py": file_sha(ROOT/"v107_q2_zero_slope_tail_audit.py"),
                            "test_v107_q2_zero_slope_tail_audit.py": file_sha(ROOT/"test_v107_q2_zero_slope_tail_audit.py")},
        "primary_sources": copy.deepcopy(certificate["primary_sources"]),
    }


def build_report():
    out = content()
    out["core_sha256"] = canonical_sha(out)
    return out


def validate_report(out):
    if out.get("core_sha256") != canonical_sha(out):
        raise RuntimeError("noncanonical V107 route")
    body = copy.deepcopy(out)
    body.pop("core_sha256")
    if body != content():
        raise RuntimeError("V107 route differs from its fresh derivation")


def render_markdown(out):
    tails = out["q2_zero_slope_tails"]["zero_slope_tails"]
    sections = [
        "# SUSY V107: remaining zero-slope tails",
        "Status: "+out["status"], "Core SHA256: "+out["core_sha256"],
        "All G1-G8 remain OPEN. This checkpoint imposes the remaining V106 zero-slope conditions. It does not solve Q2, exclude Q2, construct a physical target, or complete the theory.",
        "## Unique h, then nine h-free polynomials",
        "V106 proved that ell_4 is genuinely linear on Q2, so the zero-slope chart determines a unique h. Each remaining ell_i or mu_j then vanishes iff Res_h(ell_4, that polynomial) vanishes. The exact identity a^n f(-b/a)=sum c_k a^{n-k}(-b)^k is used for input h-degrees 1, 2 and 3; already-nonzero t and M powers are cleared.",
        "This produces nine h-free cores. The ell_3 and mu_4 cores recover the V106 hashes exactly. None of the nine is a unit times a power of t and M, so no single tail excludes the chart by itself.",
        "## Eight nonzero p-resultants against ell_3",
        "Each of the other eight cores has a fixed p-degree, attained at t=2,3,5,7. The specialized Sylvester determinants against the ell_3 core are all nonzero, and the four values on each row are not constant. In particular the mu_4 row recovers the V106 witnesses 1,80,6,52. Zero-slope therefore lies in the common zeros of nine nonzero polynomials in (t,p).",
        "A nonconstant t-resultant does not exclude its own roots. The common zero of the nine cores is not proved empty. Regular chart 4, charts 3,2,1,0 and Q1 are untouched.",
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
    print(json.dumps({"version": "V107", "core_sha256": out["core_sha256"], "closed_gates": [], "next": NEXT_ID}, indent=2))


if __name__ == "__main__":
    main()
