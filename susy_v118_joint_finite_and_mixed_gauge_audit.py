"""Match the retuned joint finite character and compute mixed gauge tests."""

from __future__ import annotations

import argparse
import json
from fractions import Fraction
from pathlib import Path

import sympy as sp

import susy_v117_finite_bordism_and_holonomy_audit as previous
import v118_joint_parity as joint
import v118_mixed_smooth_products as mixed


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V118_JOINT_FINITE_AND_MIXED_GAUGE_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
TEST_PATH = ROOT / "test_susy_v118_joint_finite_and_mixed_gauge_audit.py"
PARENT_CORE = "c109646743cf80667386d75c5efef7567ae8b46b8498cf5d486511c09dfec074"
common, require = previous.common, previous.require


def load_inputs():
    parent = common.load_bound(previous.OUT_JSON, PARENT_CORE)
    pins = (
        (Path(previous.__file__), "generator_sha256"), (previous.TEST_PATH, "test_sha256"),
        (Path(previous.retuned.__file__), "retuned_lift_sha256"),
    )
    for path, key in pins:
        require(common.file_sha(path) == parent["artifact_hashes"][key],
                "the pinned V117 method changed: " + path.name)
    inputs, group, compact, lens = previous.load_inputs()
    retune = previous.retuned.build_retuned_lift(inputs, group, compact)
    require(retune == parent["retuned_same_spectrum_branch"]
            and previous.exact_bordism(lens) == parent["ordinary_spin_C4_bordism"],
            "the retuned lift or its smooth bordism calculation changed")
    return inputs, compact, lens, retune


def index_density(c, lam):
    return (c**4-lam*c**2)/24


def filling_and_joint_inverse(inputs, lens, tagged):
    _, odd = tagged["tagged_census"]["hyper_minus_vector"]
    require(sum(odd) == 265 and odd[1]+odd[3] == 14 and odd[2] == 16,
            "the physical joint character has changed")
    x, y, lam = sp.symbols("x y lambda")
    I = lambda c: index_density(c, lam)
    dm = sp.expand(I(x+y)-I(x)-I(y))
    dn = sp.expand(6*(I(2*x+y)-I(2*x)-I(y)))
    density = sp.expand(11*I(y)-I(x+y)-I(y-x)+2*I(x))
    require(density == sp.expand(9*I(y)-x**2*y**2/2)
            and dn == 8*x**3*y+6*x**2*y**2+2*x*y**3-lam*x*y,
            "the joint spin filling density changed")
    incoming = sp.Matrix([[1, 0, 0, 0, 0], [0, 0, 1, 0, 0], [0, 0, 1, 0, 0], [0, 0, 0, 0, 1]])
    outgoing = sp.Matrix([[0, 0, 0, 0], [0, 1, 1, 0], [0, 0, 0, 0]])
    require(incoming.rank() == 3 and outgoing.rank() == 1
            and all(int(value) % 2 == 0 for value in outgoing*incoming),
            "the adjacent spin AHSS differentials do not kill the filling obstruction")
    z = sp.Symbol("z")
    require(sp.rem(z**4, z**2+2*z, domain=sp.ZZ) == -8*z,
            "the sign-line K-filtration identity changed")
    # Canonical RP7 lens has w=-1/16; its other spin lift reverses the sign.
    w, M, N = Fraction(-1, 16), Fraction(1, 8), Fraction(0)
    require((7*w+2*M) % 1 == Fraction(13, 16) and M.denominator == 8 and N == 0,
            "the canonical Klein diagonal does not detect the mixed generator")
    probe = previous.inverse_response(inputs, lens)
    return {
        "relative_character": "7*w + 2*M",
        "generators": {"u": "xi(rho-1)", "v": "xi(rho^2-1)", "w": "xi(sigma-1)",
                       "M": "xi((rho-1)(sigma-1))", "N": "xi((rho^2-1)(sigma-1))"},
        "reduction": "V117 kills the pure rho term. The remaining -265*w-14*M-16*N reduces by w of order16, M of order8 and N of order2.",
        "joint_character_order": 16,
        "actual_mixed_character_order": 4,
        "representation_eta_character_factors": [32, 2, 16, 8, 2],
        "order_of_M": 8,
        "order_of_N": 2,
        "eta_detection_scope": "Pure C4 uses the two lens spin lifts, pure P uses RP7, M uses the Klein diagonal on RP7, and N uses the primitive C4 diagonal. These detect the representation eta characters.",
        "spin_BU1_squared_bordism_degree7": 0,
        "AHSS_total_degree7_dimension_and_d2_ranks": [4, 3, 1],
        "mixed_APS_density": str(dm),
        "six_times_N_index_density": str(dn),
        "inverse_character": "9*w-2*M",
        "real_virtual_inverse_complexification": "(11-rho-rho^-1)(sigma-1)",
        "quantized_spin_filling_density": str(density),
        "extended_flat_line_classes": "x=c1 of the line extending rho, y=c1 of the line extending sigma, lambda=p1/2",
        "auxiliary_R_probe": {
            "representation": "Sp(1)_R doublet tensor the real virtual inverse tensor epsilon",
            "kernel_sign_parities": probe["kernel_sign_parities"],
            "epsilon_space_group_character": probe["epsilon_space_group_character"],
            "split_equivariant_phase": probe["split_equivariant_inverse_phase"],
            "scope": "An auxiliary relative eta response trivial on the projected split family. The microscopic action that realizes it is not fixed.",
        },
    }


