"""Resolve the pure compensated finite anomaly and test two responses."""

from __future__ import annotations

import argparse
import json
from fractions import Fraction
from math import prod
from pathlib import Path

import sympy as sp

import susy_v116_stratum_pushforward_and_vortex_audit as previous
import v117_retuned_holonomy as retuned


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V117_FINITE_BORDISM_AND_HOLONOMY_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
TEST_PATH = ROOT / "test_susy_v117_finite_bordism_and_holonomy_audit.py"
PARENT_CORE = "ccd590e0072b2cd9822306f14803bed6bfd047e4ecabdcab3d458fa0fed05a68"
common, require = previous.common, previous.require


def load_inputs():
    parent = common.load_bound(previous.OUT_JSON, PARENT_CORE)
    pins = (
        (Path(previous.__file__), "generator_sha256"), (previous.TEST_PATH, "test_sha256"),
        (Path(previous.smooth_lens.__file__), "smooth_lens_sha256"),
    )
    for path, key in pins:
        require(common.file_sha(path) == parent["artifact_hashes"][key],
                "the pinned V116 method changed: " + path.name)
    _, finite, inputs, group = previous.load_inputs()
    compact = finite["compact_classical_wall_lift"]
    lens = previous.smooth_lens.build_smooth_lens(inputs, compact)
    require(lens == parent["smooth_finite_holonomy_test"], "the V116 smooth lens calculation changed")
    return inputs, group, compact, lens


def exact_bordism(lens):
    """Use the AHSS bound and the two eta coordinates as an injectivity certificate."""
    # Total degree 7 on the E2 page: (7,0), (6,1), (5,2), (3,4).
    filtration_orders = [4, 2, 2, 4]
    bound = prod(filtration_orders)
    lenses = []
    fermion = []
    for row in lens["eta_tests"]:
        weights = [Fraction(value) for value in row["direct_MM_F1_reduced_weights"]]
        require(weights[1] == weights[3] and all((32*w).denominator == 1 for w in weights),
                "the flat eta coordinates changed")
        lenses.append(tuple(int(32*weights[i]) for i in (1, 2)))
        fermion.append(Fraction(row["MM_bare_fermion_phase_exponent_mod1"]))
    A, B = lenses
    require((A, B) == ((-5, -8), (3, 8)), "the ordered lens basis changed")
    multiple = B[0] * pow(A[0], -1, 32) % 32
    delta = tuple((b - multiple*a) % 32 for a, b in zip(A, B, strict=True))
    image = {tuple((k*a + ell*d) % 32 for a, d in zip(A, delta, strict=True))
             for k in range(32) for ell in range(2)}
    require(delta == (0, 16) and len(image) == bound == 64, "eta fails to detect the AHSS bound")
    O, E = lens["complex_half_census"]["hyper_minus_vector"][1:3]
    O += lens["complex_half_census"]["hyper_minus_vector"][3]
    require((O, E) == (10, 6), "the frozen odd and even finite moments changed")
    # v-8u detects delta alone. The even coefficient of v kills that character.
    coefficient = (-O - 8*E) % 32
    require(coefficient == 6 and E % 2 == 0
            and fermion == [Fraction(coefficient * row[0], 32) % 1 for row in lenses],
            "the smooth character differs from six units of complex eta")
    refinements = {Fraction(value) for value in lens["ordinary_wcs"]["all_possible_exponents_mod1"]}
    require(refinements == {Fraction(k, 4) for k in range(4)}
            and lens["ordinary_wcs"]["tangent_lambda_mod4_both_spin_lifts"] == [2, 2],
            "the standard WCS refinement range changed")
    quotient_order = min(k for k in range(1, 17) if (k*fermion[0]) % 1 in refinements)
    require(fermion[0].denominator == 16 and quotient_order == 4
            and all((8*value).denominator == 2 for value in fermion), "the relative obstruction order changed")
    return {
        "AHSS_E2_total_degree_seven_orders": filtration_orders,
        "upper_bound": bound,
        "eta_image_size": len(image),
        "group_invariant_factors": [2, 32],
        "coordinate_labels": ["xi(rho-1)", "xi(rho^2-1)"],
        "lens_numerators_over_32": [list(row) for row in lenses],
        "order_two_generator": f"B-{multiple}A",
        "order_two_generator_numerators_over_32": list(delta),
        "frozen_fermion_coordinates_on_A_and_delta": [str(fermion[0]), str((fermion[1] - multiple*fermion[0]) % 1)],
        "frozen_character_as_multiple_of_xi_rho": coefficient,
        "character_order": 16,
        "frozen_WCS_trivial_on_pure_finite_slice": True,
        "standard_even_U_character_values_on_both_lenses": [str(value) for value in sorted(refinements)],
        "order_modulo_even_U_WCS": quotient_order,
        "ordinary_exponent_four_linking_quadratic_form_can_match": False,
    }


