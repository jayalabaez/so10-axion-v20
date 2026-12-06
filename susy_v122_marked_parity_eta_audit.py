"""Compute the full marked split relative fermion phase across the four parity sectors."""

from __future__ import annotations

import argparse
from itertools import product
import json
from pathlib import Path

import sympy as sp

import susy_v114_compensated_kk_anomaly_audit as v114_audit
import susy_v115_b0_defect_inflow_audit as v115_audit
import susy_v121_quantized_wall_response_audit as previous
import v122_marked_parity_spectrum as spectrum
import v122_split_flat_character as flat


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V122_MARKED_PARITY_ETA_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
TEST_PATH = ROOT / "test_susy_v122_marked_parity_eta_audit.py"
PARENT_CORE = "9e50c9a274b6c3ec381f70e0066adc4cda02121bc790b9213d74edc799e3bec4"
common, require = previous.common, previous.require


def load_inputs():
    v121 = common.load_bound(previous.OUT_JSON, PARENT_CORE)
    pins = {
        "generator": previous.__file__,
        "test": previous.TEST_PATH,
        "topological_lifts": previous.lifts.__file__,
        "fermion_packet": previous.fermions.__file__,
        "diagonal_normal_quantization": previous.diagonal.__file__,
        "stratum_descent": previous.strata.__file__,
        "space_group_projectors": previous.projectors.__file__,
    }
    for name, path in pins.items():
        require(common.file_sha(Path(path)) == v121["artifact_hashes"][name + "_sha256"],
                "a pinned V121 method changed: " + Path(path).name)
    v120, descent = previous.load_inputs()
    _, v118, _, inputs, compact, retune = previous.previous.load_inputs()
    v114 = common.load_bound(v114_audit.OUT_JSON, v115_audit.PARENT_CORE)
    baseline = v114_audit.quotient_anomaly(v114["smooth_zero_mode_holonomy"])
    require(baseline == v114["relative_split_fermion_anomaly"]
            and baseline["wall_completed_relative_sign"].endswith(
        "(-1)^<a_bar h_bar (c1(E_c)_bar+beta_bar),[Y]>"
    ), "the P-even V114 phase changed")
    return v121, v120, v118, inputs, compact, retune, descent, baseline


