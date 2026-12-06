"""Construct a seven-dimensional stratum response and test the rigid vortex sector."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import sympy as sp

import susy_v115_b0_defect_inflow_audit as previous
import v116_rigid_vortex as rigid_vortex
import v116_smooth_dr_lens as smooth_lens


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V116_STRATUM_PUSHFORWARD_AND_VORTEX_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
TEST_PATH = ROOT / "test_susy_v116_stratum_pushforward_and_vortex_audit.py"
PARENT_CORE = "1a8854e3216455b3b2e399abe4bfe2305a508ad5b638c45631950fd2540f37e1"
common, require = previous.common, previous.require


def load_inputs():
    parent = common.load_bound(previous.OUT_JSON, PARENT_CORE)
    for path, key in ((Path(previous.__file__), "generator_sha256"), (previous.TEST_PATH, "test_sha256")):
        require(common.file_sha(path) == parent["artifact_hashes"][key],
                "the pinned V115 method changed: " + path.name)
    v114, finite, inputs, group = previous.load_inputs()
    require(previous.stratum_response() == parent["stratum_sensitive_split_response"]
            and previous.exact_witnesses(v114) == parent["exact_witnesses"]
            and previous.defect_symbol(inputs) == parent["defect_symbol_and_relative_response"],
            "fresh stratum or defect data disagree with V115")
    return parent, finite, inputs, group


def stratum_descent(inputs):
    saved = inputs["v101_route"]["frozen_space_group_cover_obstruction"]["bound_actual_frozen_data"]
    strata = saved["saved_fixed_strata"][:2]
    require([row["word"] for row in strata] == ["A", "U*A"]
            and [row["original_order"] for row in strata] == [4, 4]
            and [row["C_exponent_mod8"] for row in strata] == [0, 2],
            "the two order-four stabilizers have changed")
    spin = inputs["v70"]["genuine_spin_lift"]["spinor_weight_formula"]
    require(spin["qhat_on_Eab"] == "zeta^(5-2(a+b))" and spin["what_on_Eab"] == "-i (-1)^b",
            "the actual Fock characters changed")
    susy = inputs["v70"]["lorentz_SU2R_and_N1_superfield_lift"]
    require(susy["SU2R_twist"]["preserved_supercharge_product_exponents_mod8"] == [0, 0],
            "the frozen R compensation changed")
    results = {}
    for name, row, occupied_color, translation, r_power in (
        ("z00", strata[0], 3, 0, 3), ("z11", strata[1], 0, 1, 1)
    ):
        external = row["C_exponent_mod8"]
        q_vacuum = 5 - 2*(2 + occupied_color)
        w_vacuum = 6 + 4*occupied_color
        k_phase = (q_vacuum + translation*w_vacuum + external) % 8
        corrected = (k_phase - r_power) % 8
        cover_signs = (0, 0, 1, r_power, 0, 0, 1)
        parities = {key: sum(a*b for a, b in zip(cover_signs, signs, strict=True)) % 2
                    for key, signs in saved["old_kernel_generators"].items()}
        require(corrected == 0 and not any(parities.values()), "the corrected line fails to descend")
        results[name] = {"bare_vacuum_exponent_mod8": k_phase, "R_line_power": r_power,
                         "corrected_isotropy_exponent_mod8": corrected,
                         "quotient_kernel_parities": parities,
                         "L2_isotropy_exponent_mod8": 2*external % 8}
    require([r["L2_isotropy_exponent_mod8"] for r in results.values()] == [0, 4],
            "the external line no longer distinguishes the order-four strata")
    return {
        "strata": results,
        "nonexchange_proof": "The frozen external charge-two line has characters +1 and -1 at z00 and z11. Generator inversion and line conjugation preserve these signs, so a lift preserving this data fixes both strata.",
        "scope": "Locally frozen oriented square-orbifold families with the selected R-line reduction and an independent flat C4_D_R class on the base.",
        "coarse_lines": "r^3 K_+ at z00, r K_- at z11, and physical external charge-two line L2' at z00 descend to ordinary wall lines.",
        "split_comparison": "D_R has trivial R component. On the split family L2'=L2 tensor rho and the corrected relative vacuum line is det(E_c) tensor rho.",
    }


def stratum_pushforward():
    # On split backgrounds h'=h+beta and the relative vacuum line has class c+beta.
    h, b, c, a = sp.symbols("h beta c a")
    descended = sp.expand(2*a*((h+b)-b)*(c+b))
    require(descended == sp.expand(2*a*h*(c+b)), "the descended class differs from V115")
    normal_degree = 4
    return {
        "coarse_class_mod4": "i11_!(2*a*r4(h'-beta)*r4(k11)) - i00_!(2*a*r4(h'-beta)*r4(k00))",
        "definitions": "a is the independent order-four base class, beta its integral Bockstein, h'=c1(L2'|z00), and k_j is c1 of the corresponding corrected wall line. Pull all base data back to each stratum.",
        "coarse_evaluation": "Use the unit oriented Thom classes of the ordinary coarse normal disks. The degree-seven cup class evaluates on the coarse fundamental cycle, with each wall term evaluated once.",
        "coarse_pointwise_normal_map": "w=z^4",
        "normal_degree_of_coarse_pullback": normal_degree,
        "coarse_thom_pullback_coefficient_mod4": normal_degree % 4,
        "Borel_family_unit_thom": "For a globally marked smooth torus cover with fiberwise C4, form the torus bundle over Y x BC4. Its fixed sections have unit equivariant Thom classes and projection p_! i_! is the identity. This recovers the same wall evaluation with the ordinary surface-bundle Gysin normalization.",
        "Borel_class_from_coarse_pullback": False,
        "universal_fourth_root_bordism_character": False,
        "orbifold_weighted_WCS_evaluation_identified": False,
        "split_phase_numerator": str(descended),
        "same_response_off_split": "The response is defined with the stated wall data. The fermion phase off the split family has not been evaluated in this construction.",
    }


def vortex_constraints(inputs):
    action = inputs["v90"]["charged_neutral_and_compensator_repair"]
    fields = ("Phi_+", "Phi_-", "B0", "X", "Xbar")
    charges = sp.Matrix([[action["operator_charge_registry"][name][q] for q in ("U1_8", "U1_X")]
                         for name in fields])
    n, m = sp.symbols("n m", integer=True)
    winding = sp.Matrix([2*n, -2*n, n, m, -m])
    flux = sp.Matrix([n/4, (m-sp.Rational(3, 2)*n)/10])
    require(charges*flux == winding and charges.tolist() == [[8, 0], [-8, 0], [4, 0], [6, 10], [-6, -10]]
            and "Phi- B0^2/M*=vB^2" in action["vacuum"]["F_flat_relations"],
            "the finite-energy winding constraints changed")
    return {
        "winding_field_order": list(fields),
        "windings": [str(x) for x in winding],
        "U1_8_and_X_flux_in_charge_coordinates": [str(x) for x in flux],
        "unit_B0_joint_winding": [2, -2, 1, 0, 0],
        "trial_core": "Use angular gauge profiles that are O(r^2) at the origin and constant beyond a compact radius, and scalar profiles of order r^|winding| at the origin. Glue smoothly to the rigid vacuum outside that radius. This gives finite canonical rigid energy.",
        "BPS_obstruction": "For a classical straight static string preserving a usual rigid N=1 magnetic string projector, the chiral variation requires F_i=0. At B0=0 the SB equation instead gives F_SB proportional to -vB^2 even with finite Phi-. Therefore every such smooth B0 core breaks this supersymmetry.",
        "required_Phi_zeros": "Every disk spanning a loop in the finite-energy vacuum with n nonzero has nonzero Phi+ and Phi- boundary winding, forcing zeros of both fields somewhere inside. They can separate from the B0 zero outside the radial ansatz.",
    }


def build_report():
    _, finite, inputs, _ = load_inputs()
    constraints = vortex_constraints(inputs)
    vortex = rigid_vortex.build_rigid_vortex()
    require(vortex["winding_vector"] == constraints["unit_B0_joint_winding"]
            and vortex["charge_matrix"] == [[4, 0], [-4, 0], [2, 0], [3, 1], [-3, -1]],
            "the numerical solver uses a different winding sector")
    report = {
        "version": "V116",
        "schema": "susy_v116_stratum_pushforward_and_vortex_v1",
        "parent_core_sha256": PARENT_CORE,
        "stratum_line_descent": stratum_descent(inputs),
        "seven_dimensional_response": stratum_pushforward(),
        "smooth_finite_holonomy_test": smooth_lens.build_smooth_lens(inputs, finite["compact_classical_wall_lift"]),
        "rigid_vortex_constraints": constraints,
        "rigid_vortex_numerical_witness": vortex,
        "terminal_decision": {
            "closed_family_seven_dimensional_stratum_response_constructed": True,
            "matched_inherited_fermion_phase_off_split": False,
            "frozen_ordinary_WCS_fails_smooth_restriction": True,
            "ordinary_smooth_restriction_realized_as_frozen_compact_family": False,
            "normalized_rigid_finite_interval_vortex_witness": True,
            "microscopic_same_action_inflow_or_vortex_constructed": False,
            "closed_gates": [],
        },
        "gate_ledger": {f"G{i}": "OPEN" for i in range(1, 9)},
        "artifact_hashes": {
            "generator_sha256": common.file_sha(Path(__file__)),
            "test_sha256": common.file_sha(TEST_PATH),
            "smooth_lens_sha256": common.file_sha(Path(smooth_lens.__file__)),
            "rigid_vortex_sha256": common.file_sha(Path(rigid_vortex.__file__)),
        },
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    tension = report["rigid_vortex_numerical_witness"]["runs"][-1]["dimensionless_tension"]
    paragraphs = [
        "# V116 Stratum inflow and the B0 vortex",
        "A seven-dimensional wall-supported response is available on locally frozen compensated orbifold families. Its integral normalization recovers the V115 inverse on split tests. The smooth lens probe leaves a phase beyond the frozen ordinary tensor response. The rigid vortex equations give numerical stationary profiles for one normalized choice of couplings.",
        "## Descent of the two wall lines",
        "Use oriented local square-orbifold charts with the frozen lifts and the selected R-line reduction, over a closed spin five-manifold Y with an independent flat order-four D_R class a. The charge-two external line has stabilizer phase +1 at z00 and −1 at z11. Inversion of the stabilizer generator preserves these signs, so monodromy preserving the frozen line fixes both strata.",
        "On the cover the charge-one spinor vacuum lines K_+, K_- of V115 have phases ζ³ and ζ on A and U*A, where ζ=exp(iπ/4). These use weights with (a_weak,b_color)=(2,3),(2,0) and the external translation phase at z11. The selected R factor r has phase ζ⁻¹ at both. Therefore κ00=r³ K_+ and κ11=r K_- have trivial local isotropy. The Spin(11) sign cancels the external sign in KS, and the odd R powers compensate it in KT and KN. Both lines descend to the ordinary strata. The physical external line L₂′ descends at z00.",
        "On the split background D_R has trivial R component. The physical external line is L₂′=L₂⊗ρ, and the corrected relative line κ11 κ00⁻¹ is det(E_c)⊗ρ. The factor ρ comes from twisting three color planes by ρ⁻¹. These are identities of lines, including on torsion backgrounds.",
        "## Unit Thom response in seven dimensions",
        "Let X be the closed orbifold family, h′=c₁(L₂′|z00), β=β₄(a) and k_j=c₁(κ_j). Identify the two ordinary strata with Y. The response on the coarse seven-dimensional space is the exponential of 2πi/4 times the evaluation of",
        "```text\ni11_!(2 a r₄(h′−β) r₄(k11)) − i00_!(2 a r₄(h′−β) r₄(k00)).\n```",
        "Here r₄ is reduction modulo four and i_j! uses the unit oriented Thom class of the ordinary coarse normal disk. In locally unitary charts its coordinate is w=z⁴. Thom projection evaluates each wall term once. The split substitutions h′=h+β and k11−k00=c₁(E_c)+β recover the V115 inverse. The response is defined on the stated families with descended lines. Matching the off-split fermion phase is open. [Hopkins–Singer, oriented Thom pushforward](https://arxiv.org/abs/math/0211216)",
        "Pulling back the coarse Thom class along z→z⁴ multiplies it by four, so its equivariant mod-four pullback is zero. A globally marked torus cover with a fiberwise C4 action instead has unit equivariant Thom classes on the two fixed sections of the Borel torus bundle over Y×BC4. Projection after either section Gysin map is the identity, recovering the same phase by ordinary surface-family integration. The normalization of the weighted orbifold WCS action still needs a derivation. [Atiyah–Bott, equivariant pushforward](https://www.math.stonybrook.edu/~mmovshev/MAT570Spring2008/BOOKS/atiyahbott_moment.pdf)",
        "The flux witness S¹×S²×S² with bounding spin on the circle also rules out a universal fourth-root bordism character of the split inverse. Four copies bound the product of the two spheres with a four-holed sphere. The gauge data come from the two spheres, and primitive C4 holonomy on all four oriented boundaries extends because their sum is zero modulo four. The fourth power of any bordism character on this witness is one, while the required phase is −1.",
        "## Smooth lens restriction",
        "On L⁷(4;1,1,1,1) realize the deck action as left multiplication by i on the unit sphere in the quaternions squared. Right multiplication by i and j gives invariant orthonormal tangent fields. They frame the normal plane and induce a spin structure on its complement for either total spin lift. This gives a smooth normal-split test of the inherited internal D_R action.",
        "The frozen matrices give hyper multiplicities (254,6,26,14) and vector multiplicities (26,5,20,5), counted in complex halves of the quaternionic representations. The V92 chirality convention gives relative fermion exponents 1/16 and 9/16, also recovered by direct fixed-point arithmetic. The canonical Spin^c half class is 2u² when the determinant class is u, computed on the free cocharacter before restriction. The V91 flat gauge source (−4,4)u² vanishes modulo four. Ordinary integral degree-four refinements of the standard even U action give only quarter-integral exponents and cannot match either lens phase.",
        "For D_R² on RP⁷ the odd hyper-minus-vector multiplicity 10 gives exponents 5/8 and 3/8, outside the even U values 0 and 1/2. A microscopic parent admitting these smooth backgrounds needs an additional response on them. The orbifold wall terms have empty support there. The smooth lens probes have no established realization as frozen compact torus-orbifold families. [Monnier–Moore, finite lens phases and WCS](https://arxiv.org/abs/1808.01334)",
        "## Rigid vortex witness",
        "Finite energy around a vacuum annulus forces the driver products to have zero winding. For B0 winding n and X winding m, the windings of (Phi_+,Phi_−,B0,X,Xbar) are (2n,−2n,n,m,−m). The angular holonomies divided by 2π are n/4 and (m−3n/2)/10 in the original charges. Every disk spanning such a loop with n nonzero contains zeros of both Phi fields. At a smooth B0 zero the SB auxiliary term is nonzero because v_B² is nonzero. The usual rigid N=1 magnetic string projector requires F_i=0, so this core breaks that supersymmetry. [Dvali–Kallosh–Van Proeyen, F-term strings](https://arxiv.org/abs/hep-th/0312005)",
        f"For a numerical sample choose n=1, m=0, canonical scalar kinetics, a unit Abelian kinetic matrix in the charge-two external and determinant X coordinates, and unit driver couplings and vacuum products. The five scalar and two angular gauge profiles solve the radial Euler–Lagrange equations at three pairs of inner and outer cutoffs (0.0001,8), (0.0001,12), (0.00001,16). Use leading regular-core powers and exact outer vacuum data. Each run gives dimensionless tension {tension:.5f} to five decimals, relative collocation RMS at most 10⁻⁷, and integrated magnetic–potential scale balance error below 10⁻⁴. Stability, the exact infinite-domain limit and the microscopic six-dimensional couplings remain open.",
        "G1–G8 remain open. The wall response recovers the split anomaly inverse. Matching the off-split fermion phase, supplying the smooth inverse in a microscopic parent, and solving the six-dimensional core still require separate constructions.",
        f"Certificate SHA-256 core `{report['core_sha256']}`.",
    ]
    return "\n\n".join(paragraphs) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write the JSON certificate and Markdown report")
    args = parser.parse_args()
    report = build_report()
    if args.write:
        OUT_JSON.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8", newline="\n")
        OUT_MD.write_text(render_markdown(report), encoding="utf-8", newline="\n")
    print(json.dumps({"version": report["version"], "core_sha256": report["core_sha256"],
                      "closed_gates": report["terminal_decision"]["closed_gates"]}, indent=2))


if __name__ == "__main__":
    main()
