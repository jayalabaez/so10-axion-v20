"""F106 route audit: bind the Q2 reconstruction-chart confinement to the V105 frontier."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

import susy_v91_multipath_g1_frontier_master_audit as common
import v106_q2_reconstruction_chart_audit as helper

ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V106_Q2_RECONSTRUCTION_CHART_AUDIT"
OUT_JSON, OUT_MD = (ROOT/(STEM+extension) for extension in (".json", ".md"))
TEST_PATH = ROOT/"test_susy_v106_q2_reconstruction_chart_audit.py"
PARENTS = copy.deepcopy(helper.PARENTS)
NEXT_ID = "F107_REMAINING_Q2_CHARTS_ZERO_SLOPE_TAILS_Q1_AND_COVARIANT_ACTION_REPAIR"
STATUS = "V106_Q2_ELL4_LINEAR__ZERO_SLOPE_AND_CHART4_CONFINED_NOT_EXCLUDED__ALL_GATES_OPEN"
canonical_sha, file_sha = common.canonical_sha, common.file_sha


def crosscheck(inputs, certificate):
    parent = inputs["v105_route"]["q2_repair_full_reduction"]
    if certificate["bound_v105_helper_core"] != helper.PARENT_HELPER_CORE:
        raise RuntimeError("F106 helper does not bind the V105 certificate")
    if certificate["bound_reduced_equations_sha256"] != parent["bound_reduced_equations_sha256"]:
        raise RuntimeError("the reconstruction changed the original reduced member")
    if certificate["preserved_frontier"] != parent["preserved_frontier"]:
        raise RuntimeError("the original rank/torsion frontier changed")
    if not certificate["ell4_genuine_linear_on_Q2"]["a4_never_zero_on_Q2"]:
        raise RuntimeError("the ell_4 leading-coefficient unit on Q2 was lost")
    zero = certificate["zero_slope_chart"]
    if zero["zero_slope_excluded"] or not zero["zero_slope_confined_to_proper_subvariety"]:
        raise RuntimeError("zero-slope may be confined, not excluded")
    if zero["witnesses_mod101"] != [1, 80, 6, 52] or zero["fixed_Sylvester_size"] != 19:
        raise RuntimeError("the zero-slope p-resultant certificate changed")
    chart = certificate["regular_chart_4"]
    if [row["C43_Res_h_mod101"] for row in chart["witnesses"]] != [81, 14, 16]:
        raise RuntimeError("the corrected V105 C43 witnesses were not recovered")
    if chart["chart_solved"] or chart["chart_excluded"]:
        raise RuntimeError("chart 4 may be neither solved nor excluded")
    if certificate["untouched_charts"]["regular_charts_3_2_1_0_solved_or_excluded"] or certificate["untouched_charts"]["Q1_advanced"]:
        raise RuntimeError("untouched charts were silently decided")
    for key in ("Q2_solved", "Q2_excluded", "actual_nonzero_original_section_constructed", "theory_complete"):
        if certificate["terminal_decision"][key]:
            raise RuntimeError("unsupported section or theory promotion")
    return {"identical_original_member_and_rank_torsion_frontier": True,
            "ell4_genuine_linear_on_all_of_Q2": True,
            "zero_slope_confined_by_fixed_19x19_p_resultant": True,
            "chart4_confined_by_four_nonzero_h_resultants": True,
            "V105_C43_witnesses_recovered": True,
            "no_gate_or_physical_parent_accepted": True}


def content():
    inputs = helper.load_inputs()
    certificate = helper.build_certificate()
    if certificate.get("core_sha256") != canonical_sha(certificate):
        raise RuntimeError("noncanonical F106 helper")
    gates = copy.deepcopy(inputs["v105_route"]["gate_ledger"])
    gates["G8"] = ("OPEN: on Q2, ell_4 is genuinely linear in h because its leading coefficient is a unit times t^9 M^2. "
                   "The zero-slope chart therefore has a unique h and is confined by a nonzero 19x19 p-resultant "
                   "(witnesses 1,80,6,52 mod101), not excluded. Regular chart 4 is confined to the common zeros of four "
                   "nonzero h-resultants, recovering the V105 values 81,14,16 for C43. Charts 3,2,1,0, Q1, target37/148 "
                   "tails and exact rank remain unsolved.")
    return {
        "schema": "susy_v106_q2_reconstruction_chart_route_v1", "version": "V106", "status": STATUS,
        "input_core_hashes": {k: v[1] for k, v in PARENTS.items()},
        "scope": "Separate SUSY/C8 branch. Canonical V21 physical evidence, frozen historical files and all open gates are preserved. Correctness is not inferred from canonical hashes or self-consistent snapshots.",
        "parent_obligation": helper.PARENT_OBLIGATION,
        "q2_reconstruction_charts": certificate,
        "cross_sector_scope_checks": crosscheck(inputs, certificate),
        "terminal_decision": copy.deepcopy(certificate["terminal_decision"]),
        "gate_ledger": gates,
        "next_required_action": {
            "id": NEXT_ID,
            "primary": "Impose the remaining zero-slope conditions ell_2=ell_1=ell_0=0 and mu_3=...=mu_0=0 on the confined (t,p) locus, or compute a fixed-degree resultant chain for the four chart-4 projection polynomials, or open regular charts 3,2,1,0 or Q1 by the same method. Retain t=0 and M=0 as already-excluded Q2 boundaries; a nonconstant t-resultant does not exclude its own roots. No isolated modular no-point search or equation count certifies emptiness.",
            "parallel": "The full physics obligation remains unchanged: construct actual globally normal-covariant tensors or a lifted diagonal structure, then a same-action QK/F/D vacuum, full Gammahat anomaly/inflow and Higgs-zero matching. Solve the height37/148 global tails with primitivity and complete the soft spectrum, unification and cosmology. A formal tensor line or inverse eta character is not a constructed physical repair.",
        },
        "artifact_hashes": {"generator_sha256": file_sha(Path(__file__)), "test_sha256": file_sha(TEST_PATH),
                            "v106_q2_reconstruction_chart_audit.py": file_sha(ROOT/"v106_q2_reconstruction_chart_audit.py"),
                            "test_v106_q2_reconstruction_chart_audit.py": file_sha(ROOT/"test_v106_q2_reconstruction_chart_audit.py")},
        "primary_sources": copy.deepcopy(certificate["primary_sources"]),
    }


def build_report():
    out = content()
    out["core_sha256"] = canonical_sha(out)
    return out


def validate_report(out):
    if out.get("core_sha256") != canonical_sha(out):
        raise RuntimeError("noncanonical V106 route")
    body = copy.deepcopy(out)
    body.pop("core_sha256")
    if body != content():
        raise RuntimeError("V106 route differs from its fresh derivation")


def render_markdown(out):
    helper_report = out["q2_reconstruction_charts"]
    sections = [
        "# SUSY V106: Q2 reconstruction charts",
        "Status: "+out["status"], "Core SHA256: "+out["core_sha256"],
        "All G1-G8 remain OPEN. This checkpoint uses the corrected V105 ell/mu atlas. It does not solve Q2, exclude Q2, construct a physical target, or complete the theory.",
        "## ell_4 is genuinely linear on all of Q2",
        "Write ell_4 = a4 h + b4. Exact division gives a4 = 4353564672 t^9 M^2. On Q2 both t and M are nonzero, so a4 never vanishes. The locus a4=0 is therefore empty on Q2, and ell_4 is a genuine linear polynomial in h at every Q2 point. This is an identity of sparse polynomials, not a specialization.",
        "## Zero-slope chart: unique h, then a proper (t,p) subvariety",
        "The sixth V105 chart requires all five ell_i and all five mu_i to vanish. Then ell_4=0 determines a unique h=-b4/a4. Vanishing of ell_3 and mu_4 becomes two h-free polynomial conditions, the resultants Res_h(ell_4,ell_3) and Res_h(ell_4,mu_4). After clearing already-nonzero t and M powers they have universal p-degrees 7 and 12. Their explicitly assembled 19-by-19 Sylvester determinants are 1,80,6,52 modulo 101 at t=2,3,5,7 with those degrees attained.",
        "Thus that determinant is a nonzero polynomial in t. Distinct values show it is not a constant. A nonconstant polynomial does not exclude its own roots, so the zero-slope chart is confined to a proper subvariety of the (t,p) plane and is not excluded. The remaining conditions ell_2=ell_1=ell_0=0 and mu_3 through mu_0=0 are not imposed here.",
        "## Regular chart 4: four nonzero projection polynomials",
        "On ell_4 nonzero, q=-mu_4/ell_4 and the five equations R4=C43=C42=C41=C40=0 are necessary and sufficient. The M-cleared cores retain h-degrees 4,3,4,4,4. Each h-resultant with R4 is a nonzero specialized determinant at the V105 witnesses, recovering 81,14,16 for C43 and giving 25,24,3; 56,89,74; 9,49,48 for C42, C41, C40. Chart 4 therefore lies in the common zeros of four nonzero polynomials in (t,p). That common zero is not proved empty. Regular charts 3,2,1,0 and Q1 are untouched.",
        "## Unchanged physics and next obligation",
        "Original rank bounds 0..11, torsion order 1, both height-37/148 target systems, and the normal-covariance/anomaly obstructions retain their previous scope. No original nonzero section, vacuum, inflow or complete microscopic parent is constructed.",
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
    print(json.dumps({"version": "V106", "core_sha256": out["core_sha256"], "closed_gates": [], "next": NEXT_ID}, indent=2))


if __name__ == "__main__":
    main()