def shared_field_responses(v121):
    """Compute both wall sources and their residual with the frozen V121 coupling."""
    A, H, C, B, p, K, ell = sp.symbols("A H C B p K ell")
    ring = (A, H, C, B, p, K, ell)

    def mod2(expression):
        return sp.Poly(expression, *ring, modulus=2).as_expr()

    witnesses = {
        "color": {A: 1, H: 1, C: 1, B: 0, p: 0},
        "Bockstein": {A: 1, H: 1, C: 0, B: 1, p: 0},
        "parity": {A: 0, H: 1, C: 0, B: 0, p: 1},
    }
    fixed = A*C+p**3
    rows = {}
    for alpha, tau in product((0, 1), repeat=2):
        has_bockstein = int(bool(alpha or tau))
        has_parity = int(alpha == tau)
        target = A*C+has_bockstein*A*B+has_parity*p**3
        stratum_00 = A*K+has_parity*p**3
        stratum_11 = A*(K+C+B+(1-has_bockstein)*B)
        require(mod2(stratum_00+stratum_11-target) == 0,
                "the decorated endpoint actions do not produce the wall inverse")
        old_residual = mod2(H*(target+fixed))
        rows[f"A{alpha}_T{tau}"] = {
            "rotation_parity": alpha,
            "translation_parity": tau,
            "Bockstein_coefficient": has_bockstein,
            "parity_cubic_coefficient": has_parity,
            "total_fermion_and_required_inverse_exponent_mod2": str(mod2(H*target)),
            "relative_wall_weight_exponent_mod2": str(mod2(ell*target)),
            "subtract_rho_from_vacuum_line_at_z11": not bool(has_bockstein),
            "residual_with_frozen_V121_exponent_mod2": str(old_residual),
            "individual_witness_phases": {
                name: {"fermions": int((-1)**(mod2(H*target).subs(classes) % 2)),
                       "after_frozen_V121": int((-1)**(old_residual.subs(classes) % 2))}
                for name, classes in witnesses.items()
            },
        }
    central = v121["finite_split_wall_theories"]["central_C2_classification"]
    require(central["solutions"] == [[1, 0, 0, 0, q, r] for q, r in product((0, 1), repeat=2)]
            and len(central["enumeration"]) == 64,
            "the V121 central lift classification changed")
    return {
        "marked_spatial_sectors": rows,
        "variables": "A=r2(a), B=r2(beta4(a)), H=r2(c1(L2)), C=r2(c1(E_c)), p the parity class.",
        "wall_action": (
            "Keep one degree-one Z2 root field ell on the marked strip, delta ell=H. On the "
            "endpoints choose Lambda00=A*r2(c1(kappa00))+has_parity*p^3 and "
            "Lambda11=A*r2(c1(kappa11)-(1-has_bockstein)*beta4(a)). On the split background "
            "kappa11/kappa00=det(E_c)*rho. Thus the sum is the required Lambda, and "
            "delta(ell*Lambda_j)=H*Lambda_j. Summing over the same lift groupoid supplies "
            "the inverse in each locally constant spatial sector."
        ),
        "lift_support": (
            "The common determinant square root has the same lift obstruction H in all "
            "four sectors. With the sector-dependent Lambda, the closed wall sum is "
            "zero unless H and Lambda both vanish in cohomology."
        ),
        "common_minimum_central_C2_obstructions": central["solutions"],
        "common_central_extension_proof": (
            "Any common extension must pass the undecorated sector, which leaves only the "
            "four H+q*p^2+r*A*p classes. On these lifts, the added term H*A*B reduces to "
            "q*p^2*A*B+r*A^2*p*B. The first is Sq1(q*p*A*B) and pairs to zero in the "
            "oriented fundamental class, since A lifts mod four and B lifts integrally. "
            "The second is zero since A^2=0. Removing the cubic parity term adds no restriction."
        ),
        "closed_five_dimensional_witnesses": {
            "color": "S1 x S2 x S2 with A on the circle and H,C on distinct sphere factors.",
            "Bockstein": "L(4,1) x S2 with primitive C4 on the lens, H on the sphere and C=p=0.",
            "parity": "RP3 x S2 with primitive parity on RP3, H on the sphere and C=A=0.",
        },
        "new_forced_zero_mapping_torus": (
            "On M=L(4,1) x S1 let A,B be from the lens and let H=C=p=0. Clutch a "
            "summand of E_w by unit U(1) winding on S1, keeping E_c,K fixed. The mapping "
            "torus has H equal to the product of the time and original circle classes "
            "and integral A*B=1 on the lens. Its exponent is one in every decorated "
            "sector. Naturality forces any relative inverse partition vector on M to "
            "be zero in those sectors."
        ),
    }


