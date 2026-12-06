"""Test a change of global gauge form against the V119 relative anomalies."""

from __future__ import annotations

import argparse
from fractions import Fraction
from itertools import product
import json
from pathlib import Path

import sympy as sp

import susy_v119_retune_and_response_compatibility_audit as previous
import v93_localized_singlet_anomaly as localized
import v120_determinant_reduction as determinant
import v120_empty_orbit_reconstruction as reconstruction
import v120_higher_extension_tests as higher
import v120_minimal_product_cover as cover


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V120_GLOBAL_COVER_AND_BOUNDARY_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
TEST_PATH = ROOT / "test_susy_v120_global_cover_and_boundary_audit.py"
PARENT_CORE = "d1307df5b8446d88c9aea94da04da575a9304e74a95969d9f5478d1280988cdb"
common, require = previous.common, previous.require


def load_inputs():
    v119 = common.load_bound(previous.OUT_JSON, PARENT_CORE)
    pins = (
        (Path(previous.__file__), "generator_sha256"),
        (previous.TEST_PATH, "test_sha256"),
        (Path(previous.auxiliary.__file__), "auxiliary_compact_index_sha256"),
        (Path(previous.retunes.__file__), "retune_constraints_sha256"),
        (Path(previous.tensor_lattices.__file__), "tensor_lattice_constraints_sha256"),
    )
    for path, key in pins:
        require(common.file_sha(path) == v119["artifact_hashes"][key],
                "the pinned V119 method changed: " + path.name)
    v118, inputs, compact, retune = previous.load_inputs()
    v117_audit = previous.previous.previous
    v117 = common.load_bound(v117_audit.OUT_JSON, previous.previous.PARENT_CORE)
    require(previous.standard_relative_response(v118, inputs)
            == v119["prescribed_smooth_and_split_response"]
            and previous.source_free_index_crosscheck(v118) == v119["source_free_index_crosscheck"],
            "a V119 response or witness differs from fresh arithmetic")
    return v117, v118, v119, inputs, compact, retune


def reduced_cover_crosscheck(reduction):
    """Check the cover using the reference gauge bundle and three line classes."""
    a, b, h, lam, H, B, half_lam = sp.symbols("a b h lam H B half_lam")
    density = determinant.parse_polynomial(reduction["reference_bare_APS_density"])
    pure = density.subs({h: 0, b: 0})
    triple = sp.expand(3 * (density - pure).subs({h: 4 * H, b: 8 * B}))
    require(determinant.divisible_polynomial(triple, 1, a, B, H, lam),
            "the reference filling polynomial has fractional coefficients")
    counts = {"flat_order_4": 0, "flat_order_16": 0}
    for (a_power, b_power, _, _), coefficient in sp.Poly(
            triple.subs(lam, 2 * half_lam), a, B, H, half_lam).terms():
        order = 4 if a_power else 16
        require((a_power or b_power) and coefficient % order == 0,
                "a determinant-only residual coefficient survives on the boundary")
        counts[f"flat_order_{order}"] += 1
    return {
        "integer_filling_polynomial": str(triple),
        "monomials_annihilated": counts,
        "reference_filling": (
            "The reference E_w=L2+1, E_c=1^3, K=1 extends once the three lines "
            "H, a and B extend. In the spin AHSS for BU(1)^3 the only possible "
            "degree-seven entry is (6,1). The Sq2 complex over F2 is a tensor product "
            "of single-generator complexes with d(t^j)=j*t^(j+1). Its positive "
            "degree homology vanishes, so the three lines have a spin filling."
        ),
    }