def inverse_response(inputs, lens):
    c, lam = sp.symbols("c lambda")
    index8 = c**4/24 - lam*c**2/24
    level = sp.expand(-6*index8)
    require(level == (lam*c**2-c**4).expand()/4, "the spin Chern–Simons level changed")
    saved = inputs["v101_route"]["frozen_space_group_cover_obstruction"]["bound_actual_frozen_data"]
    signs = [1, 1, 0, 1, 0, 0, 0]
    parities = {name: sum(k*s for k, s in zip(kernel, signs, strict=True)) % 2
                for name, kernel in saved["old_kernel_generators"].items()}
    require(not any(parities.values()), "the auxiliary spinor is not a quotient representation")
    rotation = sp.Matrix([[0, -1], [1, 0]])
    row = sp.Matrix([[1, 1]])
    require(all(int(value) % 2 == 0 for value in row*rotation-row),
            "the antiperiodic translation character fails the square relations")
    W = [-16, 5, 6, 5]
    for test in lens["eta_tests"]:
        weights = map(Fraction, test["direct_MM_F1_reduced_weights"])
        value = sum((n*weight for n, weight in zip(W, weights, strict=True)), Fraction(0))
        require((value+Fraction(test["MM_bare_fermion_phase_exponent_mod1"])) % 1 == 0,
                "the real virtual probe fails the smooth inverse")
    return {
        "ordinary_quantized_spin_CS": "(lambda*c^2-c^4)/4 on a spin eight-manifold extending the line, lambda=p1/2",
        "spin_BU1_bordism_degree_seven": 0,
        "spin_BU1_d2_test": "Sq^2(c^3) = c^4 mod 2 kills the only total-degree-seven entry (6,1).",
        "closed_eight_manifold_ambiguity": "Minus six times the integer twisted spin Dirac index relative to the trivial line.",
        "virtual_real_probe_complex_weights": W,
        "quaternionic_probe": "Sp(1)_R doublet tensor real W tensor epsilon. Its symplectic Majorana half gives xi(W) when R and epsilon are trivial.",
        "kernel_sign_parities": parities,
        "epsilon_space_group_character": {"U": -1, "V": -1, "A": 1, "B_R": 1},
        "split_equivariant_inverse_phase": 1,
        "split_proof": "Antiperiodic translations remove both flat vertical kernels. The split product spectral pairing survives the invariant projection and the SMW half. The relative eta is zero before and after twisting by a.",
        "same_action_microscopic_implementation": False,
    }