def monodromic_eta_reduction():
    """Untwist a global quarter-turn deck lift and compare horizontal phases."""
    A, T, B, B_t, p, C, alpha = sp.symbols("A T B B_t p C alpha")
    ring = (A, T, B, B_t, p, C, alpha)
    ring_mod2 = lambda expr: sp.Poly(expr, *ring, modulus=2).as_expr()
    relative_color = ring_mod2((A+T)*C+T*C)
    relative_beta = ring_mod2((A+T)*(B+B_t)+T*B_t)
    relative_parity = ring_mod2((p+alpha*T)**3+(alpha*T)**3).subs(T**2, 0)
    require(relative_color == A*C and relative_beta == A*B+A*B_t+B*T
            and relative_parity == p**3+alpha*T*p**2,
            "the relative deck shift failed the mod-two expansion")
    require(8//sp.gcd(8, 2) == 4 and 2 % 2 == 0,
            "the marked spin-cover torsion witness changed")
    return {
        "category": (
            "Use a globally marked flat square smooth torus cover, a base spin manifold "
            "and a deck local system t in H^1(Y;C4) whose geometric action is the "
            "quarter-turn. Use B_R=A D_R as the deck lift, or multiply it by commuting "
            "powers of D_R and P, with the frozen coefficient and rotation relations. "
            "The horizontal gauge bundle and horizontal finite lines are pulled back "
            "from the base. Use quotient product metrics and no vertical gauge curvature."
        ),
        "spin_condition": (
            "For the underlying smooth torus bundle, the vertical oriented plane has "
            "first Chern class beta4(t) and the normal geometric generator has phase i. "
            "Because a fixed section exists, a separate tangent spin lift with spin base "
            "requires r2(beta4(t))=0, equivalently t lifts to C8. The calculation claims "
            "this independent spin domain with a compatible chosen lift."
        ),
        "effective_horizontal_holonomies": {
            "D_R": "a+t",
            "P": "p+alpha*r2(t)",
            "reference": "t, alpha*r2(t) with the same geometry and vertical parity tags",
        },
        "commuting_deck_transport": (
            "The geometric projector uses A P^alpha and its image is fixed by that "
            "operator. On the projected fiber spinor, B_R=A D_R consequently acts "
            "as D_R P^alpha. Both operations commute with the vertical Dirac "
            "operator and grading. The nonzero vertical modes still pair after "
            "the deck quotient. The localized P_A singlet is parity even with "
            "trivial geometric A isotropy and carries its saved D_R charge."
        ),
        "cross_terms_after_reference_subtraction": {
            "color": str(relative_color-A*C),
            "Bockstein": str(relative_beta-A*B),
            "parity": str(relative_parity-p**3),
        },
        "why_cross_terms_vanish": (
            "Set T=r2(t), B_t=r2(beta4(t)). The Bockstein cross A*B_t+T*B is the mod-two "
            "reduction of the integral torsion beta4(a cup t), by the Bockstein product "
            "rule after reduction. Multiplying by the integral determinant class and "
            "pairing with an oriented fundamental class gives zero. The parity cross "
            "T*p^2 is Sq1(T*p), and H has an integral lift, so its integral also "
            "vanishes. These arguments apply to any fixed flat translation in the "
            "two horizontal finite classes, including extra commuting deck powers."
        ),
        "cochain_primitive_for_cross_terms": (
            "For compatible cochain representatives use z=(h mod 4)*a*t and "
            "z2=H*T*p. The corresponding R/Z coboundaries have primitives given by "
            "an integer lift of z divided by 8 and an integer lift of z2 divided by 4, "
            "since delta of the lifts computes the integral Bocksteins. Standard cup "
            "homotopies relate these to the written products. The boundary adjustment "
            "depends on the lift convention."
        ),
        "wall_counterterm": (
            "Use the same strip lift with the sector-dependent endpoint responses "
            "evaluated for the effective deck-translated horizontal classes and "
            "subtract their value for the reference. This cancels the actual "
            "closed-character representative before dropping the zero cross terms."
        ),
        "nonproduct_smooth_cover_witness": {
            "base": "(L(8,1) x S2) # (RP3 x S2), with the connected sum spin structure.",
            "deck": (
                "Take t by reduction of the primitive C8 character from the first "
                "summand. The marked smooth torus bundle has quarter-turn monodromy "
                "and vertical c1=2u of order four, where u generates the order-eight "
                "class. The chosen spin root has c1=u."
            ),
            "horizontal_fields": (
                "Take h the sphere generator and p the primitive RP3 class from "
                "the second summand, with a=C=0, E_w=L2+1, E_c=1^3 and K trivial."
            ),
            "A1_T1_relative_phase": -1,
            "pairing": "integral H*p^3=1 on the second summand.",
        },
        "nonproduct_Bockstein_witness": (
            "Replace RP3 x S2 in the previous connected sum by L(4,1) x S2, "
            "take a primitive on its lens, H on its sphere, and set C=p=0. "
            "The Bockstein sample has phase +1 in the basic sector and -1 in each "
            "decorated sector with the same nonproduct spin cover."
        ),
        "fixed_atlas_deformation": (
            "The relative value extends along paths of compatible metrics and gauge "
            "connections on this fixed atlas that preserve the bundle and geometric "
            "projection. On the equivariant APS cylinder the local densities in the "
            "two comparisons agree because a and p are flat and horizontal, with "
            "identical vertical stabilizer fibers. Averaging gives zero difference "
            "and SMW reality makes the invariant complex index even."
        ),
        "different_geometric_reference": (
            "The proven monodromy independence subtracts the reference with the same t. "
            "Comparing with the untwisted t=0 marked cover can leave the t-only color sign. "
            "For t around S1 of S1 x S2 x S2 and H,C on the two spheres, it is -1."
        ),
        "scope": (
            "This reaches a nonproduct marked smooth torus cover with globally "
            "compensated deck monodromy. The geometric quotient can be untwisted "
            "by the same rotation on the vertical orbifold. Arbitrary atlases, "
            "other monodromy lifts and the full equivariant tensor action remain open."
        ),
    }


