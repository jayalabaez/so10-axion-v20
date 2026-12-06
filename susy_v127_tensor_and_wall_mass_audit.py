"""Test microscopic candidates for the marked wall sign found in V126."""

import argparse
import json
from pathlib import Path

import susy_v116_stratum_pushforward_and_vortex_audit as vortex
import susy_v119_retune_and_response_compatibility_audit as tensor
import susy_v126_defect_line_gluing_audit as previous
import v127_wall_sources as candidates


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V127_TENSOR_AND_WALL_MASS_AUDIT"
OUT_JSON, OUT_MD = (ROOT / (STEM + suffix) for suffix in (".json", ".md"))
PARENT_CORE = "3eafcdf40bfdb7de8674663bb012c2587c1e5c285cba3a76d5f07cbbdd164386"
common, require = previous.common, previous.require


def build_report():
    v126 = common.load_bound(previous.OUT_JSON, PARENT_CORE)
    for name, expected in v126["artifact_hashes"].items():
        require(common.file_sha(ROOT / name) == expected, "a pinned V126 source changed: " + name)
    require(previous.render_markdown(v126) == previous.OUT_MD.read_text(encoding="utf-8"),
            "the V126 report differs from its certificate")
    v116 = common.load_bound(vortex.OUT_JSON, "ccd590e0072b2cd9822306f14803bed6bfd047e4ecabdcab3d458fa0fed05a68")
    v119 = common.load_bound(tensor.OUT_JSON, "d1307df5b8446d88c9aea94da04da575a9304e74a95969d9f5478d1280988cdb")
    _, _, v123, _, v125 = previous.load_parents()
    comparison = v126["Higgs_defect_fermion_phase"]["comparison_sign"]
    require({r["quotient_word"] for r in v125["finite_vacuum_lifts"]["vacuum_preserving_sign_lifts_inside_f_k_Rtilde"]}
            == {"P", "P*k^4"}, "the inherited finite lift options changed")
    flat = candidates.tensor_test(v116, v119, comparison)
    wall = candidates.packet_test(v116, v123, comparison)
    require(flat["negative_phases"] == 6 and wall["solutions"] == [["z11"], ["z00", "z10"]],
            "the classified source or wall solutions changed")
    files = [Path(__file__), Path(candidates.__file__), ROOT / "test_susy_v127_tensor_and_wall_mass_audit.py"]
    report = {
        "version": "V127", "schema": "susy_v127_tensor_and_wall_mass_v1", "parent_core_sha256": PARENT_CORE,
        "bound_ancestor_cores": {v["version"]: v["core_sha256"] for v in (v116, v119, v123, v125, v126)},
        "ordinary_tensor_comparison": flat, "tagged_wall_pair": wall,
        "bilinear_mass_obstruction": candidates.mass_obstruction(wall["pairs"]),
        "composite_mass_divisor": candidates.composite_mass_divisor(wall["pairs"]["z11"],
                                                                    wall["determinant_exponents_of_coefficient"]),
        "free_massive_amplitude": candidates.free_pair_test(),
        "terminal_decision": {
            "coarse_tensor_source_with_changed_characteristics_supplies_sign_on_basic_products": True,
            "same_characteristics_flat_shift_of_original_U_cup_can_supply_probe_sign": False,
            "selective_wall_pair_has_correct_relative_closed_eta": True,
            "uniformly_invertible_sign_preserving_Weyl_bilinear_suffices_on_unit_flux_probe": False,
            "free_massive_wall_pair_alone_preserves_amplitude": False,
            "original_action_or_full_orbifold_regulator_established": False, "closed_gates": [],
        },
        "gate_ledger": v126["gate_ledger"],
        "artifact_hashes": {path.name: common.file_sha(path) for path in files},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    flat, wall = report["ordinary_tensor_comparison"], report["tagged_wall_pair"]
    free = report["free_massive_amplitude"]
    return f"""# V127. Can the existing tensors or wall fields supply the V126 sign?

Two mechanisms reproduce the closed-wall sign on restricted backgrounds. The ordinary tensor construction changes quantized source classes. A pair of conditional V123 wall fields has the right relative eta invariant with a selective sign assignment. On the unit-flux probe, the sign itself forces a zero of any ordinary sign-preserving mass determinant in this Weyl class, even after adding fields and mixing their masses. On a separate zero-flux probe a finite free mass changes the magnitude of the wall amplitude. All tests concern the marked spin branch. G1–G8 remain open.

## An exhaustive tensor test on a zero-source background

On a closed spin five-manifold Y let L have integral first Chern class h, let H be its mod-two reduction, and let λ compare two lifts at fixed effective physical parity. The required V126 ratio is (−1) to the power d∫Hλ³, where d is the z11 activation bit. Consider the ordinary coarse product X = Y × S². Let j be the inclusion at z11, π the fibre projection, t = j₊1 the unit integral point Thom class, and m the flat differential sign line. Its characteristic class u = β₂λ reduces to λ². Write a check for a differential refinement, with m already understood as differential.

The even hyperbolic tensor lattice U has cross action exp(2πi∫ Ŷ₁ Ŷ₂). Take candidate shifts Δ₁ = d ĥ m and Δ₂ = d ť m. Both have zero curvature. Expanding the cross action and using the differential flat-cup rule gives its change in turns,

`(d/2) ∫_Y λ [ H r₂(π₊Y₂) + r₂(j*Y₁) + Hλ² ]   mod 1.`

Here Y₁,Y₂ in the bracket are the integral characteristic classes of the original sources. The three terms come from Δ₁Ŷ₂, Ŷ₁Δ₂ and Δ₁Δ₂ respectively. For basic sources pulled up from Y, π₊Y₂ vanishes. For the inherited Y₁ = p₁(TX)/2 − 2ℓ − 60h², its restriction reduces to w₄(TY). This vanishes on a closed spin five-manifold because the Wu class v₄ = w₄ pairs by Sq⁴ on degree one. Thus the last term gives the desired sign on these products. This uses a new comparison-dependent coupling on the existing tensor fields. [Hopkins–Singer, differential cohomology](https://arxiv.org/abs/math/0211216) · [Monnier–Moore, quantized tensor sources](https://arxiv.org/abs/1808.01334)

Take X = RP³ × S² × S² with λ primitive on RP³, h the unit on the first sphere and t the unit on the second. Take the weak bundle L ⊕ 1, the trivial color bundle and the determinant lift pulled from the first sphere. The gauge half class ℓ vanishes by that pullback. The tangent spin half-Pontryagin class is zero by additivity across the spin factors of dimension at most three. Also h² = 0, so both frozen integral sources vanish, including their torsion components.

By integral Künneth, Tor H⁴(X;ℤ) has basis (u h, u t), both of order two. The diagonal linking values are zero because h² = t² = 0. The off-diagonal value is ½∫λ³ h t = ½, with the sphere factors reduced mod two. Any flat shift has torsion characteristic. Its continuous flat ambiguity comes from real cohomology and pairs trivially with torsion. Cross terms with the old differential sources vanish because their *integral* classes vanish. Therefore for shift rows (a,b) and (c,e) the exact relative phase is (−1)^(ae+bc). Of the 16 possible ordered characteristic pairs, {flat['negative_phases']} give −1. They are precisely the ordered bases. Every successful assignment changes both original quantized sources. A change of basis of the tensor lattice leaves the initial zero pair fixed.

This counterexample rules out characteristic-preserving flat source shifts of the ordinary U cross action as a universal repair on these products. A compensating string or a separate quantized term would require its own action and boundary law. There is also an orbifold normalization issue. On the supported local disk the map z ↦ z⁴ pulls the unit coarse Thom class to four times the unit cover class. Multiplication by the order-two m kills that pullback. The coarse sign alone therefore does not define its microscopic lift to the orbifold. [V116 Thom normalization](SUSY_V116_STRATUM_PUSHFORWARD_AND_VORTEX_AUDIT.md)

## Which wall pairs have the required eta invariant?

Each physical V123 packet contains exactly two lines with odd order-four tag. Their determinant weights (k₁,k₂) are (1,1) at z00 and z10, and (−1,3) at z11. Write ρ for the order-four line and σ for the effective parity line. The two coefficients are L^k₁ ρσ and L^k₂ ρ⁻¹σ. Give just this pair an additional comparison sign Λ. Charge conjugation in five spin dimensions and k₁+k₂=2 turn the change in eta into the eta of

`(Λ−1)(L−L⁻¹)V,   V = L^(k₁−1) ρσ.`

The spin Thom identity moves this to ξ on the three-dimensional transverse zero set Z of B₀ in L² with coefficient (Λ−1)V. The V twist contributes zero modulo one. Indeed, the degree-four spin index density of (Λ−1)(V−1) on a filling is the mixed first-Chern product. Both underlying complex lines extend over a spin filling of Z because Ω₃^Spin(BU(1)²) = 0. In the spin bordism spectral sequence its only possible term is H₂(BU(1)²;ℤ₂), and the incoming d₂ from integral H₄ is onto by Sq² hᵢ = hᵢ². Connections can extend without preserving flatness inside. The boundary mixed cup therefore evaluates to ½∫_Z λ r₂c₁(V). Both factors extend from Y and the divisor is dual to 2h, so this expression vanishes. Consequently each selectively twisted pair contributes exactly ½∫_Y Hλ³ mod one, even with the horizontal finite tags present. The independent round RP³ × S² probe gives ½ for either common sign on the pair. [V126 spin Thom identity](SUSY_V126_DEFECT_LINE_GLUING_AUDIT.md) · [Freed–Lott, flat index pairing](https://arxiv.org/abs/0907.3508)

The four sectors retain respectively no packet, (z10,z11), (z00,z11), and (z00,z10). The target sign bits on the unit-flux probe are (0,1,1,0). Exactly two of the eight site assignments work for all sectors: twist the odd-tagged pair only at z11, or twist it at both z00 and z10. A uniform twist through D_R² acts on both odd tags everywhere and gives zero in every sector for these packets. The V125 fixed-vacuum choices P and Pk⁴ are also uniform on these proposed even-external-charge fields at fixed effective parity. Neither calculation supplies the site-selective lift from the original action.

At z11 the reduced determinant and finite charges admit the candidate mass coefficient Φ₋B₀/M* for the (−1,3) pair. Its determinant weight is −4+2 = −2, the two order-four tags add to zero, and the two parity tags add to zero. With the V123 chiral scalar R-charge assignment the superpotential has R charge two. V116 gives the product winding {wall['unit_vortex_winding_of_coefficient']} for a unit B₀ vortex. This alone does not identify the mass divisor or the local spectrum with the B₀ defect. A microscopic coupling including the full normal bundle remains to be derived.

## The sign forces a zero of an ordinary mass determinant

This obstruction applies to any finite set of complex four-dimensional Weyl fields whose comparison sign is an involution on their internal coefficient bundle. Allow arbitrary integer determinant weights, arbitrary mixing within the two eigenspaces and smooth scalar bilinear masses that preserve the involution. Work on the round RP³ × S² product probe with unit determinant flux and all other horizontal finite tags trivial. At zero comparison sign write E₋ for the sum of the lines selected for twisting, and K = ∫_S² c₁(E₋). The two-sphere Dirac index is K. For the chosen spin orientation the difference of the two reduced lens eta values is ¼. Product separation gives a relative exponent K/4 mod one. The desired minus sign therefore requires K ≡ 2 mod 4.

A scalar Weyl mass restricts to a symmetric form on E₋ because invariance forbids off-diagonal terms between opposite sign eigenvalues. If this form were nonsingular everywhere, it would identify E₋ with its dual. Its determinant is a section of (det E₋*)², of degree −2K on the sphere. A nowhere-zero section requires K = 0. For the minus sign that degree is **4 modulo 8**, so every such mass matrix loses rank somewhere. For each actual pair K = 2 and the degree is −4. The obstruction persists for spectators participating in a larger bilinear whenever the enlarged block still gives the minus sign. Taking all mass scales large cannot remove this topological zero. A zero of the mass matrix motivates a defect calculation. It does not by itself count zero modes of the coupled differential operator or determine their interacting amplitude. [Round product eta normalization](SUSY_V125_BULK_PHASE_AND_WALL_DESCENT_AUDIT.md)

For the z11 candidate there is an exact calculation on the zeros of the *mass coefficient itself*. Let s = Φ₋B₀, a section of L⁻², and suppose its zeros are transverse. With the normal spin root L⁻¹, its spin Euler factor is L⁻¹−L. The pair identity above therefore gives ξ_Y(change) = −ξ_{{Z_s}}((Λ−1)V) mod one. On the unit-flux sphere choose B₀ to be a holomorphic quadratic and Φ₋ to be the metric conjugate of a holomorphic quartic with disjoint simple roots. Pull both sections across RP³. The product has two positive and four negative simple zeros. On these sheets take trivial spectator holonomies and the product spin choice. Each positive sheet contributes ¼ turn and each negative sheet contributes −¼ turn. The oriented divisor sum is −½, and the inverse Euler sign recovers the required ½ turn. This explicitly realizes the closed phase on a composite mass profile. The profile is an off-shell smooth test, and the calculation uses the index class without assuming it solves the vortex equations.

## A nonzero mass still changes the free amplitude

Use the sector selecting z11, a flat spatial three-torus and a time circle of circumference β. Take antiperiodic temporal spin, periodic spatial spin, trivial horizontal gauge and parity, and constant nonzero Higgs backgrounds. Work at fixed effective parity and freeze the spectators. The V126 invertible correction is the unit because there is no Higgs zero. Put the extra sign around time on just the selected pair. At finite Dirac mass |m|, its fermions become periodic. For spatial energy E, the periodic/antiperiodic scalar second-order determinant ratio is (cosh βE − 1)/(cosh βE + 1) = tanh²(βE/2). A four-component Dirac determinant gives its square. If the sign acts on both chiral multiplets, the two complex scalars change in the opposite boundary-condition direction, with their determinants in the denominator. Thus

`|Z_twisted/Z_original| = ∏_n tanh⁸(β E_n/2) ≤ tanh⁸(β |m|/2) < 1.`

For the fermion block alone the exponent is four and the ratio is also strictly below one. The spatial sum of the log ratio converges exponentially. For β, spatial lengths and mass all equal to one, truncation at maximum momentum index {free['cube_cutoff']} gives a whole-pair ratio of approximately **{free['whole_pair_ratio_truncated']}**, with an omitted absolute log ratio below {float(free['omitted_absolute_log_ratio_upper_bound_estimate'])*1.01:.2g} (rounded conservatively). The bound follows by counting 24k²+2 momenta on the k-th cube shell and using E ≥ 2πk. This excludes this isolated free massive pair as an amplitude-preserving implementation. Interacting determinants, compensating spectator responses and a regulated invertible heavy-mass limit are outside this calculation.

The remaining physical question is whether the microscopic theory can supply the site-selective sign with an invertible amplitude and consistent orbifold gluing, or account for the required torsion tensor charges. These calculations establish neither a full regulator nor an experimental prediction.

Certificate SHA-256 core `{report['core_sha256']}`.
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    report = build_report()
    if args.write:
        OUT_JSON.write_text(json.dumps(report, sort_keys=True, indent=2)+"\n", encoding="utf-8", newline="\n")
        OUT_MD.write_text(render_markdown(report), encoding="utf-8", newline="\n")
    print(json.dumps({"version": report["version"], "core_sha256": report["core_sha256"],
                      "closed_gates": report["terminal_decision"]["closed_gates"]}))


if __name__ == "__main__":
    main()
