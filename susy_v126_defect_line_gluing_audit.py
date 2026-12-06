"""Test transverse-Higgs localization and lift-independent effective boundary lines."""

from __future__ import annotations

import argparse
from fractions import Fraction
import json
from pathlib import Path

import susy_v115_b0_defect_inflow_audit as old_defect
import susy_v116_stratum_pushforward_and_vortex_audit as vortex
import susy_v125_bulk_phase_and_wall_descent_audit as previous
import v126_combined_spin_periods as periods
import v126_defect_transgression as differential
import v126_higgs_defect_eta as defect
import v126_sign_line_gluing as gluing


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V126_DEFECT_LINE_GLUING_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
PARENT_CORE = "986d5f9096bcafd8c4368c606217ec97871e7450b6f579bb2cf38b73737bacc0"
common, require = previous.common, previous.require


def load_parents():
    v125 = common.load_bound(previous.OUT_JSON, PARENT_CORE)
    for name, expected in v125["artifact_hashes"].items():
        require(common.file_sha(ROOT / name) == expected, "a pinned V125 source changed: " + name)
    require(previous.OUT_MD.read_text(encoding="utf-8") == previous.render_markdown(v125),
            "the V125 report differs from its certificate")
    _, v122, v123, v124 = previous.load_parents()
    require(v124["core_sha256"] == v125["parent_core_sha256"], "unexpected V124 ancestor")
    v115 = common.load_bound(old_defect.OUT_JSON, vortex.PARENT_CORE)
    return v115, v122, v123, v124, v125