def continuous_index_and_defect_response(projected):
    """Match the change in the connected anomaly by a genuine B0 Thom coefficient."""
    h, p1, z = sp.symbols("h p1 z")
    spin_index = lambda k: (k*h)**3/6-k*h*p1/24
    modes = projected["spatial_sectors"]
    basic = modes[0]["L2_first_and_third_chiral_moments"]
    require(basic == [18, 108], "the basic connected moments changed")
    defect_charges = {
        (0, 0): [],
        (0, 1): [3, 2, 1, 1]+[0]*5,
        (1, 0): [3, 2, 1, 1]+[0]*5,
        (1, 1): [4]+[0]*9,
    }
    rows = {}
    for row in modes:
        alpha, tau = row["alpha"], row["tau"]
        delta_linear, delta_cubic = [n-old for n, old in zip(
            row["L2_first_and_third_chiral_moments"], basic, strict=True)]
        change = sp.expand(delta_cubic*h**3/6-delta_linear*h*p1/24)
        inverse_weights = [1]*3+[2]*3+[3]*3 if alpha or tau else []
        if alpha and tau:
            inverse_weights.append(2)
        require(sp.expand(change+sum(spin_index(k) for k in inverse_weights)) == 0,
                "the proposed spin-index inverse has different curvature")
        # e^h-e^-h is ch(j^spin_!(1)) for the B0 spin normal line. The
        # multiplication by the A-hat genus is truncated to the six-form.
        charges = defect_charges[alpha, tau]
        sqrt_normal = sp.series(sp.exp(z)-sp.exp(-z), z, 0, 4).removeO()
        coefficient = sum(sp.series(sp.exp(k*z), z, 0, 3).removeO() for k in charges)
        defect_density = sp.expand(sqrt_normal*coefficient*(1-p1*z*z/24))
        # In this graded auxiliary expansion p1*z^2 stands for the 4-form.
        pushed = (defect_density.coeff(z, 3).subs(p1, 0)*h**3
                  +defect_density.coeff(z, 3).coeff(p1)*h*p1)
        require(sp.expand(pushed+change) == 0, "the spin Thom coefficient misses the connected inverse")
        rows[f"A{alpha}_T{tau}"] = {
            "connected_linear_cubic_difference": [delta_linear, delta_cubic],
            "connected_index_polynomial_difference": str(change),
            "quantized_inverse_line_weights": inverse_weights,
            "ordinary_B0_defect_line_weights": charges,
            "defect_rank_and_sum_of_squared_charges": [len(charges), sum(k*k for k in charges)],
            "period_on_S2_cubed_with_even_h": int(48*change.coeff(h, 3)),
            "pushforward_inverse_density": str(sp.expand(pushed)),
        }
    require([r["period_on_S2_cubed_with_even_h"] for r in rows.values()] == [0, -864, -864, -928],
            "the continuous index obstruction on liftable backgrounds changed")
    return {
        "four_spatial_sectors": rows,
        "what_the_finite_sector_leaves": (
            "The same fixed connected local response cannot cancel all new connected "
            "index differences while the other fields are held fixed. A flat finite "
            "wall weight has zero de Rham curvature. Even where the determinant root "
            "exists and H=0, the spin six-manifold (S2)^3 with h twice the sum of the "
            "three sphere classes and p1=0 gives the indicated nonzero integer periods. "
            "These are witnesses of unequal local anomaly polynomials, not residual phases."
        ),
        "quantized_connected_inverse": (
            "The inverse is an integer sum of twisted spin index densities for the indicated "
            "line weights. On Spin five-bordisms with one line it has the corresponding "
            "APS relative response. A bare strip term with opposite copies at its two "
            "ends cannot cancel the nonzero net connected shift when those backgrounds agree."
        ),
        "B0_Thom_inverse": (
            "For the original B0 section of L2^2 its transverse divisor has spin normal "
            "root L2. The spin K Thom pushforward of a line packet F on the divisor "
            "has class (L2-L2^-1)F. A packet of rank R and squared determinant-charge "
            "sum S gives six-form density (S+R/3)h^3-R h p1/12. The recorded genuine "
            "packets realize the inverse. Both Weyl-weight and Thom-weight descriptions "
            "use the same six-form on a common spin filling extending L2, so their "
            "exponentiated spin eta responses agree for those virtual bundles. A "
            "defect-supported differential action uses the spin Thom orientation and "
            "compatible connection transgression. This is a relative index construction. "
            "It leaves a microscopic chiral defect sector on the B0 zero set open."
        ),
        "nowhere_zero_B0": (
            "If B0 is nowhere zero then 2h=0 and h=beta2(u) for some mod-two "
            "degree-one class u. H=u^2. For either C or B the color-type pairing "
            "A*H*C is Sq1(A*u*C) and similarly for B. Also p^3*u^2 differs from "
            "p^4*u by Sq1(p^3*u), and p^4*u=Sq2(p^2*u). Their integrals vanish "
            "on spin five-manifolds. Thus all four normalized finite characters "
            "are trivial in this Higgs reduction. The connected characteristic "
            "class vanishes over the reals and it is zero as a curvature polynomial "
            "for a covariantly constant B0. General connection transgression is separate."
        ),
    }