def lift_groupoid_and_split_sector(kernel_factors):
    """Construct the split cochain term and evaluate it on a test four-torus."""
    require(kernel_factors == [4, 8], "the lift groupoid has a different kernel")
    root_order, parity_order = kernel_factors
    kernel_order = root_order * parity_order
    t4_root_lifts = tuple(product(range(root_order), repeat=4))
    parity_multiplicity = parity_order**4
    t4_untwisted = Fraction(len(t4_root_lifts) * parity_multiplicity, kernel_order)
    # For a=t1, c=t2*t3, h=p=0, changing the root by t4 changes the sign.
    t4_color = Fraction(sum((-1)**lift[3] for lift in t4_root_lifts) * parity_multiplicity,
                        kernel_order)
    require(t4_untwisted == 32**3 and t4_color == 0,
            "the finite split lift sum disagrees with the character calculation")
    return {
        "obstructions_in_original_background": [
            "r4(h) in H^2(M;C4)",
            "delta_16(p) in H^2(M;C8), for 0 -> C8 -> C16 -> C2 -> 0",
        ],
        "fiber": (
            "When both obstructions vanish, lifts up to isomorphism form an H^1(M;C4 x C8) "
            "torsor. Their automorphisms over the fixed original bundle are H^0(M;C4 x C8)."
        ),
        "unweighted_fiber_cardinalities_on_trivial_connected_backgrounds": {
            "S6": str(Fraction(1, kernel_order)),
            "S1_x_S5": "1",
            "T6": str(kernel_order**5),
        },
        "split_cochain_descent": {
            "root_cochain": "ell in C^1(M;Z4), delta ell=r4(h)",
            "closed_degree_three_class": "Lambda_3=a_bar cup c_bar + p cup p cup p",
            "coboundary": "delta(ell_bar cup Lambda_3)=h_bar cup Lambda_3",
            "relative_weight": "(-1)^integral(ell_bar cup Lambda_3)",
            "cochain_order": "Take h_bar cup Lambda_3 as the representative of the inherited class.",
            "reference": "Choose compatible cochain representatives for the background and its lifts.",
            "weighted_T4_trivial": str(t4_untwisted),
            "weighted_T4_nontrivial_color_character": str(t4_color),
            "T4_color_example": (
                "Use h=p=0, D_R on the first circle, and c1(E_c) the cup of the second and third "
                "circle classes. Choose c1(E_w)=-c1(E_c) and trivial K. Translation of the root "
                "lift by a generating C4 holonomy on the fourth circle pairs opposite signs."
            ),
        },
        "Wall_witness_lifts": False,
        "Wall_witness_obstruction": "The primitive non-torsion h has nonzero reduction mod 4.",
        "RP7_parity_witness_lifts": False,
        "RP7_parity_witness_obstruction": (
            "A homomorphism from pi1(RP7)=C2 into C16 sends the generator to an even element."
        ),
        "ordinary_six_dimensional_relative_theory": {
            "construction": (
                "Apply the spin symmetry extension construction of Kobayashi, Ohmori and Tachikawa "
                "to the inverse ordinary relative anomaly. Its closed pullback is 1. Choose "
                "compatible reference vectors on representatives of degree-six covered spin "
                "bordism and transport them along covered bordisms in the inverse anomaly theory. "
                "The transport is independent of the bordism because the closed pullback is 1. "
                "Sum the resulting vectors in the original inverse anomaly line over the lift "
                "groupoid with weight 1/|H^0(M;C4 x C8)|."
            ),
            "empty_lift_sum": "0",
            "reference_choice": "The relative theory depends on the trivialization choice.",
            "scope": "Ordinary spin bordisms and the prescribed relative anomaly. Nonsplit orbifold compatibility is open.",
            "references": ["https://arxiv.org/html/1905.05391#S2.SS4",
                           "https://arxiv.org/html/2209.07471"],
        },
    }