def build_report():
    v115, v122, v123, v124, v125 = load_parents()
    localized = defect.build_higgs_defect_eta(v125, v122)
    connected = differential.build_defect_transgression(v122, v125, localized)
    lines = gluing.build_sign_line_gluing(v124, v125)
    comparison = localized["comparison_sign"]
    sheet_pair = Fraction(comparison["two_vortex_test"]["both_sheets_eta_relative_mod_one"])
    loops = lines["RP3_times_T2_clutching_test"]["four_sectors"]
    joined = {}
    for name, row in loops.items():
        d = comparison["sector_coefficients"][name]["z11_activation"]
        # On this mapping torus a degree-two transverse section on T² also
        # has two identical RP³ sheets with the specified normal spin lift.
        relative_eta = Fraction(row["ordinary_inverse_ratio_eta_mod_one"]) - d*sheet_pair
        require(relative_eta % 1 == 0 and row["combined_boundary_loop_holonomy"] == 1,
                "The Higgs defect fails to trivialize the comparison on the mapping torus")
        joined[name] = str(relative_eta % 1)
    report = {
        "version": "V126", "schema": "susy_v126_defect_line_gluing_v1", "parent_core_sha256": PARENT_CORE,
        "bound_ancestor_cores": {v["version"]: v["core_sha256"] for v in (v115, v122, v123, v124, v125)},
        "Higgs_defect_fermion_phase": localized,
        "H267_connected_defect_transgression": connected,
        "normalized_boundary_line_gluing": lines,
        "ordinary_inverse_minus_defect_mapping_torus_exponents": joined,
        "normalized_combined_defect_rule": (
            "Replace the transgressed cup in the comparison theory by the inverse of the "
            "Dai-Freed theory of Lambda-1 on the induced Higgs divisor, with multiplicity "
            "d=alpha xor tau. Their closed actions agree by spin Thom pushforward. The "
            "surface determinant parity of the flat virtual difference is zero by its "
            "two-dimensional index. On lambda=0 the divisor theory has the tautological "
            "unit. A transverse boundary section extends over any comparison bordism "
            "after relative perturbation, and its zero set glues on product collars. "
            "The degree-four relative bordism calculation and the even-line gluing law "
            "therefore give the same normalized comparison trivialization for this "
            "defect realization, allowing zeros along the bordism. The V121 finite "
            "wall sector is evaluated on effective parity with its original weights."
        ),
        "existing_mass_symbol_test": differential.check_existing_mass_symbol(v115, localized),
        "dynamical_surface_pair_test": differential.free_surface_test(),
        "combined_tangent_normal_spin_periods": periods.build_combined_spin_periods(v123, v124),
        "terminal_decision": {
            "full_projected_H267_phase_expressed_on_transverse_Higgs_defect_with_transgression": True,
            "effective_comparison_line_glues_over_five_bordisms_of_closed_four_walls": True,
            "existing_weak_doublet_symbol_alone_supplies_the_extra_sign": False,
            "same_action_regulator_or_arbitrary_stabilizer_gluing_established": False,
            "closed_gates": [],
        },
        "gate_ledger": v125["gate_ledger"],
    }
    modules = (defect, gluing, periods)
    files = [Path(module.__file__) for module in (*modules, differential)]
    files.extend(ROOT / ("test_"+Path(module.__file__).name) for module in modules)
    files.extend((Path(__file__), ROOT / "test_susy_v126_defect_line_gluing_audit.py"))
    report["artifact_hashes"] = {path.name: common.file_sha(path) for path in files}
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    return "\n\n".join([
        "# V126 A Higgs-defect response for the marked wall",
        "The V125 boundary mismatch admits an effective repair on marked spin backgrounds. "
        "It preserves the original finite wall weights. On the same RP³ × S¹ wall, both "
        "spin-lift descriptions now give the root sum **2**. The correction can be placed "
        "on the zeros of the existing Higgs field B₀. Producing it from the original "
        "microscopic couplings is a separate condition.",
        "## Where the sign comes from",
        "Let Y be a closed spin five-manifold, L the physical determinant line and Z the "
        "transverse zero set of B₀ in L². The square root L of its normal plane induces "
        "a spin structure on Z. Write Λ for the flat line of the comparison sign λ and "
        "H for c₁(L) mod two. The reduced eta of the virtual coefficient Λ−1 on Z "
        "satisfies ξ_Z(Λ−1) = ½∫_Y H λ³ modulo one. Spin pushforward multiplies the "
        "coefficient by L−L⁻¹. Charge conjugation and the spin-five finite character "
        "then give the identity. For unit determinant flux on S² in RP³ × S², two "
        "simple Higgs zeros give two RP³ sheets. Each contributes i in the chosen "
        "orientation, giving the required −1. The ordinary mod-two class of the whole "
        "divisor vanishes. [Flat index pairing](https://arxiv.org/abs/0907.3508)",
        "Use the inverse defect phase once when the order-four point z11 has odd spatial "
        "parity. The V124 ordinary inverse has exactly the opposite required variation. "
        "In four dimensions the zeros form a surface, where the virtual response is "
        "that of oppositely chiral complex fermions with respective coefficients Λ and 1.",
        "## Why it works on a wall with boundary transport",
        "The ratio of the corrected determinant lines has zero local curvature, even "
        "grading, and unit phase on every closed five-dimensional test in this category. "
        "The relative spin bordism group in degree four for (BU(1) × BC₂, BU(1)) vanishes. "
        "Thus any closed four-wall with its sign admits a comparison bordism to the same "
        "wall at zero sign. Transporting the tautological unit gives a normalized line "
        "identification. Gluing two such comparisons gives the same map because their "
        "closed phase is one. This also works with the transverse Higgs section extended "
        "into the bordism. A unit determinant winding on RP³ × S¹ independently gives "
        "unit corrected holonomy on its mapping torus in all four sectors. "
        "[Dai–Freed gluing](https://arxiv.org/abs/hep-th/9405012) · "
        "[Mixed spin bordism groups](https://arxiv.org/html/2311.18023#S3)",
        "Interior Higgs zeros matter. On RP³ × S¹, a parallel nonzero B₀ supplies a "
        "second sign class b. The numbers ∫b³λ and ∫bλ³ can distinguish either endpoint "
        "from its zero-λ reference if B₀ is required to stay nonzero throughout. At a "
        "three-dimensional corner S¹ × S² the number ∫λH likewise obstructs the same "
        "bordism construction. The result above applies to five-bordisms between closed "
        "four-walls in a fixed marked sector.",
        "## The complete H267 phase through transverse Higgs zeros",
        "The four projected H267 spectra factor at the level of eta phases as (L−L⁻¹)F. "
        "In the sector order (0,0), (0,1), (1,0), (1,1), the pairs of signed rank R "
        "and squared-charge sum S of the divisor packets F are (9,15), (0,0), (0,0), "
        "(−1,−1). The certificate gives every determinant and finite charge. These "
        "are virtual index representatives. Their local degrees of freedom have yet "
        "to be derived from a mass operator.",
        "For a spin filling W of Y extending L, extend the Higgs section transversely "
        "and write D for its four-dimensional divisor with boundary Z. Let h be the "
        "normalized determinant curvature, and set P₄ = (S/2 + R/6)h² − R p₁(TW)/24. "
        "The exponent in turns is",
        "`ξ_Z(F) + ∫_W 2h P₄ − ∫_D (S h²/2 − R p₁(TD)/24)   mod 1.`",
        "Only the ordinary line must extend over W. The finite charges already enter "
        "ξ_Z(F). The difference of integrals corrects for the actual connections and "
        "metrics. It is independent modulo one of the choices in the filling. Equivalently "
        "on the complement use b = B₀/|B₀| and Γ = −b⁻¹∇b/(2πi), with distributional "
        "derivative 2h−δ_Z. The correction is ∫_Y Γ P₄ − (R/24)∫_Z CS_p₁, comparing "
        "the ambient connection with the tangent-plus-normal connection along Z. "
        "On S¹ × CP¹ × CP¹ a smooth bidegree-(2,2) zero curve and a 1/32-turn change "
        "of holonomy give correction exponents 1/2, 0, 0 and 7/8. Dropping the "
        "connection correction changes the answer.",
        "**Convention correction to V125.** With h = i∇²/(2π) and positive complex "
        "divisor orientation, the literal Hopf connection d + πiθ on round S⁵ gives "
        "exponents 3/4, 0, 0, 1/6. The V125 values 1/4, 0, 0, 5/6 apply to d − πiθ. "
        "The parallel-Higgs result and the order-two phases agree in both conventions. "
        "[Freed–Lott, equation (2–4)](https://arxiv.org/pdf/0907.3508#page=8)",
        "## Limits on a microscopic completion",
        "The written doublet mass B₀ H_uB H_dΣ has a rank-two weak defect bundle. With "
        "the original gauge bundle fixed, any sign commuting with the full weak U(2) "
        "acts on both components together. Across two simple zeros its phase is +1 "
        "for either scalar sign. The needed phase is −1. This excludes the written "
        "mass symbol alone as the source of the repair.",
        "Adding a free pair of opposite-chirality surface fermions also needs a test of its "
        "amplitude. On T² × S² choose determinant degree two on the sphere and effective "
        "parity zero. The original finite wall sum is 2. With four torus sheets, choose "
        "an antiperiodic spinor along the first circle and a periodic one along the second. "
        "Changing the comparison sign along the first circle produces four charged zero "
        "modes. The free determinant vanishes for one description and is nonzero for the "
        "other. The pair reproduces the anomaly but its dynamical partition fails the "
        "lift-independence test.",
        "A second test allows a general spin structure on the sum of the tangent and "
        "normal bundles, with an unrestricted normal connection and an independent gauge "
        "line. On this larger smooth test class the smallest integral multiples of the "
        "V124 curvature inverse are 1, 4, 4, 2 in sector order. Explicit spin-c choices "
        "on CP² × S² detect the fractional periods. These probe extensions beyond the "
        "flat marked square. A regulator derived from the original tensor or additional "
        "defect couplings, and gluing through changes of stabilizer, remain open. "
        "G1–G8 remain open.",
        f"Certificate SHA-256 core `{report['core_sha256']}`.",
    ]) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="save the V126 report and certificate")
    args = parser.parse_args()
    report = build_report()
    if args.write:
        OUT_JSON.write_text(json.dumps(report, sort_keys=True, indent=2)+"\n", encoding="utf-8", newline="\n")
        OUT_MD.write_text(render_markdown(report), encoding="utf-8", newline="\n")
    print(json.dumps({"version": report["version"], "core_sha256": report["core_sha256"],
                      "closed_gates": report["terminal_decision"]["closed_gates"]}))


if __name__ == "__main__":
    main()