def cyclic_extension():
    """Test cyclic extensions in the pure ordinary Spin category."""
    # With m even, the pulled-back inverse has integer CS coefficients.
    lens_values = {str(4*m): str(Fraction(m*(2-m*m), 16) % 1) for m in (2, 4, 8)}
    require(lens_values == {"8": "3/4", "16": "1/2", "32": "0"}, "cyclic covering exponents changed")
    m, n = 8, 32
    coefficients = [m*m//4, -(m**4)//4]
    require((2*coefficients[0]) % n == coefficients[1] % n == 0,
            "the C32 integer levels do not vanish on spin seven-manifolds")
    return {
        "minimal_cyclic_extension_order": n,
        "lens_inverse_exponents_up_to_linking_orientation": lens_values,
        "C32_coefficients_lambda_c2_and_c4": coefficients,
        "full_sufficiency": "On any closed spin seven-manifold w4=v4=0 by the Wu relation, so lambda is divisible by two. Flat multiplication then makes both terms vanish at level 32.",
        "necessity": "The C4, C8 and C16 lens tests exclude smaller two-primary quotients. Restriction to the two-primary subgroup preserves the obstruction when there is an odd factor.",
        "split_wall_flux_sign_after_extension": "-1",
    }


def build_report():
    inputs, group, compact, lens = load_inputs()
    modified = retuned.build_retuned_lift(inputs, group, compact)
    report = {
        "version": "V117",
        "schema": "susy_v117_finite_bordism_and_holonomy_v1",
        "parent_core_sha256": PARENT_CORE,
        "ordinary_spin_C4_bordism": exact_bordism(lens),
        "frozen_branch_inverse_response": inverse_response(inputs, lens),
        "cyclic_extension_test": cyclic_extension(),
        "retuned_same_spectrum_branch": modified,
        "retuned_wall_response": {
            "split_inverse": "(-1)^<a_bar h_bar c1(E_c)_bar,[Y]>",
            "stratum_numerator_mod4": "2 a r4(h'-beta) r4(k11-k00-beta)",
            "original_flux_witness": "-1",
            "old_Bockstein_only_witness": "1",
            "Phi_defect_index_identity": "For a transverse Phi_- zero with normal line L2^-4, use its root L2^-2 for spin. The new pair contributes minus the relative eta of rho^-1 tensor L2 on the zero set, by Koszul and the spin Thom class.",
        },
        "terminal_decision": {
            "ordinary_pure_finite_bordism_character_determined": True,
            "quantized_smooth_inverse_with_split_equivariant_probe": True,
            "retuned_smooth_pure_finite_anomaly_trivial": True,
            "full_mixed_background_anomaly_matched": False,
            "same_action_microscopic_parent_accepted": False,
            "closed_gates": [],
        },
        "gate_ledger": {f"G{i}": "OPEN" for i in range(1, 9)},
        "artifact_hashes": {
            "generator_sha256": common.file_sha(Path(__file__)),
            "test_sha256": common.file_sha(TEST_PATH),
            "retuned_lift_sha256": common.file_sha(Path(retuned.__file__)),
        },
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    paragraphs = [
        "# V117 Finite spin bordism and retuned holonomy",
        "The frozen compensated holonomy has an order-sixteen anomaly on ordinary smooth spin backgrounds carrying the independent C4 field. There is a quantized inverse for that fixed lift. A separate lift using the same fields instead cancels the pure smooth character directly. It preserves the written mass block and changes the split wall term.",
        "## Full ordinary finite bordism calculation",
        "Use a primitive C4 flat line ρ, and let u=ξ(ρ−1) and v=ξ(ρ²−1) be the reduced relative complex eta characters. The rank-zero flat difference has zero index curvature and defines a bordism character by APS. Let A and B be the two spin lifts of L⁷(4;1,1,1,1) in the V116 convention. The ordered pairs (u,v) are (−5,−8)/32 and (3,8)/32, from the direct lens formula. Thus A detects order 32 in u, and Δ=B−25A gives (0,1/2). Together they give 64 different pairs. [Monnier–Moore, Appendix F](https://arxiv.org/abs/1808.01334)",
        "The ordinary spin AHSS in total degree seven has four possible contributions. The entries (7,0),(6,1),(5,2),(3,4) have orders 4,2,2,4 from the integral and mod-two homology of BC4. These give an upper bound 64. The eta image attains it, so the eta coordinates are injective, A and Δ generate, and the group is C32⊕C2. In particular v−8u has order two. In dimension seven charge conjugation identifies the Dirac spectra for ρ and ρ⁻¹. The frozen physical half-census therefore gives −10u−6v=6u. It has order sixteen and vanishes on Δ. [Braeger et al., Theorem 13.40](https://arxiv.org/abs/2505.15885)",
        "On ordinary pure D_R backgrounds the frozen gauge characteristic on BC4 is (−4,4)β²=0, where β=c₁(ρ). The flat differential lift vanishes universally since H³(BC4;R)=0, so its pullback is zero even when the individual manifold has real degree-three cohomology. All standard even U degree-four source refinements have the same quarter-integral exponent on the two lenses, using their common λ=2β² and the same linking orientation. Generation thus identifies the full image of these refinements, and the frozen obstruction has order four modulo that image. Even an ordinary linking quadratic refinement on an exponent-four lattice torsion group cannot give the required odd sixteenths. With q(0)=0 and polar form b of denominator four, 0=q(4x)=4q(x)+6b(x,x) implies 8q(x)=0 modulo one. A relative shift adds a quarter-integral linking term. [Monnier–Moore, Wu Chern–Simons normalization](https://arxiv.org/abs/1808.01334)",
        "## Quantized inverse for the frozen lift",
        "To evaluate −6u, forget the flat structure to an ordinary U(1) line and extend the spin manifold and line over W⁸, with the connection prescribed on its boundary. The only total-degree-seven AHSS entry for BU(1) is (6,1). The incoming d₂ kills it because the dual operation is Sq²(c³)=c⁴ modulo two. The response is exp(2πi times the filling integral of (λc²−c⁴)/4), with λ=p₁/2 and c the normalized curvature of the extended line. The integrand is −6 times the degree-eight spin Dirac index density relative to the trivial line. Thus changing the filling shifts the exponent by an integer and APS gives the desired flat character. [Davighi–Lohitsiri, §8](https://arxiv.org/abs/2011.10102)",
        "One auxiliary continuation to the split compact family uses the real virtual representation W with complexification 5(ρ+ρ⁻¹−2)+6(ρ²−1). Its smooth relative eta equals −6u on A and B. Couple it to a quaternionic Sp(1)_R doublet and a real line ε with frozen translation characters −1,−1 and rotation characters +1 at A and B_R. The parity m+n of a lattice translation is invariant under quarter-turns. The two spin centers and the R center act with the signs that kill the inherited kernel, and SMW halving with trivial R and ε gives ξ(W) on the smooth test. In the split compact family the antiperiodic translations erase the vertical kernel and the nonzero Dirac levels pair after projection. Hence the auxiliary response is one there and the V115 wall inverse can be retained. This is an explicit choice of an invertible response on the stated backgrounds. Its microscopic origin remains open.",
        "For cyclic extensions C_(4m)→C4, the pure smooth character pulls back to zero first at m=8. For even m the filling density has integral levels m²/4 and −m⁴/4. At m=8 both differential products vanish on every closed spin seven-manifold since λ reduces to w₄=v₄=0 and the lifted flat line has order 32. On the scalar lens of order 4m the integral-level exponent is ±m(2−m²)/16, using λ=2 times the square of its degree-two generator. Thus m=2 and 4 fail. Restricting any extension with smaller two-primary part to that subgroup preserves the obstruction. The split wall flux example still has sign −1 because its primitive circle holonomy lifts to every cyclic extension.",
        "## A retuned lift using the existing fields",
        "Keep A,U,V, all continuous charges, VEVs, and the R-compensating action on the supercharge. Multiply the compensated lift by +i and −i on one matched S2/S6 pair of positive line halves and by +i on the positive half of one neutral four-orbit spectator. Use the conjugate phases on the negative halves. The shifted matrices commute with the frozen generators and preserve the quaternionic form, translation relations and the quotient fourth power. The spectator has no constant kernel. The written identity S2–S6 tensor pairs the two opposite phases and keeps rank nine with Phi_minus nonzero. Other S6 copies give the same charge-six independence probe against the four-orbits. The selected VEVs are neutral. This branch changes the finite holonomy and retains the continuous gauge–gravity polynomial and (H,V,T)=(300,56,1).",
        "The new hyper weights are (248,11,26,15). The vector weights stay (26,5,20,5), giving odd and charge-two differences (16,6). Both generating lens phases are one, proving the pure ordinary Spin×C4 anomaly vanishes for the retuned lift. The frozen even U gauge source stays fixed. The shifted matrices commute with the locked P265 parity, leaving its separate V103 anomaly test unchanged.",
        "The additional split flat K class from the retuned pair is (ρ⁻¹−1)(L₂³−L₂⁻¹). With x=[L₂]−1 and y=[ρ⁻¹]−1, the order-four geometric sum reduces its relative pairing to (ρ⁻¹−1)(2x²−6xy). The rank-zero factor has integral −c₂=2h²+6hβ. Pairing by inverse holonomy and using the spin Wu relation for āh̄² gives exactly the sign (−1)^⟨āh̄β̄,[Y]⟩. It cancels the Bockstein part of V114 while leaving the color part. At a transverse Phi_minus zero the Koszul class 1−L₂⁴ gives the same new eta term on the defect with coefficient line L₂ and normal root L₂⁻².",
        "The corrected split inverse is (−1)^⟨āh̄c₁(E_c)̄,[Y]⟩. It retains the V116 descended lines and unit Thom normalization, replacing the relative stratum class k11−k00 by k11−k00−β. The flux witness remains −1 and the Bockstein-only witness becomes +1. The retuned lift still needs mixed finite and continuous gauge anomaly tests, the full off-split fermion calculation and a compatible microscopic action. G1–G8 remain open.",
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