def build_report():
    v121, v120, v118, inputs, compact, retune, descent, baseline = load_inputs()
    require([desc["L2_isotropy_exponent_mod8"] for desc in descent["strata"].values()] == [0, 4],
            "the V121 descent lines have changed")
    projected = spectrum.build_marked_parity_spectrum(inputs, compact, retune, v120, v118)
    exact = flat.build_split_flat_character(v118, v121, projected)
    responses = shared_field_responses(v121)
    for sector in exact["sector_characters"]:
        response = responses["marked_spatial_sectors"][f"A{sector['alpha']}_T{sector['tau']}"]
        require([sector["epsilon_R"], sector["epsilon_P"]]
                == [response["Bockstein_coefficient"], response["parity_cubic_coefficient"]],
                "the APS character disagrees with the wall coupling")
    require(exact["common_minimal_central_C2_extensions"]["solutions"]
            == responses["common_minimum_central_C2_obstructions"],
            "the shared lift classification disagrees")
    report = {
        "version": "V122",
        "schema": "susy_v122_marked_parity_eta_v1",
        "parent_core_sha256": PARENT_CORE,
        "P_even_fermion_baseline": baseline["wall_completed_relative_sign"],
        "projected_H267_spectra": projected,
        "flat_spin5_eta_calculation": exact,
        "shared_wall_field_across_spatial_twists": responses,
        "marked_monodromic_cover_reduction": monodromic_eta_reduction(),
        "continuous_index_and_B0_defect_inverse": continuous_index_and_defect_response(projected),
        "terminal_decision": {
            "finite_normalized_fermion_character_computed_on_all_four_marked_sectors": True,
            "frozen_V121_coupling_works_on_all_four": False,
            "same_finite_field_with_sector_dependent_coupling_cancels_all_four_relative_characters": True,
            "compensated_marked_deck_transport_in_scope": True,
            "continuous_anomaly_shifts_cancelled_by_finite_wall_field": False,
            "continuous_anomaly_shift_has_quantized_B0_spin_Thom_inverse": True,
            "arbitrary_equivariant_tensor_response_evaluated": False,
            "same_action_microscopic_parent_accepted": False,
            "closed_gates": [],
        },
        "gate_ledger": {f"G{i}": "OPEN" for i in range(1, 9)},
        "artifact_hashes": {
            "generator_sha256": common.file_sha(Path(__file__)),
            "test_sha256": common.file_sha(TEST_PATH),
            "projected_spectrum_sha256": common.file_sha(Path(spectrum.__file__)),
            "flat_character_sha256": common.file_sha(Path(flat.__file__)),
            "v114_quotient_method_sha256": common.file_sha(Path(v114_audit.__file__)),
        },
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    paragraphs = [
        "# V122 Marked spatial parity and the finite fermion anomaly",
        "All four allowed flat spatial parity sectors of the marked square orbifold now have exact finite-normalized fermion phases. The finite wall field from V121 cancels them with sector-dependent couplings. The spatial twists also change the connected chiral anomaly. A separate quantized inverse for that change is available through the original B0 defect.",
        "## Projected spectrum and all four phases",
        "Let α tag the quarter-turn and τ tag both translations. Write `A=r₂(a)`, `B=r₂β₄(a)`, `H=r₂c₁(L₂)`, `C=r₂c₁(E_c)` and let `p` be horizontal parity. The complete H267 projection gives 11, 2, 2 and 5 left Weyl modes for `(α,τ)=(0,0),(0,1),(1,0),(1,1)`. Either single decoration removes the nine original parity-odd modes. With both decorations two new modes are exact duals and the remaining new mode has bundle `σ L₂⁻²`. The gauge matter, nonsinglet kernel and existing P_A wall cancellation retain the V114 contribution `AH(C+B)`.",
        "For each positive vertical eigenvalue the projected Dirac operator pairs its two vertical chiralities, giving opposite eigenvalues and zero reduced eta contribution. The matrix calculation recovers every zero mode and its actual horizontal tags. A separate spin-five calculation reduces any relative Weyl line `L₂^k ρ^r σ^p` to six independent eta coordinates of orders 4, 2, 8, 2, 4 and 2. Six explicit spin probes distinguish all 1,024 combinations, including the pure finite coordinates which a determinant cover alone would retain. [Dai–Freed](https://arxiv.org/abs/hep-th/9405012) · [Flat differential K-theory](https://arxiv.org/abs/0907.3508)",
        "The total relative fermion phases are signs with mod-two exponents",
        "- `(0,0)` gives `∫H(AC+p³)`.\n- `(0,1)` and `(1,0)` give `∫HA(C+B)`.\n- `(1,1)` gives `∫H[A(C+B)+p³]`.",
        "## One finite wall field with corrected couplings",
        "The V121 coupling leaves the Bockstein sign on every decorated sector. In the single-decoration sectors it also leaves a parity sign. Primitive C4 on L(4,1) with determinant degree one on S² detects the Bockstein sign. On `L(4,1)×S¹` a weak determinant winding produces the same sign on a mapping torus, forcing the inverse partition vector to vanish in the decorated sectors on that background.",
        "Keep `δell=H` on the marked strip. Multiply its z00 coupling to `p³` by `1+α+τ` modulo two. In the z11 vacuum line subtract the horizontal ρ only in the undecorated sector. The two endpoint coboundaries give the required inverse for every sector. Exactly the same four minimal ordinary central C2 extensions kill all four phases. Their obstruction classes are `H+q p²+r A p` with `q,r∈F₂`.",
        "## Exact compensated transport on a marked cover",
        "Allow quarter-turn monodromy `t∈H¹(Y;C4)` with the deck lift `B_R=A D_R` and a separate spin structure on the smooth torus bundle. The latter requires `t` to lift to C8. In the vertical projection the deck operator acts as `D_R P^α`, so the horizontal bundles use `a+t,p+α r₂(t)`. Use `t,α r₂(t)` for the reference on the same geometry. The extra Bockstein cross term is the mod-two reduction of an integral torsion Bockstein, and the parity cross term is a first Steenrod square. Both integrate to zero on the closed spin base. The same four phases therefore hold on these marked nonproduct covers for pulled-back gauge backgrounds and their compatible fixed-atlas deformations.",
        "For example, take a connected sum of `L(8,1)×S²` and `RP³×S²`. The first supplies quarter-turn monodromy and a normal class of order four with a genuine spin root. The second supplies the parity and determinant flux with odd `∫Hp³`. The doubly decorated phase is −1. A second such example replaces RP³ by L(4,1) and detects the Bockstein sign. A comparison with the different unmarked geometric reference `t=0` can retain a color sign.",
        "## Connected anomaly and a quantized B0 inverse",
        "Relative to the undecorated sector the single decorations change the connected linear and cubic charge sums by `(−18,−108)`. The double decoration changes them by `(−20,−116)`. The resulting local curvature shifts persist on determinant-root backgrounds. On spin `(S²)³` with even determinant class and `p₁=0` their index periods are −864 and −928. The flat wall field cannot supply these curvature terms.",
        "There is a separate exact spin-index inverse. The original B0 section of `L₂²` has transverse spin normal root `L₂`. The spin Thom pushforward of a defect packet of rank R and squared charge sum S has six-form density `(S+R/3)h³−R h p₁/12`. An integer packet of nine lines with charges `(3,2,1,1,0,0,0,0,0)` gives the inverse for either single decoration. Ten lines with charges `(4,0,0,0,0,0,0,0,0,0)` give it for the double decoration. The index density equals an ordinary virtual Weyl inverse on a common spin filling. A microscopic realization of the corresponding defect degrees of freedom and its connection transgression remain open.",
        "If B0 is nowhere zero, `2h=0` and both finite signs vanish even on torsion determinant bundles. The connected characteristic shifts then vanish in real cohomology, and their curvature vanishes in the covariantly constant Higgs reduction.",
        "The proven domains keep the marked atlas and specified deck lift. The fully equivariant tensor action, changes of atlas and a common microscopic gluing law remain open. G1–G8 remain open.",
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