def reconstruction_wall_checks(matter, v118):
    """Test the surviving split phase and a conditional diagonal-isotropy trace."""
    split = v118["parity_external_and_split_wall"]["retuned_split_joint_wall"]
    require(matter["split_four_dimensional_zero_modes_preserved"]
            and split["total_split_character"]
            == "(-1)^<a_bar*h_bar*c1(E_c)_bar + p^3*h_bar,[Y]>"
            and split["phase"] == "-1",
            "the split reconstruction and inherited wall test no longer agree")
    normal_keys = ("x3", "x_p1T4")
    signs = (-1, 1, 1, -1)
    normalization = (11, 1)
    for m, sign in enumerate(signs):
        term = localized.phase_polynomial(0, 4, m)
        require(tuple(term[key] for key in normal_keys)
                == tuple(sp.Rational(n*sign, 192) for n in normalization),
                "the V93 order-four pure normal kernel changed")
    signs_sum = 0
    delta = dict.fromkeys(normal_keys, 0)
    for row in matter["replacement_orbits"]:
        q = 2*row["L2_exponent"]
        for line in row["lines"]:
            m, p = line["m"], line["sigma_exponent"]
            signs_sum += p*signs[m]
            undecorated = localized.phase_polynomial(q, 4, m)
            diagonal = localized.phase_polynomial(q, 4, (m+2*p) % 4)
            for key in normal_keys:
                delta[key] += diagonal[key] - undecorated[key]
    require(signs_sum == 3 and tuple(delta.values()) == tuple(
        sp.Rational(-n*signs_sum, 96) for n in normalization
    ), "the conditional diagonal parity diagnostic changed")
    return {
        "basic_split_fermion_character_after_reconstruction": split["total_split_character"],
        "split_witness": split["witness"],
        "split_witness_phase_after_reconstruction": split["phase"],
        "split_eta_argument": (
            "Each removed or added block has empty vertical Dirac kernel. At a positive "
            "vertical mass mu, D_v/mu intertwines the vertical chiralities and commutes "
            "with the geometric rotation and the basic horizontal transitions. For each "
            "horizontal eigenvalue l the projected matrix has diagonal entries l,-l "
            "and both off-diagonal entries mu. Its eigenvalues are paired and the "
            "reduced eta invariant of that block vanishes. The displayed inherited "
            "split wall character therefore survives the reconstruction unchanged."
        ),
        "conditional_AP_diagonal_isotropy": {
            "scope": (
                "At z00, if the background category includes a diagonal AP isotropy with the "
                "same order-four normal action, use the actual replacement m,p labels in "
                "the V93 kernel. Basic split backgrounds use A without a parity insertion."
            ),
            "signed_sum_over_P_odd_lines": signs_sum,
            "change_in_pure_normal_polynomial_coefficients_at_z00": {
                key: str(coefficient) for key, coefficient in delta.items()
            },
            "obstruction_with_fixed_local_response": (
                "The removed whole four-orbits have scalar parity tags and zero summed "
                "pure-normal term. With s(m)=(-1,1,1,-1), the new diagonal shifts "
                "are -(11,1)*sum_{p=1} s(m)/96. Requiring the old diagonal pure-normal "
                "response and keeping all other fields and terms forces this sum to zero. "
                "Reducing mod two forces an even number of inserted odd-parity lines. "
                "The removed odd count is a multiple of four, so the original odd "
                "total 265 stays odd and cannot cancel the ordinary RP7 parity phase."
            ),
        },
    }


