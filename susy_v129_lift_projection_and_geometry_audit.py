"""Test inherited gauge projections and construct marked wall responses."""

import argparse
from fractions import Fraction
import json
from pathlib import Path

import susy_v114_compensated_kk_anomaly_audit as v114_audit
import susy_v122_marked_parity_eta_audit as v122_audit
import susy_v123_conditional_wall_completion_audit as v123_audit
import susy_v124_normal_holonomy_audit as v124_audit
import susy_v125_bulk_phase_and_wall_descent_audit as v125_audit
import susy_v126_defect_line_gluing_audit as v126_audit
import susy_v127_tensor_and_wall_mass_audit as v127_audit
import susy_v128_compact_defect_operator_audit as previous
import v129_determinant_root_charge as root_charge
import v129_geometric_normal_reference as geometric
import v129_higgsed_gauge_sign as gauge
import v129_quantized_normal_repair as quantized
import v129_relative_sign_projection as projection


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V129_LIFT_PROJECTION_AND_GEOMETRY_AUDIT"
OUT_JSON, OUT_MD = ROOT / (STEM+".json"), ROOT / (STEM+".md")
PARENT_CORE = "ebf895aaf6fa7f9f0da634ce6400e89f3c941a3019feae6e053a8a4a0ce68517"
common, require = previous.common, previous.require


def load_parents():
    v128 = common.load_bound(previous.OUT_JSON, PARENT_CORE)
    for name, check in v128["artifact_hashes"].items():
        require(common.file_sha(ROOT/name) == check, "a pinned V128 source changed: "+name)
    require(previous.render_markdown(v128) == previous.OUT_MD.read_text(encoding="utf-8"),
            "the V128 report differs from its certificate")
    v127 = common.load_bound(v127_audit.OUT_JSON, v128["parent_core_sha256"])
    v126 = common.load_bound(v126_audit.OUT_JSON, v128["V126_core_sha256"])
    pinned = v126["bound_ancestor_cores"]
    return (common.load_bound(v122_audit.OUT_JSON, pinned["V122"]),
            common.load_bound(v123_audit.OUT_JSON, pinned["V123"]),
            common.load_bound(v124_audit.OUT_JSON, pinned["V124"]), v126, v127, v128)


def lens_spectators(v126, integral):
    v125 = common.load_bound(v125_audit.OUT_JSON, v126["bound_ancestor_cores"]["V125"])
    benchmark = v125["round_product_benchmark"]
    v114 = common.load_bound(v114_audit.OUT_JSON, benchmark["parent_V114_core"])
    weights = v114["smooth_zero_mode_holonomy"]["charged_bulk_fields"]
    indices = benchmark["sphere_indices_on_unit_determinant_flux"]
    # L=O(1), E_w=L+1, E_c trivial, and no additional horizontal gauge
    # holonomy. Adding 4 to an even lens charge never changes q²/16 mod 1.
    rows = {name: (indices[name], row["D_R_Weyl_charge_mod4_signed"]) for name,row in weights.items()}
    partner = v114["existing_wall_mass_cancellation"]["P_A_line"]
    require(partner["geometric_A_isotropy"] == 1 and partner["representation"].startswith("L_2^3"),
            "the z00 mass partner changed")
    rows["P_A"] = (3, partner["D_R_charge"])
    turns = {name: Fraction(k*r*r, 4) % 1 for name,(k,r) in rows.items()}
    require((turns["A0"]+turns["P_A"]) % 1 == 0 and sum(turns.values()) % 1 == 0,
            "spectators have an unexpected lens deck phase")
    probe = integral["normal_reference_lens8_times_sphere"]
    for row in probe["sectors"].values():
        require(Fraction(row["H267_plus_active_packets_turns"]) % 1 == 0,
                "the projected matter no longer permits the unit-reference normalization on the deck test")
    return {
        "V114_core": v114["core_sha256"], "V125_core": v125["core_sha256"],
        "fixed_gauge_background": "L has degree one on S², E_w=L+1, E_c=1³; all pulled from the sphere",
        "named_fermions_deck_changes_mod_one": {k:str(v) for k,v in turns.items()},
        "sum_mod_one": str(sum(turns.values()) % 1),
        "V121_closed_finite_character": "1: color class C=0 and r2(t)²=0 since t is C4-valued",
        "scope": "change from zero effective finite holonomy on the given projected spectrum; gauge-neutral adjoint pairs carry no net determinant index; absolute six-dimensional tensor and fixed-point phases uncomputed",
    }


