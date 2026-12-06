"""Localize the V114 relative phase and test the inherited inflow data."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import sympy as sp

import susy_v113_compact_wall_monodromy_audit as compact
import susy_v114_compensated_kk_anomaly_audit as previous
from susy_v70_spin11_localized_parent_spin_flavor_completion_audit import VECTOR_SECTORS


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V115_B0_DEFECT_INFLOW_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
TEST_PATH = ROOT / "test_susy_v115_b0_defect_inflow_audit.py"
PARENT_CORE = "7d0d02963c11e0d4d30849df657388c418884b2e4034450576fec3dae4c0432d"
common, require = previous.common, previous.require


def load_inputs():
    parent = common.load_bound(previous.OUT_JSON, PARENT_CORE)
    for path, key in ((Path(previous.__file__), "generator_sha256"), (previous.TEST_PATH, "test_sha256")):
        require(common.file_sha(path) == parent["artifact_hashes"][key],
                "the pinned V114 method changed: " + path.name)
    finite, inputs, group = previous.load_inputs()
    kernel = previous.smooth_kernel(finite, inputs, group)
    require(previous.quotient_anomaly(kernel) == parent["relative_split_fermion_anomaly"]
            and previous.wall_mass_cancellation(inputs, group, kernel) == parent["existing_wall_mass_cancellation"],
            "the inherited anomaly or mass pairing differs from fresh arithmetic")
    return parent, finite, inputs, group


def defect_symbol(inputs):
    v90 = inputs["v90"]["charged_neutral_and_compensator_repair"]
    charges = v90["operator_charge_registry"]
    # Convert external charges to powers of L2. Charge-conjugate H_dSigma.
    left = charges["H_uB"]["U1_8"] // 2
    right = -charges["H_dSigma"]["U1_8"] // 2
    normal = charges["B0"]["U1_8"] // 2
    require((left, right, normal) == (-2, 0, 2) and left + normal == right,
            "the inherited B0 mass map has changed")
    root = normal // 2
    require(left + root == right - root == -1, "the normal spinors fail to give one defect bundle")
    drivers = v90["vacuum"]["F_flat_relations"]
    require("Phi- B0^2/M*=vB^2" in drivers, "the nonzero B0 vacuum constraint changed")
    return {
        "mass_map": "B0 maps E_w L2^-2 rho^-1 to E_w rho^-1 after conjugating H_dSigma.",
        "section": "B0 is a section of M=L2^2. Its oriented transverse zero locus j:Z->Y has normal line M|Z.",
        "spin_structure": "The given root L2|Z lifts the normal SO(2) bundle to Spin(2) and induces a spin structure on Z from spin Y.",
        "rank_two_bundle": "F=E_w tensor L2^-1 on Z. The complex chiral symbol has twist F tensor rho^-1.",
        "normal_weights": {"left_before_normal_spin": left, "right_before_normal_spin": right,
                           "normal_line": normal, "left_after_normal_spin": left + root,
                           "right_after_normal_spin": right - root},
        "koszul_identity": "j_!^spin(F)=[E_w](1-[L2]^-2).",
        "existing_relative_eta": "-xi_Z((rho^-1-1)F) mod 1",
        "inverse_defect_eta": "+xi_Z((rho^-1-1)F) mod 1",
        "inverse_mod4_density": "a_D cup r4(beta - e + 2h) on Z",
        "full_divisor_inverse_mod4_density": "-a_D cup r4(c + beta) on Z",
        "relative_cohomology": "Cup the mod-four Thom class of B0 in H^2(Y,Y minus Z;Z/4) with either displayed degree-three ambient class to get a supported degree-five response. Their absolute integrals agree on closed split spin backgrounds.",
        "same_action_vortex_solution_constructed": False,
        "vacuum_constraint": "The driver Phi- B0^2/M*=vB^2 with vB nonzero cannot hold at a smooth B0 zero with finite Phi-.",
    }


def exponent(a, h, c, beta):
    """V114 exponent on the chosen product tests, paired with a times u*v."""
    u, v = sp.symbols("u v")
    poly = sp.Poly(sp.expand(2*h*(c + beta)), u, v)
    return (a * int(poly.coeff_monomial(u*v))) % 4


def phase(n):
    return ("1", "i", "-1", "-i")[n % 4]


def exact_witnesses(parent):
    u, v = sp.symbols("u v")
    examples = parent["relative_split_fermion_anomaly"]["examples"]
    backgrounds = (
        ("nonliftable_mapping_torus", u, v, u-v, 0),
        ("torsion_background", u, v, u-v, u),
        ("Bockstein_only_background", v, v, 0, u),
    )
    rows = {}
    for name, h, e, c, beta in backgrounds:
        ambient = exponent(1, h, c, beta)
        inverse_thom = exponent(-1, h, c, beta)
        inverse_eta = exponent(1, h, 2*h-e, beta)
        require(ambient == inverse_eta == inverse_thom == 2 and examples[name]["phase_after_P_A"] == -1,
                "the defect pushforward differs from a V114 witness")
        rows[name] = {"bare_phase": phase(ambient), "inverse_phase": phase(inverse_eta), "product_phase": "1"}
    # Two transverse degree-one sheets from B0 on the first sphere.
    eta_on_sheet = -1 % 4
    thom_on_sheet = 1 % 4
    require((2*eta_on_sheet) % 4 == (2*thom_on_sheet) % 4 == 2,
            "the split sheets do not multiply to the total inverse")
    return {
        "inherited_witnesses": rows,
        "two_sheet_flux_example": {"eta_inverse_phase_each": phase(eta_on_sheet),
                                   "alternative_inverse_phase_each": phase(thom_on_sheet),
                                   "total_phase": phase(2*eta_on_sheet)},
        "mod_two_divisor_pushforward": 0,
    }


def inflow_obstructions(finite, inputs, group):
    spin = inputs["v70"]["genuine_spin_lift"]["exact_relations"]
    sectors = {row["name"]: row for row in VECTOR_SECTORS}
    hol = [sectors[name] for name in ("weak_hol", "color_hol")]
    require(spin["qhat_fourth"] == "-1" and [row["q_exp_mod4"] for row in hol] == [1, 1]
            and [row["w"] for row in hol] == [1, -1], "the two frozen gauge splittings changed")
    require("b=r=u=exp(i*alpha/2)" in group["circle_path"]
            and finite["compact_classical_wall_lift"]["R_compensated_variant"]["B_R_theta"] == "1"
            and compact.scalar_power(compact.ZETA, 4) == -1,
            "the compact central gauge component changed")
    u, v = sp.symbols("u v")
    # Hold E=E_w+E_c, L2, connections, a_D, spin and normal data fixed.
    forgetful_exponents = [exponent(1, u, c, 0) for c in (u-v, u)]
    require(forgetful_exponents == [2, 0], "the ordinary gauge forgetting witness collapsed")
    # A central g twist sends h to h+beta and c to c-3 beta.
    first = exponent(1, v, 0, u)
    second = exponent(1, v+u, -3*u, u)
    doubled = exponent(2, v, 0, 2*u)
    require((first, second, doubled) == (2, 0, 0)
            and doubled != (first + second) % 4, "the induced-gauge ratio witness collapsed")
    return {
        "forgetting_weak_color": {
            "common_bundle": "E=L_v + L_(u-v) + 1^3 and L2=det E on S1 x S2 x S2.",
            "splittings": ["E_w=L_v+1, E_c=L_(u-v)+1^2", "E_w=1^2, E_c=L_v+L_(u-v)+1"],
            "required_inverse_phases": [phase(x) for x in forgetful_exponents],
            "scope": "A response using the ordinary base Spin^c(11) bundle, metric and independent a_D alone cannot distinguish these backgrounds. The vertical W equivariance distinguishes the subbundles.",
        },
        "induced_gauge_ratio": {
            "central_component": "g=[qhat^-1,zeta] with g^4=1 in the gauge quotient.",
            "central_twist": "E_w and E_c tensor rho^-1, L2 tensors rho.",
            "test": "The V114 Bockstein-only background L(4,1) x S2 with primitive a_D.",
            "nu_P_a": phase(first), "nu_twisted_P_a": phase(second), "nu_P_2a": phase(doubled),
            "required_cocycle_identity": "F(P star 2a)/F(P) = [F(P star a)/F(P)] [F((P star a) star a)/F(P star a)].",
            "identity_holds": False,
        },
        "saved_scope": {
            "V91": "Ordinary cocharacter quantization and a torsion choice on determinant-mu4 G8.",
            "V92": "Four ordinary seven-dimensional lens tests with WCS on G8.",
            "V93": "Formal curvature-polynomial descent at the orbifold strata.",
            "equivariant_torsion_or_defect_matching_certified": False,
        },
    }


def stratum_response():
    """Use ordinary characters of the two local Spin^c reductions."""
    weak, color, external = sp.symbols("weak color external")
    z00 = external - (weak + color) / 2
    z11 = external - (weak - color) / 2
    ratio = sp.expand(z11 - z00)
    require(ratio == color, "the relative vacuum line has the wrong color determinant")
    # The central gauge component twists every holomorphic color line by rho^-1.
    central_exponent = -3 % 4
    require(central_exponent == 1, "the twisted relative line has the wrong D_R character")
    return {
        "local_rank_five_vectors": {"z00": "E_w+E_c", "z11": "E_w+E_c^dual"},
        "honest_local_lines": "K_+ and K_- are external charge one times the spinor vacuum line for the respective complex polarization. Both central signs are -1.",
        "exact_relative_line": "K_- tensor K_+^-1 = det E_c on the connected common centralizer.",
        "central_twisted_relative_line_extra_charge_mod4": central_exponent,
        "quantized_split_response": "exp(2 pi i integral_Y 2 rho_hat cup L2_hat cup (K_-_hat - K_+_hat + rho_hat)).",
        "scope": "A differential-character response using the two pullback wall bundles and an independent flat order-four rho. Identification with a microscopic six-dimensional tensor term is open.",
    }


def build_report():
    parent, finite, inputs, group = load_inputs()
    report = {
        "version": "V115",
        "schema": "susy_v115_b0_defect_inflow_v1",
        "parent_core_sha256": PARENT_CORE,
        "source_cores": {key: inputs[key]["core_sha256"] for key in ("v70", "v90", "v91", "v92_route", "v93_route")},
        "defect_symbol_and_relative_response": defect_symbol(inputs),
        "exact_witnesses": exact_witnesses(parent),
        "inflow_obstructions": inflow_obstructions(finite, inputs, group),
        "stratum_sensitive_split_response": stratum_response(),
        "terminal_decision": {
            "quantized_inverse_on_closed_split_backgrounds": True,
            "ordinary_base_trace_response_excluded": True,
            "equivariant_microscopic_response_constructed": False,
            "same_action_microscopic_parent_accepted": False,
            "closed_gates": [],
        },
        "gate_ledger": {f"G{i}": "OPEN" for i in range(1, 9)},
        "artifact_hashes": {"generator_sha256": common.file_sha(Path(__file__)),
                            "test_sha256": common.file_sha(TEST_PATH)},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    paragraphs = [
        "# V115 The B0 defect response and the limits of ordinary inflow",
        "On the closed split backgrounds of V114, the zeros of B0 support a quantized inverse of the residual order-two fermion phase. The existing doublet mass determines a rank-two defect index bundle and fixes the inverse eta phase on each oriented sheet. Two tests exclude responses built solely from the ordinary gauge data described below.",
        "## The defect index fixed by the existing mass",
        "Let Y be a closed spin five-manifold in the split product family. Use L=L₂ for the honest charge-two line, h=c₁(L), e=c₁(E_w), c=c₁(E_c), a=a_D and β=β₄(a). The charge-one flat line is ρ. Charge conjugation of H_dSigma gives the right Weyl bundle E_wρ⁻¹, while H_uB is a left Weyl in E_wL⁻²ρ⁻¹. The existing B0 vertex maps the left bundle to the right by multiplication by a section of M=L².",
        "For a transverse section, write j:Z³→Y for its oriented zero locus with normal line M|Z. Its integral dual is 2h, including torsion. The specified root L|Z supplies the spin structure of the normal plane and hence induces a spin structure on Z. The two normal spinor weights compensate the left and right line powers by L and L⁻¹ respectively. Both restrict to the same rank-two defect bundle F=E_wL⁻¹, with finite charge −1 in the chiral index.",
        "The Koszul complex M⁻¹→1 is exact away from Z. The complex normal Thom class is the spin Thom class tensored with L⁻¹, as its two normal spinor lines differ by M. Thus j_!^spin(F)=[E_w](1−[M]⁻¹). Put u=ρ⁻¹−1 in flat K theory. The V114 relative class is −j_!^spin(j*u F). Spin K-theory pushforward and the eta pairing then give the original relative phase exp(−2πi ξ_Z(j*u F)). The desired inverse has +ξ_Z. This identifies the normal mass symbol and its anomaly. Counting the same doublet defect modes again would count the parent anomaly twice. [Atiyah–Bott–Shapiro, §12](https://ncatlab.org/nlab/files/Bott-KTheory.pdf) · [Freed–Lott, eq. (2–33)](https://arxiv.org/pdf/0907.3508)",
        "## Integral response on the zero set",
        "There is a closed formula for the inverse eta phase. In dimension three the odd Clifford volume element is real, and charge conjugation makes ξ(ρ⁻¹−1) and ξ(ρ−1) equal. Their sum in the pairing is ξ((ρ⁻¹−1)(1−ρ)). Thus the ξ pairing with the rank-two F reduces to the flat u paired with the rank-zero class [F]−2−([ρ]−1). Its first Chern class is e−2h−β. On a three-complex the first Chern class determines the rank-zero class. The integral dual can be represented by embedded circles with normal Bott class, along which u pairs by the inverse holonomy of ρ. With the V114 orientation convention the inverse on each sheet is",
        "```text\nexp(2πi ⟨ j*a ∪ r₄(j*(β − e + 2h)), [Z]₄ ⟩ / 4).\n```",
        "Here r₄ reduces integral cohomology modulo four. Cupping the degree-three class with the section Thom class in H²(Y,Y minus Z;Z/4) gives a supported degree-five representative. This has a well-defined mod-four evaluation and extends across homotopies of transverse zero loci. On the full divisor the projection formula multiplies the integrand by 2h. It gives the same inverse as the simpler defect integrand −a r₄(c+β). Indeed h=e+c mod two from the quotient, so the difference of absolute exponents reduces to 2⟨āh̄²,[Y]₂⟩ mod four. It vanishes by the spin Wu formula since Sq²(āh̄)=āh̄², using the mod-four and integral lifts. A mod-two Thom class alone pushes forward to zero and loses the sign.",
        "For S¹×S²×S² with h the first sphere generator, a degree-two B0 section can have two simple zeros on that sphere. The eta inverse is −i on each of the resulting sheets and their product is −1. The simpler representative gives +i on each sheet and the same full product. On L(4,1)×S² with L the primitive lens line, the zero link for M represents twice the integral torsion generator. Its product with S² gives the inverse −1 even though the charge-eight Phi lines are topologically trivial. The second V114 lens witness with trivial color bundle gives −1 from the Bockstein term alone.",
        "## What the saved inflow would have to distinguish",
        "V91 supplies an ordinary cocharacter test and a torsion choice on determinant-μ4 G8. V92 tests that choice on four ordinary seven-dimensional lens backgrounds. V93 supplies formal local polynomial descent. These results leave the equivariant restriction to the compensated compact family undetermined. Local curvature descent alone has no test of the flat finite torsion component. [V91](SUSY_V91_SPINC_QUANTIZATION_TENSOR_CONE_FINITE_TORSION_AUDIT.md) · [V92](SUSY_V92_PROJECTORS_LENS_WCS_COMPACT_DECK_ROOT_AUDIT.md) · [Monnier–Moore, Appendix B](https://arxiv.org/pdf/1808.01334)",
        "On Y=S¹×S²×S² fix L₂=L_u, primitive a on S¹ and the same underlying complex vector E=L_v⊕L_(u−v)⊕1³ with canonical Spin^c lift and product connections. Take E_w=L_v⊕1 in the first reduction and E_w=1² in the second, with E_c the complement. Their required inverse phases are −1 and +1 respectively. The ordinary base Spin^c(11) bundle and its connection, a and tangent data coincide. Any response on those inputs must give the same answer. The frozen vertical W action distinguishes the reductions, so equivariant inflow can retain the missing input.",
        "A second test addresses a phase that sees the reduced gauge bundle only through its twist by the central gauge component of D_R. That component is g=[qhat⁻¹,ζ] with g⁴=1 modulo the inherited central sign. It twists both E_w and E_c by ρ⁻¹ and L₂ by ρ. Any fixed response F evaluated on that bundle alone must give the ratio F(P star a)/F(P), whose two successive a ratios multiply to the 2a ratio. On the V114 Bockstein-only witness the three required ratios for (P,a), (P star a,a) and (P,2a) are −1,+1,+1. The first twist changes c to c−3β, so c+β becomes even in this example. The two factors multiply to −1, which disproves the required ratio identity. A response with independent finite, flavor or equivariant defect data lies outside this test.",
        "## A response that retains the two order-four strata",
        "The frozen Q at z00 selects the positive complex five-plane E_w⊕E_c. WQ at z11 selects E_w⊕E_c* since W changes the color sign. For each polarization, the spinor vacuum line has weight minus one half the sum of its five complex weights. Its Spin(11) central sign is −1. Tensoring with external charge one supplies the second −1 and descends to honest gauge lines K_+ and K_- at the respective strata. Switching the three color weights reverses their contribution. Thus K_- K_+⁻¹=det(E_c) as characters on the connected common centralizer. Equality of characters gives equality of the associated lines even on torsion backgrounds. [Frozen twists and strata](SUSY_V71_SPIN11_NORMAL_BUNDLE_EQUIVARIANT_GS_AUDIT.md)",
        "With hats denoting degree-two differential characters of the lines, a quantized response on the split family is exp(2πi ∫_Y 2 ρ̂ L̂₂(K̂_- − K̂_+ + ρ̂)). The flat factor ρ̂ reduces the differential product to the cup pairing with its holonomy and the integral classes of the other factors. The factor of two gives exactly the V114 sign, which is its own inverse. The K̂_± terms therefore use distinguishable wall data with integer coefficients. If the central gauge twist is included in the wall connections, the relative vacuum line gains ρ⁻³=ρ, and the determinant line gains ρ as well. Equivalently one can use the twisted relative vacuum line directly and replace the twisted external line by its difference with ρ̂. [Hopkins–Singer, differential products](https://arxiv.org/abs/math/0211216)",
        "## Status",
        "The inverse cancels the relative fermion phase when supplied as a response on the closed split test backgrounds. The existing mass gives an index on a prescribed zero locus. A physical vortex core and a microscopic equivariant inflow or additional inverse defect sector still need a construction. At a smooth B0 zero the driver Phi_minus B0²/M*=v_B² with v_B nonzero leaves the fixed F-flat vacuum branch. G1–G8 remain open.",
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