def build_report():
    v117, v118, v119, inputs, compact, retune = load_inputs()
    reduction = determinant.build_determinant_reduction(v118, v119)
    product_cover = cover.build_minimal_product_cover(v117, v118, v119)
    extensions = higher.build_higher_extension_tests(v119, v118)
    matter = reconstruction.build_empty_orbit_reconstruction(inputs, compact, retune, v118, reduction)
    kernel_factors = product_cover["cover"]["central_kernel_invariant_factors"]
    report = {
        "version": "V120",
        "schema": "susy_v120_global_cover_and_boundary_v1",
        "parent_core_sha256": PARENT_CORE,
        "determinant_reduction": reduction,
        "minimal_product_cover": product_cover,
        "independent_determinant_cover_check": reduced_cover_crosscheck(reduction),
        "extension_obstructions": extensions,
        "lift_groupoid_and_split_sector": lift_groupoid_and_split_sector(kernel_factors),
        "empty_orbit_reconstruction": matter,
        "reconstructed_wall_checks": reconstruction_wall_checks(matter, v118),
        "terminal_decision": {
            "ordinary_relative_anomaly_vanishes_on_cover": True,
            "displayed_split_relative_anomaly_vanishes_on_cover": True,
            "cover_preserves_original_background_category": False,
            "reconstruction_trivializes_original_ordinary_relative_anomaly": True,
            "reconstruction_trivializes_inherited_basic_split_character": False,
            "same_action_microscopic_parent_accepted": False,
            "arbitrary_nonsplit_equivariant_anomaly_evaluated": False,
            "closed_gates": [],
        },
        "gate_ledger": {f"G{i}": "OPEN" for i in range(1, 9)},
        "artifact_hashes": {
            "generator_sha256": common.file_sha(Path(__file__)),
            "test_sha256": common.file_sha(TEST_PATH),
            "determinant_reduction_sha256": common.file_sha(Path(determinant.__file__)),
            "minimal_product_cover_sha256": common.file_sha(Path(cover.__file__)),
            "higher_extension_tests_sha256": common.file_sha(Path(higher.__file__)),
            "empty_orbit_reconstruction_sha256": common.file_sha(Path(reconstruction.__file__)),
            "localized_kernel_sha256": common.file_sha(Path(localized.__file__)),
        },
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    paragraphs = [
        "# V120 Smooth anomaly cancellation and the remaining wall response",
        "Reconstructing seven massive spectator blocks cancels the ordinary smooth relative anomaly with the original gauge group and light spectrum. The split wall sign survives that reconstruction. A separate global gauge cover cancels both the ordinary relative character and the inherited split character on its liftable backgrounds.",
        "## Determinant reduction and fixed tensor sector",
        "Write `h=c₁(L₂)`, `s=c₁(E_w⊕E_c)`, `d=c₂(E_w⊕E_c)` and `λ=p₁(T)/2`. In the ordinary relative phase, the C4 line has flat differential class `a`. Compare the original gauge bundle to `E_w=L₂⊕1`, `E_c=1³`, `K=1`. This keeps the determinant and both finite lines. The signed index difference on a common spin filling is the integral polynomial",
        "```text\na[(λ+22h²)(s−h)−2(s³−h³)+4sd]+a²[6(s²−h²)−8d]−8a³(s−h)\n```",
        "On a closed spin seven-manifold `λ mod 2 = w₄ = v₄ = 0`. Factoring out one flat `a`, the remaining integral boundary class is divisible by four using `s=h+2c₁(K⁻¹)`. The differential cup vanishes, so the relative fermion phase depends only on the spin structure, determinant and two finite lines. For the inherited even-U tensors, the first source shift vanishes as a differential class. The second has order at most two and multiplies a source with even integral characteristic, so the relative tensor phase is identically one in the fixed ordinary convention. [Differential K-theory index](https://arxiv.org/abs/0907.3508) · [Ordinary WCS](https://arxiv.org/abs/1808.01334)",
        "## Reconstruction with the original gauge group",
        "Replace seven empty translation orbits by quartets of antiperiodic lines. Each quartet carries the same connected charge as the orbit it replaces and has independent finite tags. The literal flavor matrices satisfy the space-group and SMW relations. The model keeps its eleven selected constant modes and all unrefined cyclic traces at the four geometric fixed strata. The H267 parity-odd count changes from 265 to 240 and the translation spectra of the replaced massive blocks change.",
        "The verifier reconstructs the signed vector and hyper weights and recovers the old determinant-reference index before changing the spectator tags. With the new tags all five pure finite residues vanish. For the determinant-dependent remainder use the variables `x=ρ−1`, `y=σ−1` and `z=L₂−1` in K-theory. Powers of total degree five and higher give zero eight-form APS density. The coefficient vector of the remaining mixed terms lies in the integer lattice generated by the flat line relations and simultaneous charge conjugation. The determinant reduction extends this result to every gauge bundle in the original ordinary smooth category.",
        "## The wall phase after reconstruction",
        "Both the removed and the added massive blocks have empty vertical Dirac kernels. The positive mass eigenspaces pair the two vertical chiralities in the split projected Dirac operator. Their relative eta contribution vanishes, so the light-sector wall character survives. With primitive parity on RP³ and determinant degree one on S² the split phase on RP³×S² is −1.",
        "If the microscopic background category also allows diagonal AP isotropy, the z00 pure-normal coefficients shift by −11/32 for `x³` and −1/32 for `x p₁(T₄)`, with x here the normal first Chern class. More generally, a complete-quartet reconstruction that preserves the original diagonal AP local response with all other fields and counterterms fixed leaves an odd parity census. The original ordinary RP⁷ anomaly then survives. Basic split backgrounds have no such finite insertion in the vertical isotropy. [Orbifold local anomaly formula](https://arxiv.org/abs/hep-th/0612212)",
        "## A minimal product cover",
        "Require `Z⁴=L₂` for the baseline determinant and replace locked parity by `C16→C2`. Keep the retuned `C4_D_R`. The connected determinant cover has kernel C4 because the determinant winding on the connected group is primitive. The total central kernel is `C4×C8`. Pullback keeps the local gauge algebra, representations and written couplings. The permitted global bundles change.",
        "The smooth proof uses a spin filling that carries the determinant root and both finite lines extended as continuous lines. After removing the vanishing pure V117 `D_R` term, three times the residual APS polynomial is integral on this filling. On the boundary its monomials with the original `C4_D_R` line have coefficients divisible by four. The others contain the extended parity line and have coefficients divisible by sixteen. The flat cup rule kills these terms. The relative index is two-primary, as follows from the finite line relations and the filtration of K-theory on a seven-complex. Multiplication by three is therefore injective on its image. The same cancellation follows independently from the determinant-only polynomial.",
        "Both split wall terms contain `h mod 2` and vanish on the cover. In the independent product-cover class the ordinary circle witness on `S¹×CP³` forces the determinant root degree to be divisible by four. The pure parity witnesses on scalar lens spaces exclude C2, C4 and C8 parity covers. This establishes minimality within the stated product class on the whole ordinary relative background category.",
        "## Original backgrounds and the finite sector",
        "An original bundle lifts exactly when `h mod 4` and the parity connecting class in `H²(M;C8)` vanish. The source-free Wall example fails the first condition. The pure parity example on RP⁷ fails the second. Finite extensions that are isomorphisms on the connected component preserve the Wall witness. A single-stage Postnikov extension over unchanged parity also leaves a lens witness of exponent ±1/4.",
        "The lift groupoid on a fixed background has an `H¹(M;C4×C8)` torsor of classes and `H⁰(M;C4×C8)` automorphisms when nonempty. Choose compatible inverse-anomaly reference vectors on representatives of covered six-dimensional spin bordism classes and transport along covered bordisms. The vanishing closed pullback makes the transport well-defined. The finite sum of these vectors weighted by inverse automorphism counts gives a relative ordinary spin theory. Its term vanishes on backgrounds without lifts and depends on the trivialization choice. [Kobayashi, Ohmori and Tachikawa, §2.4](https://arxiv.org/html/1905.05391#S2.SS4) · [Finite homotopy integration](https://arxiv.org/html/2209.07471)",
        "On the split wall choose a root cochain `ell` with `δell=r₄(h)`. Let `Λ₃=ā∪c̄+p³` with `c=c₁(E_c)`. Then `δ(ell̄∪Λ₃)=h̄∪Λ₃`, giving the four-dimensional relative weight `(−1)^∫ell̄∪Λ₃`. On T⁴ with `h=p=0`, place the D_R holonomy on the first circle and the color determinant flux on the second and third circles. Shifting the root lift on the fourth circle reverses the weight, giving a zero weighted sum. The trivial T⁴ weighted count is `32³` in groupoid normalization.",
        "The reconstructed theory needs a wall response compatible with its changed finite stabilizer data. The cover supplies a second route if the changed global bundle sectors are acceptable. Both routes still need a microscopic orbifold action with a tensor and defect gluing law over nonsplit backgrounds. G1–G8 remain open.",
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