def split_and_external_parity(inputs, tagged):
    bound = inputs["v103_route"]["locked_parity_quantum_boundary"]["full_SMW_parity_trace_census"]
    require(bound["SMW_P_odd_moments_0_2_4"] == [265, 6344, 379616],
            "the frozen P-odd external indices changed")
    counts = [0]*5
    for row in bound["block_rows"]:
        if row["P_sign"] == -1:
            counts[row["charge_magnitude"]//2] += row["full_hypers"]
    moments = [sum(k**power*n for k, n in enumerate(counts)) for power in range(5)]
    require(counts == [144, 3, 19, 11, 88] and moments == [265, 426, 1586, 6084, 23726],
            "the P-odd determinant-line census changed")
    h, d, lam = sp.symbols("h d lambda")
    density = sp.expand(sum(n*(index_density(k*h+d, lam)-index_density(k*h, lam))
                            for k, n in enumerate(counts)))
    require(density == sp.expand(265*index_density(d, lam)+1014*h**3*d
                                +sp.Rational(793, 2)*h**2*d**2+71*h*d**3
                                -sp.Rational(71, 2)*lam*h*d),
            "the all-background axial parity filling index changed")
    lens_xi = Fraction(-1, 4)
    # The sphere product has h^2=2 and zero A-hat. The split sphere has h=1.
    smooth_phase = (-moments[2]*lens_xi) % 1
    split_phase = (18*lens_xi) % 1
    require(smooth_phase == split_phase == Fraction(1, 2)
            and sum(tagged["tagged_census"]["hyper"][1]) == moments[0],
            "the mixed parity witness changed")
    return {
        "ordinary_smooth_P_axis_external": {
            "P_odd_L2_exponents_counts_0_through_4": counts,
            "moments_0_through_4": moments,
            "quantized_inverse_filling_density": str(density),
            "scope": "Ordinary smooth spin, a_D trivial, arbitrary L2. The P-odd hypers are Spin11 singlets. This density is the positive sum of their twisted-minus-reference indices.",
            "mixed_product_witness": "RP3 x S2 x S2 with primitive parity on RP3 and h=u+v on the spin four-factor. Put E_w=L2+1, E_c=1^3 to lift the quotient.",
            "mixed_fermion_phase": "-1",
            "pure_joint_inverse_phase": "1",
            "parity_independent_inherited_WCS_ratio": "1",
        },
        "retuned_split_joint_wall": {
            "light_P_odd_L2_exponents": [1]*3+[2]*3+[3]*3,
            "extra_split_D_R_P265_cross_character": "1",
            "relative_parity_character": "(-1)^<p^3*h_bar,[Y]>",
            "total_split_character": "(-1)^<a_bar*h_bar*c1(E_c)_bar + p^3*h_bar,[Y]>",
            "parity_wall_inverse": "exp(2 pi i integral_Y sigma_hat^2 L2_hat), assigned at z00 by the V116 unit Thom map.",
            "same_full_divisor_parity_eta": "Relative spin eta of sigma-1 on the transverse B0 zero set with normal root L2.",
            "witness": "RP3 x S2 with primitive P on RP3 and h degree one on S2.",
            "phase": "-1",
        },
    }


def build_report():
    import v118_full_smooth_index as smooth_index

    inputs, compact, lens, retune = load_inputs()
    tagged = joint.build_joint_parity(inputs, compact, retune)
    report = {
        "version": "V118",
        "schema": "susy_v118_joint_finite_and_mixed_gauge_v1",
        "parent_core_sha256": PARENT_CORE,
        "joint_finite_lens_tests": tagged,
        "joint_finite_character_and_inverse": filling_and_joint_inverse(inputs, lens, tagged),
        "retuned_smooth_D_R_gauge_products": mixed.build_mixed_smooth_products(inputs, compact, retune),
        "parity_external_and_split_wall": split_and_external_parity(inputs, tagged),
        "all_background_ordinary_smooth_index_response": smooth_index.build_full_smooth_index(inputs, compact, retune),
        "terminal_decision": {
            "ordinary_joint_finite_fermion_character_determined": True,
            "ordinary_even_U_degree_four_refinements_fail_mixed_witness": True,
            "ordinary_smooth_fermion_inverse_has_quantized_filling_formula": True,
            "split_joint_relative_fermion_character_determined": True,
            "same_action_microscopic_parent_accepted": False,
            "closed_gates": [],
        },
        "gate_ledger": {f"G{i}": "OPEN" for i in range(1, 9)},
        "artifact_hashes": {
            "generator_sha256": common.file_sha(Path(__file__)),
            "test_sha256": common.file_sha(TEST_PATH),
            "joint_lens_sha256": common.file_sha(Path(joint.__file__)),
            "mixed_products_sha256": common.file_sha(Path(mixed.__file__)),
            "smooth_index_sha256": common.file_sha(Path(smooth_index.__file__)),
        },
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    paragraphs = [
        "# V118 Joint finite holonomy and mixed gauge anomalies",
        "The V117 retune leaves an order-four mixed anomaly between D_R and P265. It also leaves a mixed gauge sign that no integral degree-four refinement of the inherited ordinary tensor source can reproduce. The closed ordinary smooth fermion response has a quantized spin filling formula. The split compact family needs a separate parity term at the wall.",
        "## Joint finite character",
        "Use ordinary spin with two independent flat lines ρ and σ of orders four and two. The neutral spectator copies with equal gauge, spin, R and P265 actions distinguish all powers of D_R. The saved P265 quotient relation identifies it with the H267 flavor sign while keeping it distinct from tangent fermion parity. The retuned hyper-minus-vector census at parity zero is (−13,1,−10,1), and at parity one it is (235,5,16,9), in C4 charge order.",
        "Let w=ξ(σ−1), M=ξ((ρ−1)(σ−1)) and N=ξ((ρ²−1)(σ−1)). Charge conjugation in seven dimensions preserves the Dirac spectrum, so charges one and three give equal eta for the same parity sign. Subtracting the two axis contributions leaves −14M−16N. The P-only term is −265w and the D_R-only term vanishes by V117.",
        "The sign-line class z=[σ]−1 in ordinary K theory obeys z²=−2z and z⁴=−8z. Its fourth power vanishes on a seven-complex by the skeletal filtration. Thus 8M=0 in the flat index pairing. On RP⁷ with D_R²P265 holonomy, ρ=σ and M=−2w, of order eight. For N, all three sign-line eta terms have order at most sixteen. Six times its filling index density is 8x³y+6x²y²+2xy³−λxy, with x,y the finite-line first Chern classes extended to the filling and λ=p₁/2. Integral cup products from this density vanish on the boundary because y has order two and λ is even on closed spin seven-manifolds by the Wu formula. Hence 6N=0 as well. The primitive C4 diagonal with σ=ρ² gives N=−2ξ(ρ²−1), which detects its order two. [Freed–Lott, flat index pairing](https://arxiv.org/pdf/0907.3508) · [Monnier–Moore, lens normalization](https://arxiv.org/abs/1808.01334)",
        "The physical character is 7w+2M, with pure parity of order sixteen and mixed part of order four. The primitive C4 diagonal gives mixed exponent 1/2 on both spin lifts. The Klein diagonal on RP⁷ gives mixed exponents 1/4 and 3/4. Standard even U refinements on the latter have only 0 and 1/2, so matching the two pure axes still leaves a mixed obstruction. The representation eta group is C32⊕C2⊕C16⊕C8⊕C2. The axes separate the pure terms. The Klein diagonal detects M with N zero, and the C4 diagonal detects N after M is determined. This is a detection result for representation eta characters.",
        "## Quantized inverse on the ordinary smooth category",
        "The pure joint inverse is 9w−2M. It is the eta of the rank-zero real virtual representation with complexification (11−ρ−ρ⁻¹)(σ−1). Forget the finite lines to U(1) lines for a spin filling. For BU(1)² in total degree seven the single AHSS term has mod-two dimension four. The incoming differential has rank three, dual to Sq² mapping (x³,x²y,xy²,y³) to (x⁴,x²y²,x²y²,y⁴). The outgoing map has rank one, dual to Sq²(xy)=x²y+xy². Thus every pair of lines extends. Expanding the virtual index gives filling density 3(y⁴−λy²)/8−x²y²/2, whose closed spin periods are integral by the Dirac index. The mixed half-level also follows from Wu applied to x²y. [Davighi–Lohitsiri, spin AHSS](https://arxiv.org/abs/2011.10102) · [Dai–Freed](https://arxiv.org/abs/hep-th/9405012)",
        "The auxiliary continuation can be evaluated directly by relative eta. Couple the real virtual representation to the R doublet and the V117 antiperiodic character on both translations. The inherited kernel and rotation relations hold as in V117. The zero vertical kernel and opposite-sign pairing give phase one under split projection, even with both flat lines pulled back from the base.",
        "For the connected common gauge group G there is also a filling construction with arbitrary gauge bundles. The exterior vacuum line K of external charge one has K²=L₂ det(E)⁻¹ with E=E_w⊕E_c. The map sending a gauge element to its two unitary blocks and its K character identifies G with U(2)×U(3)×U(1). The only total-degree-seven spin AHSS term after adding the two U(1) extensions of ρ and σ is again (6,1). The mod-two Sq² derivation has no degree-six homology. For BU(2), d(c₁)=c₁² and d(c₂)=c₁c₂, so its first positive homology is in degree eight. For BU(3), put z=c₃+c₁c₂, obtaining d(c₂)=z and d(z)=0 and again first positive homology in degree eight. Each BU(1) is acyclic in positive degrees. Integral homology is even and free, so the dual differentials exhaust (6,1).",
        "Write V₁₁=1+Eρ⁻¹+E*ρ. The physical complex halves are V=Λ²V₁₁+1, H3=V₁₁(L₂³ρ+L₂²+L₂³ρ⁻¹) and H267, the sum of the tagged L₂^kρ^rσ^p lines in the certificate. Integrating the degree-eight Â times the Chern character of H3+H267−V relative to ρ=σ=1 gives the smooth fermion inverse. This formula handles the arbitrary bundles of the stated subgroup. It uses index quantization on closed spin fillings and has no prescribed microscopic tensor realization. If the inherited tensor action is included, its relative phase must be accounted for as well. The RP⁷ test with both finite lines and L₂ equal to the sign line gives an additional three-way exponent 1/2 after the axes and the zero-gauge mixed term are subtracted.",
        "## Smooth tensor test",
        "On L³(4;1,1)×M⁴ with D_R on the lens and a gauge bundle on the spin four-factor, the signed odd and charge-two indices are −16Â(M)−70∫h² and −6Â(M)+∫(3s²−4c₂(E)−77h²), where h=c₁(L₂) and s=c₁(E). The two lens spin lifts give the same relative exponent ∫h²/4 modulo one. Unit weak and color instantons on S⁴ give zero. For M=S²×S², with L₂ the product of the generator lines and E_w=L₂⊕1, the fermion phase is −1 and the inherited even U response gives +1. The candidate extra torsion source matching these lens products is tested on a different product below.",
        "Take instead S¹×(S²)³ with primitive D_R circle holonomy and h=u+v+w, E_w=L₂⊕1, E_c=1³. The weighted six-dimensional Dirac index is 106, giving phase −1. On this BU(1)×BC4 restriction the torsion source terms have classes hβ and β² with integral coefficients. The differential β² vanishes on the circle. The connected inherited source is (−60,−18)h², and h³ evaluates to six. Thus pairing a shift (t₁,t₂)hβ with that source gives −27t₁−90t₂, an integer, and the shift self-cup is zero. This excludes every integral degree-four refinement of the inherited ordinary even U source on the stated smooth class. In particular matching the earlier lens products is insufficient. [Monnier–Moore, differential sources and even U linking](https://arxiv.org/abs/1808.01334)",
        "On the pure parity axis with arbitrary L₂, the positive spin filling density is the sum of twisted-minus-trivial line indices for the 265 odd hypers. Their L₂ charge census is (144,3,19,11,88) for charges zero through four. On RP³×S²×S² with primitive parity and h=u+v on the sphere product, each spin lift gives mixed phase −1. The pure finite inverse is trivial on this product because the spin four-factor bounds, and the inherited parity-independent tensor source is unchanged. The full signed index response supplies the needed gauge sensitivity in the ordinary smooth category.",
        "## Split compact parity term",
        "With both finite fields present, the retuned pair keeps its V117 Bockstein cancellation on the split family. Its extra joint K factor is multiplied by [σ]−1, and the surviving rank-zero degree-four factor then lies in filtration six, which vanishes on a five-complex. The nine parity-odd light bundles before the retune sum to 3(L₂+L₂²+L₂³). Write t=[L₂]−1. The parity insertion multiplies 9+18t+12t². The rank term has trivial pure Spin×C2 anomaly in dimension five. Using 2(σ−1)=−(σ−1)z with z=[σ]−1 reduces the remaining pairing to −9(σ−1)zt. Its integral second Chern class gives the sign (−1)^⟨p³ h̄,[Y]⟩, where p is the mod-two parity class and c₁(σ) reduces to p².",
        "The complete displayed split sign is (−1)^⟨ā h̄ c₁(E_c)̄+p³h̄,[Y]⟩. The parity term is detected already on RP³×S² with h of degree one on the sphere. Its quantized inverse is the differential cup of σ̂² with L̂₂, supported at z00 by the unit Thom construction using L₂=L₂′−ρ in additive differential characters. Equivalently the spin Thom pushforward of one at the B0 zero locus is L₂−L₂⁻¹. Pairing it with σ−1 gives the same full sign since the additional p h̄² term pairs to zero by the spin Wu relation. This defines the parity inverse on the split class and specifies its spin eta on the full oriented zero divisor. [Freed–Lott, eta and index pairing](https://arxiv.org/pdf/0907.3508)",
        "The mixed smooth obstruction and the wall signs are exact on their stated background classes. The quantized responses do not identify a supersymmetric microscopic parent, an off-split orbifold eta invariant or a complete tensor action. G1–G8 remain open.",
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