def build_report():
    v122, v123, v124, v126, v127, v128 = load_parents()
    charges = root_charge.build_determinant_root_charge(v123, v127)
    symmetry = gauge.build_higgsed_gauge_sign()
    projected = projection.build_relative_sign_projection(v128, v127, v126)
    transport = geometric.build_geometric_reference(v123, v124, v126)
    integral = quantized.build_quantized_normal_repair(v123, v124, v126, v122)
    for label, row in symmetry["four_sectors"].items():
        target = transport["sector_tests"][label]["z11_activated"]
        require(row["wall_Hlambda3_bit"] == target == projected["closed_character"]["activation_bits"][label],
                "the three evaluations disagree on the targeted sign")
        require(row["combined_Hlambda3_bit"] == 1, "the bulk-plus-wall test changed")
    for site, alternative in integral["sites"].items():
        baseline = transport["point_formulas"][site]["absolute_root_sign_change_coefficients_g_L_g_M_mod4"]
        a, _ = alternative["chosen_coefficients"]
        corrected = [(baseline[0]+2*a) % 4, baseline[1]]
        require(corrected == alternative["residual_gL_gM_at_fixed_tangent_spin"]
                and corrected[0] == 0, "the two computations of the residual sign disagree")
    require(projected["normalized_endpoint"]["bordism"]["relative_spin_bordism_degree_four"] == "0"
            and charges["actual_packets"]["z11"]["tagged_pair_at_j_one"]["required_inverse_level_in_r"] == 14,
            "the projection trivialization or cover counterterm changed")
    modules = (root_charge, geometric, gauge, quantized, projection)
    files = [Path(mod.__file__) for mod in modules]
    files += [ROOT / ("test_"+path.name) for path in files]
    files += [Path(__file__), ROOT / "test_susy_v129_lift_projection_and_geometry_audit.py"]
    report = {
        "version": "V129", "schema": "susy_v129_lift_projection_and_geometry_v1",
        "parent_core_sha256": PARENT_CORE,
        "bound_ancestor_cores": {s["version"]: s["core_sha256"] for s in (v122,v123,v124,v126,v127,v128)},
        "original_gauge_action": symmetry, "existing_root_or_charge_retune": charges,
        "independent_relative_gauging": projected, "normal_connection_geometry": transport,
        "combined_spin_refinement": integral,
        "remaining_projected_lens_modes": lens_spectators(v126, integral),
        "terminal_decision": {
            "old_determinant_root_projects_selected_pair_with_unchanged_charges": False,
            "uniform_original_sign_reproduces_sector_dependent_probe_on_bulk_and_packets": False,
            "independent_C2_with_relative_inflow_restores_marked_amplitude_equality": True,
            "geometrically_normalized_single_copy_curvature_transport_on_smooth_marked_family": True,
            "corrected_periods_integral_for_one_copy_with_combined_spin_data": True,
            "absolute_microscopic_regulator_or_stabilizer_changing_interfaces_established": False,
            "closed_gates": [],
        },
        "gate_ledger": v128["gate_ledger"], "artifact_hashes": {p.name:common.file_sha(p) for p in files},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    return f"""# V129. Can equivalent spin lifts give the same wall amplitude?

V128 found a chiral fermion pair whose anomaly has the required sign but whose free amplitude vanishes for only one of two equivalent spin lifts. V129 gives two effective ways to handle that mismatch. A relative response defined using the square fibre's geometry preserves the original finite wall sector and requires no additional dynamical field. If the pair itself is to carry the comparison sign, an independent order-two gauge field with a specified inflow makes the projected amplitudes equal. The two constructions make different physical assumptions. Neither has been derived from the original six-dimensional action.

## What the original gauge symmetries can identify

The reduced connected group has an order-two element E = (I₂, −I₃, 1). The determinant line is L = K² det(Ew) det(Ec), so E acts on L by −1. Its two signs on the V116 gauge coordinates act on each vacuum field of charges (k,x) by (−1)^(k+x). All five VEVs are fixed. In combination with parity P, this element selects three charge-two Weyls at z11 and none at z00 or z10. Their closed response on the singly decorated sectors is the desired sign even at arbitrary horizontal parity. In the unit-flux test their selected determinant indices across the four sectors are (0,6,6,0).

The compact H267 fermions transform under the same element. Their indices are (6,0,0,−2), and four times the relative eta on this probe is the selected index modulo four. The combined phase is consequently −1 in **all four sectors**, giving unity relative to the undecorated sector. All eight uniform restrictions generated by E, the order-two part of the order-four tag, and P likewise give sector-independent combined phases on this test. This single background suffices to exclude them as a universal source of the required sector-dependent sign.

There is also an operator-level test for the original V127 selective sign. At active z11, let x be the scalar of weight −1 and order-four tag 1, and let c₂ be one of the weight-two untagged scalars. The local product x c₂ A₀ B₀ is neutral under the displayed connected gauge group, the order-four tag, P and the reduced scalar R symmetry. It is odd under the proposed sign on the V127 pair. Thus projecting onto invariants of the displayed symmetries still admits an operator that detects the proposed sign. A₀ has a written mass, so this tests the field algebra and does not predict a new massless scalar.

## The determinant-root projection changes the continuous theory

The V121 wall already sums over square roots R²=L. A fermion of unchanged integer determinant charge k pulls back with root charge 2k. The kernel of the cover acts trivially on it. Giving the z11 pair odd root charges while retaining its mass requires weights (−2+j,6−j) with j odd. Each odd charge satisfies q³ ≡ q modulo eight. The pair therefore contributes four modulo eight to the cubic anomaly on the cover, whereas the original pair contributes zero. Any number of even-charge spectators or vectorlike odd pairs preserves the discrepancy.

For j=1 the root weights become (−1,5). The six normalized finite eta coordinates remain the same, but the connected anomaly density changes by −14 r³, with r=c₁(R). An integer response +14 r³ works on the cover. Written in terms of the original line it has period 3/4 modulo one on spin CP³ with unit determinant degree. This prevents that inverse from being a standalone response on the original unrestricted determinant lines with the same curvature.

Changing the matter charges can make a shift of root representatives act on the pair. It still leaves a choice of physical inflow. On RP³ × S¹ with trivial determinant, nonzero constant mass and spatial comparison sign λ primitive on RP³, the candidate coupling ℓλ³ inserts the *temporal* kernel holonomy. It changes the thermal Gauss projection from even to odd electric charge. For the free massive block with the ordinary even vacuum both thermal sectors have positive weight and the even weight is larger. Merely relabelling the spatial roots cannot restore equality for this prescription. [V125 root-sum counterexample](SUSY_V125_BULK_PHASE_AND_WALL_DESCENT_AUDIT.md)

## Keeping the dynamical pair with an independent gauge field

On a singly decorated marked sector introduce an independent flat C₂ gauge field b on the common four-dimensional base. Keep physical parity fixed and use x=b+λ in the selected pair. Denote the V124 relative normal inverse on a flat sign argument by I(x), normalized at zero. Its closed character is χ(x) = (−1)^(∫H x³), where H is c₁(L) reduced mod two. The V127 pair has the same relative character. On closed oriented tests the mixed terms in H(b+λ)³ integrate to zero by the first Wu relation since H lifts integrally. Gauging the pair alone leaves the internal anomaly χ(b).

Give the new coupling the relative inflow J(b,λ)=I(b+λ)/I(λ), with the quotient taken between invertible theories. The pair with J retains the required external anomaly χ(λ). Including the original I(λ) cancels it. Both the pair and its inflow now depend on the summed variable through b+λ. The old V121 root weights still use only effective parity. Install the new gauge sector only on the singly decorated branches in this fixed-sector construction. An uncoupled C₂ gauge field on an inactive branch would change its partition by a finite gauge-volume factor.

To sum fermion sections that may vanish, their determinant lines must first be identified. Write the two coefficient lines as LV and L/V, where V=L⁻²ρσ. The relative pair character is χ(x) for any ordinary spectator line V. On the Higgs divisor the extra mixed term pairs with 2c₁(L) and vanishes modulo two. The combined comparison line is even, has zero curvature, and has unit closed holonomy. The relative spin bordism group in dimension four for (BU(1)² × BC₂, BU(1)²) vanishes. In its spectral sequence the incoming d₂ maps hit the possible (3,1) and (2,2) terms by the squares of x³, xH, x c₁(V) and x². Transport from x=0 therefore identifies the lines coherently on this class of closed four-walls. No division by a fermion partition value is required. [Determinant lines and gluing](https://arxiv.org/abs/hep-th/9405012) · [Finite integration of spin boundaries](https://arxiv.org/abs/1905.05391)

On the degree-two T² × S² test, the connected finite gauge sum is half the sum over the four flat b classes. Shifting λ permutes every summand including its full amplitude. The projected amplitude is the same in both presentations even though an individual summand has four zero modes. The inherited root factor is 2 in both. In the untwisted spatial zero-mode sector, summing the temporal holonomy projects the sixteen oscillator states onto eight. The full gauged theory also has a spatially twisted sector. Equality under changes of lift is established by the permutation. The absolute interacting partition and a microscopic origin for b and J remain undetermined.

## An alternative using the square fibre itself

There is a geometric reference connection when the background is a smooth family of oriented genus-one fibres with a named holomorphic quarter-turn, marked origin and invariant fibre conformal structure. A compatible invariant metric gives such a conformal structure. The quarter-turn acts on the rank-two integral first cohomology local system by a matrix with square −1. Its one-dimensional Hodge eigenline is flat for Gauss–Manin transport. The integral oriented linear maps commuting with the quarter-turn have determinant a²+b²=1, so their phases are fourth roots of unity. Evaluation of a holomorphic differential at a marked point is an isomorphism because a nonzero elliptic differential has no zeros. Its dual transfers the flat connection to the vertical tangent at that point. Normalizing the frame to the physical metric keeps the constant unitary transition functions. The construction commutes with the rotation exchanging the two representatives of the physical order-two stratum. [Sutherland, elliptic curves and maps of complex tori](https://math.mit.edu/classes/18.783/2023/LectureNotes16.pdf)

Write ∇₀ for this reference connection on the actual normal plane N, and ∇ for the physical one. Define α=i(∇−∇₀)/(4π), u=c₁(N) as a curvature form divided by two, and c=c₁(L) as a curvature form. Both connections transform under a change of frame. Their difference is a global one-form even if the stabilizer admits no square root of N. For each V123 stratum write the known polynomial as P=A c²u+B cu²+C u³+D p₁u. A background response on a five-dimensional bordism is exp(2πi∫T), where

`T = α (A c² + B cu + C u² + D p₁).`

Since the reference is flat, dα=u and dT=P. Where a smooth normal root exists, the cylinder index theorem gives precisely the ratio of the old signed Dirac responses between the two connections on that same root. Twisting both ends by a flat sign leaves this ratio unchanged. At the geometric reference the ratio is one in both presentations. On the rebased marked flat backgrounds this removes the V124 spurious sign and retains the V121 finite amplitudes. Here the proposed sign is handled by the curvature response, and the V123 fields keep their original comparison law. The normalization to one fixes a reference value. An independent torsion phase of the original microscopic theory at that reference would require its own calculation.

For a nontrivial check, take the base S¹ × S² × S² with c the sum of the two sphere generators. In the product square family choose a horizontal rotation supported near z11. In local normal coordinates the metric has vertical part |dz+ω χ Jz ds|², where χ is a rotation-invariant bump equal to one near the marked point and s has period one. The vertical fibre metric and its elliptic reference stay fixed. The antisymmetric normal derivative of the mixed metric components gives the normal connection ω ds at the point. Choose its sign and magnitude so that the physical plane connection differs by 1/32 turn around S¹. Here ∫c²=2 and p₁=0. The z11 coefficient A=72 then gives 72/32 = **1/4 turn modulo one**. The four marked sector values are 0, 1/4, 1/4, 0. The signed Dirac calculation gives the same numbers independently by multiplying each circle connection difference by the four-dimensional index k². A flat sign on the common root changes neither result.

For paths between general normal connections, put aᵢⱼ=i(∇ⱼ−∇ᵢ)/(4π) and uᵢ=c₁(N,∇ᵢ)/2. The extra term for composing two paths is the exterior derivative of the four-form S₀₁₂=a₀₁∧a₁₂[Bc+C(u₀+u₁+u₂)]. The alternating sum of S on a tetrahedron is the derivative of C a₀₁∧a₁₂∧a₂₃, whose next alternating sum vanishes. These identities give explicit boundary terms when composing transports with fixed stratum, determinant and tangent data. On T⁴ with even determinant flux 2 and successive half-plane connection differences of 1/8 along two distinct circles, the z11 triangle term is **1/8 turn**. This is coherence for connection changes on the same stratum. Interfaces where the stabilizer changes still need a construction.

The restriction on geometry matters. For an independent smooth root M, set g(L,λ)=ξ((Λ−1)(L−1)), and define g(M,λ) likewise. The change of the original absolute inverse under M ↦ MΛ has coefficients (0,0), (2,2), (2,1), (0,3) in this basis across the four sectors, modulo four. With L trivial and M of degree one on the sphere of RP³ × S² the four phases in turns are 0, 1/2, 1/4, 3/4. That normal plane has nonzero real Chern class and admits no flat reference. A correction depending only on Hλ³ would miss this test. [V126 domains and period tests](SUSY_V126_DEFECT_LINE_GLUING_AUDIT.md)

## An integral choice for the absolute reference phase

There is an explicit refinement when the underlying stratum carries a genuine Spinᶜ structure with determinant N. Write x=c₁(N), m=x/2 formally, and let J(v)=v³/6−v p₁/24. Seek a correction C=a c m² + b m³ at each site. The two independent V126 periods on CP² × S² determine (a,b) modulo four. In order z00, z11, z10 their residues are (3,2), (0,2), (1,0). Choose representatives (−1,2), (0,−2), (1,0). The three corrections sum to zero if all three sets of line data are identified and included. The physical sectors activate different subsets.

The corrected polynomial P+C at each site is an integer linear combination of x c²/2, c x², x³/2 and J(x/2). In this order the coefficients are **(−39,−24,−16,−21)** at z00, **(72,−31,4,18)** at z11 and **(36,−13,5,8)** at z10. For example x c²/2 is the combination J(x/2+c)+J(x/2−c)−2J(x/2) of genuine Spinᶜ index densities. Replacing these densities by their Dirac eta responses, and using the ordinary differential cup for c x², specifies an absolute effective phase on closed backgrounds with that combined structure. When a flat reference N₀ exists, subtracting the connection transgression of C alone returns the desired local curvature P while keeping this explicit choice for the reference value. Without N₀ the constructed polynomial is P+C. It would then change the anomaly that the matter must cancel. [Differential cohomology and quantization](https://arxiv.org/abs/math/0211216)

Two presentations of the same Spinᶜ structure shift both tangent spin and half-normal root by Λ. The corrected indices give exactly the same phase. Holding tangent spin fixed while shifting the root can change the combined structure. On the order-eight disk-bundle test from V123 this second comparison gives exponents (0,0,1/2,1/2) before any reference subtraction. On a split spin background with flat N₀, a further possible normalization subtracts the pure Spinᶜ eta at N₀ with the site's coefficient of J(x/2). Its fixed-tangent comparison cancels the remaining g(M,λ), including on the order-eight test. The local polynomial is unaffected because J(x/2) vanishes as a curvature form at a flat normal reference. This is an explicit choice of torsion phase at the reference. Matching that choice to the original tensor and fermion action is open.

The existence of the combined structure must be checked in the intended category. On the classifying space of an even cyclic stabilizer at a fixed point, a primitive normal rotation has nonzero c₁(N) mod two, while tangent directions fixed pointwise have w₂=0 there. The ordinary criterion w₂(T)=c₁(N) mod two fails on that restriction. The smooth combined-spin result therefore cannot on its own supply the actual equivariant spin and internal-symmetry lift at the fixed point.

An explicit flat reference term illustrates which physics still needs to be determined. One may keep the integral differential cup c x₀² at the reference, with the site's integer coefficient of c x², while normalizing the three Spinᶜ index factors at that reference. Compare this with the prescription that sets the entire reference phase to one. On L(8,1) × S² take unit determinant flux, a primitive flat root M, and physical normal N=M². In the orientation with primitive lens linking 1/8 the cup gives 4/8=1/2 turn. The two prescriptions therefore differ by signs (+1,−1,−1) at z00, z11 and z10, respectively. Both have the same curvature and pass the rebased sign-only tests.

On this same product one can check the known projected fermions. Take the compensated quarter-turn deck lift t=M², with independent horizontal parity and order-four tag trivial. A projected row of determinant weight k, order-four exponent r and parity bit p sees lens charge q=2r+4αp modulo eight. Its deck-induced change relative to trivial horizontal holonomy at the same projected spectrum is k q²/16 turns in the bounding lens spin convention. The H267 sum is zero modulo one in every sector. Each active localized packet gives 1/2 turn, and the active packets occur in pairs. For Ew=L⊕1 and trivial color the six other named V114 modes and the z00 mass partner P_A also give zero in total. In particular A₀ cancels P_A, and the tagged doublets have sphere indices −3 and −1 with quarter-turn contributions summing to an integer. The original V121 closed finite character is one because the color class vanishes and the parity reduction of t has square zero. The extra reference cup would therefore require a compensating sign in the (1,0) and (1,1) sectors under this normalization. The absolute six-dimensional tensor and fixed-point phases on this family remain undetermined. [Compensated marked transport](SUSY_V122_MARKED_PARITY_ETA_AUDIT.md)

G1–G8 remain open. The geometric prescription provides a single response for curved normal connections in smooth marked square families. Determining its absolute reference value from the six-dimensional action, or deriving the independent finite projection from that action, is the remaining distinction between these effective repairs and a microscopic solution.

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
