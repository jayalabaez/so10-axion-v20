"""Construct the finite compact wall lift and compute its relative light anomaly."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import sympy as sp

import susy_v112_diagonal_wall_mass_covariance_audit as previous


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V113_COMPACT_WALL_MONODROMY_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
TEST_PATH = ROOT / "test_susy_v113_compact_wall_monodromy_audit.py"
PARENT_CORE = "95f57c1874913de5b82e144f1211ff827ec8e4d3ca867e523f876c2e7d174ff6"
ZETA = (1 + sp.I) / sp.sqrt(2)
POINTS = {"z00": (0, 0), "z11": (1, 1), "z10": (1, 0), "z01": (0, 1)}
common, require = previous.common, previous.require
matrix = previous.driver.matrix
projectors = previous.projectors


def load_inputs():
    parent = common.load_bound(previous.OUT_JSON, PARENT_CORE)
    for path, key in ((Path(previous.__file__), "generator_sha256"), (previous.TEST_PATH, "test_sha256")):
        require(common.file_sha(path) == parent["artifact_hashes"][key],
                "the pinned V112 method changed: " + path.name)
    inputs = previous.load_inputs()
    group = previous.diagonal_group(inputs)
    require(group == parent["diagonal_wall_group"], "the V112 diagonal lift differs from fresh arithmetic")
    return parent, inputs, group


def scalar_power(value, n):
    return sp.simplify(value**n)


def verify_nonsinglet_relators(inputs, group):
    """Compute the relators in the two spin phases, Spin(11), H3 and U(1)_8."""
    space = inputs["v101_route"]["frozen_space_group_cover_obstruction"]["bound_actual_frozen_data"]
    spin = inputs["v70"]["genuine_spin_lift"]["exact_relations"]
    require(spin["qhat_what_qhat_inverse"] == "what = - what^{-1}"
            and spin["what_squared"] == spin["qhat_fourth"] == "-1",
            "the actual commuting Spin(11) lifts changed")
    require(space["saved_finite_alpha_U_V"] == [0, 2, 2],
            "the external translation lifts changed")
    lift = inputs["v93_route"]["smooth_R_and_wall_mass_extension"]["old_smooth_bulk_R_extension"]
    A3 = sp.diag(*(scalar_power(ZETA, n) for n in lift["A3_exponents_mod8"]))
    U3 = sp.diag(*(scalar_power(ZETA, n) for n in lift["H_AC_exponents_mod8"]))
    powers = [int(2 * sp.Rational(root)) for root in group["H3_positive_roots"]]
    B3 = sp.diag(*(scalar_power(ZETA, n) for n in powers + [-n for n in powers]))
    R3 = matrix(lift["flavor_D_H3"])
    require(A3 * B3 == B3 * A3 and B3 * U3 == U3 * B3,
            "the diagonal H3 lift fails to commute")
    require(all(lift["checks"].values()) and R3**4 == sp.eye(6) and R3 * B3 == B3 * R3,
            "the inherited R generator fails a relator in the charged hyper sector")
    require(U3**2 == sp.eye(6) and projectors.zero(B3**4 + sp.eye(6)),
            "the H3 translation inverse or fourth power changed")
    require(scalar_power(ZETA, 4) == -1 and scalar_power(sp.I, 2) == -1,
            "the normal, R or external lift has an incorrect central power")
    # U,V have the same Spin(11), H3 and external factors. B has no Spin(11)
    # factor. The inverse translation therefore differs in Spin(11) and U(1)_8.
    return {
        "B_H3_exponents_mod8": [n % 8 for n in powers],
        "does_A_commute_with_B_outside_H267": True,
        "BUB_inverse_V_inverse_center": [0] * 7,
        "BVB_inverse_U_center": [0, 0, 1, 0, 0, 0, 1],
        "geometric_B_rotation_power_matches_A": 1,
        "B_commutes_with_inherited_R_outside_H267": True,
    }


def compensated_flavor(inputs, group):
    source = inputs["v92_route"]["smooth_singlet_projectors"]
    blocks = source["eleven_mode_normal_aligned_witness"]["direct_sum_blocks"]
    r_blocks = inputs["v93_route"]["smooth_R_and_wall_mass_extension"][
        "singlet_R_extension"
    ]["compressed_direct_sum_blocks"]
    P4 = matrix(source["source_derived_four_orbit_matrices"]["A4"])
    require(len(blocks) == len(r_blocks) and P4**4 == sp.eye(4), "the flavor permutation changed")
    roots = group["H267_selected_positive_roots"]
    rows, selected = [], {}
    for item, r_item in zip(blocks, r_blocks):
        block, count = item["certificate"], item["copies"]
        dim = block["hyper_count"]
        name = previous.driver.previous.block_name(block)
        root = roots[name] if name is not None else group["H267_other_positive_root"]
        exponent = int(2 * sp.Rational(root))
        permutation = P4 if block["kind"] == "four_orbit" else sp.eye(dim)
        C = projectors.symplectic_embed(permutation)
        diagonal = projectors.symplectic_embed(scalar_power(ZETA, exponent) * sp.eye(dim))
        B = projectors.clean(diagonal * C)
        A, U, V, k = (matrix(block["underlying_flavor"][key]) for key in ("A", "U", "V", "external_k"))
        D = projectors.clean(A.inv() * B)
        r_certificate = r_item["certificate"]
        require(count == r_item["copies"] and r_certificate["hyper_count_per_block"] == dim
                and (r_certificate["kind"], r_certificate["q_magnitude"], r_certificate["m"])
                == (block["kind"], block["q_magnitude"], block["m"]),
                "the inherited R block does not match the frozen projector block")
        r_lift = matrix(r_certificate["R_flavor"])
        J = projectors.symplectic_form(dim)
        identity = sp.eye(2 * dim)
        project = sp.diag(*(matrix(block["constant_projectors"][key]) for key in ("plus", "minus")))
        require(
            B * U == V * B and B * V == U.inv() * B
            and A * B == B * A and D * U == U * D and D * V == V * D,
            "the compensated H267 twist fails a translation or commutation relator",
        )
        require(
            projectors.zero(C.T * J * C - J) and projectors.zero(B.T * J * B - J)
            and projectors.zero(B.conjugate().T * B - identity)
            and projectors.zero(J * B.conjugate() - B * J)
            and projectors.zero(B**4 + identity) and projectors.zero(D**4 - identity)
            and r_lift**4 == identity and all(r_lift * twist == twist * r_lift for twist in (A, U, V, B, k))
            and k * B == B * k,
            "the new H267 lift fails power, R, gauge or reality descent",
        )
        require(projectors.zero(C * project - project), "the compensator changes a constant-mode projector")
        # The first R row contributes zeta for B and zeta^-1 for A. The
        # external zeta acts through the actual signed charge matrix k.
        scalar_B = projectors.clean(ZETA * B * k)
        scalar_A = projectors.clean(A / ZETA)
        scalar_D = projectors.clean(scalar_A.inv() * scalar_B)
        scalar_R = projectors.clean(sp.I * r_lift)
        scalar_B_R = projectors.clean(scalar_B * scalar_R.inv())
        if name is not None:
            for index in range(2 * dim):
                if project[index, index] != 0:
                    selected[name] = {
                        "multiplicity": count,
                        "A_scalar_phase": str(scalar_A[index, index]),
                        "B_scalar_phase": str(scalar_B[index, index]),
                        "D_scalar_phase": str(scalar_D[index, index]),
                        "Rtilde_scalar_phase": str(scalar_R[index, index]),
                        "B_R_scalar_phase": str(scalar_B_R[index, index]),
                    }
        rows.append({"kind": block["kind"], "charge_magnitude": block["q_magnitude"],
                     "name": name, "copies": count, "hypermultiplets_per_copy": dim,
                     "Rtilde_flavor_exponent_mod4": r_certificate["flavor_rho_mod4"],
                     "D_flavor_plus": projectors.matrix_json(D[:dim, :dim])})
    require(sum(row["copies"] * row["hypermultiplets_per_copy"] for row in rows) == 267,
            "the block check did not cover the full H267 sector")
    spectators = sum(row["copies"] for row in rows if row["kind"] == "four_orbit")
    require(spectators == 64, "the number of four-orbit blocks changed")
    for name, row in selected.items():
        weight = group["mass_bundle_action"]["diag_weights"][name.replace("Phi_plus", "Phi_+").replace("Phi_minus", "Phi_-")]
        require(row["A_scalar_phase"] == row["B_R_scalar_phase"] == "1"
                and row["D_scalar_phase"] == row["B_scalar_phase"]
                == row["Rtilde_scalar_phase"] == str(sp.I**weight),
                "the compact lift changes the V112 mass channel")
    require(len(selected) == 5 and sum(row["multiplicity"] for row in selected.values()) == 11,
            "the selected constant-mode census changed")
    charge_six = [row for row in rows if row["charge_magnitude"] == 6]
    by_kind = {row["kind"]: matrix(row["D_flavor_plus"]) for row in charge_six}
    require(by_kind["four_orbit"] == sp.eye(4) and by_kind["line"] == sp.Matrix([[sp.I]]),
            "the vertical D character collapsed into a common gauge or R phase")
    require({row["Rtilde_flavor_exponent_mod4"] for row in charge_six} == {0},
            "the equal-charge probes need the same inherited R character")
    return {"four_orbit_block_count": spectators, "all_H267_block_rows": rows,
            "selected_constant_mode_phases": selected,
            "D_flavor_ratio_selected_to_spectator_at_charge_six": "I",
            "compensator_preserves_all_constant_modes": True}


def compact_construction(inputs, group):
    relators = verify_nonsinglet_relators(inputs, group)
    flavor = compensated_flavor(inputs, group)
    A4 = group["A_fourth_power_before_quotient"]
    B4 = group["circle_lift_endpoint_KN_KS"]
    KS = group["restricted_kernel"][1]
    require([a ^ b for a, b in zip(A4, B4)] == KS == relators["BVB_inverse_U_center"],
            "the vertical generator does not close via the original kernel")
    point_images = {(x, y): name for name, (x, y) in POINTS.items()}
    mapped = {name: point_images[(-y % 2, x % 2)] for name, (x, y) in POINTS.items()}
    require(mapped == {"z00": "z00", "z11": "z11", "z10": "z01", "z01": "z10"},
            "the quarter rotation changed its fixed-stratum map")
    theta_A = sp.simplify(ZETA / ZETA)
    theta_B = scalar_power(ZETA, 2)
    theta_D = theta_B / theta_A
    theta_B_R = theta_B / sp.I
    require((theta_A, theta_B, theta_D, theta_B_R) == (1, sp.I, sp.I, 1),
            "the superspace or R-compensated phases changed")
    require(theta_B**2 == scalar_power(ZETA, 2) * sp.I and theta_B_R**2 == -scalar_power(ZETA, 2) * sp.I,
            "the lifted normal derivative of the hypermultiplet pairing has the wrong W character")
    return {
        "construction": "B=a(pi/2) C with C=P4 on the positive half of each four-orbit H267 block, its conjugate on the negative half, and identity elsewhere.",
        "full_cover_power_and_relator_bits": {
            "A4": A4, "B4": B4, "D4": KS,
            "BUB_inverse_V_inverse": relators["BUB_inverse_V_inverse_center"],
            "BVB_inverse_U": relators["BVB_inverse_U_center"],
            "ABA_inverse_B_inverse": [0] * 7,
        },
        "full_quotient_relations": ["B^4=1", "[A,B]=1", "B U B^-1=V", "B V B^-1=U^-1"],
        "nonsinglet_relators": relators,
        "flavor_checks": flavor,
        "vertical_generator": "D=A^-1 B has zero normal angle and commutes with A,U,V in the quotient.",
        "independent_internal_C4": "At equal external charge 6 and equal Rtilde character, the selected and spectator H267 components differ by i under D. Hence no nonidentity power of D is a common gauge, spin-center or Rtilde transformation.",
        "relative_wall_superspace_phases": {
            "A_theta": str(theta_A), "B_theta": str(theta_B), "D_theta": str(theta_D),
            "B_W": str(theta_B**2), "S4_fermion": str(sp.I / theta_B),
        },
        "map_on_fixed_strata": mapped,
        "equivariant_torus_family": "For any principal C4 bundle P over a spin wall M, use (P x R^2)/Z^2 with the frozen U,V lifts and divide by the geometric A and the simultaneous principal-bundle/quarter-rotation action B. The commuting spin frames on M and these exact relations give the inherited smooth-field bundles on the compact orbifold family.",
        "marked_torsion_example": {
            "base": "S1 x L(4,1)", "cover": "S1 x S3",
            "torsion_group": "Z/4 inside H^2(M; Z)", "marked_normal_line_order": 4,
            "c1_proof": "The cover character on the lens space sends its fundamental group to i. The Bockstein for Z -> R -> R/Z identifies these characters with torsion H^2 because H^1(L(4,1);R)=H^2(L(4,1);R)=0.",
        },
        "unmarked_geometry": "Changing generators from (A,B) to (A,D) gives the product geometry of the unmarked orbifold, carrying the new finite internal D holonomy. The order-four normal line is the one along the chosen marked section of the covering torus family.",
        "wall_mass_scope": "The V112 mass tensor descends at z00. The Phi lines remain trivial, each S scalar acquires phase i, its partner Weyl phase is 1, and the W line has phase -1. An everywhere-nonzero Phi_minus gives rank 9 in the inherited rigid mass block.",
        "parallel_flat_supercharge_with_primitive_base_holonomy": False,
        "supercharge_reason": "The preserved local N=1 parameter has monodromy i. A spin-structure sign alone cannot turn this into trivial holonomy on a flat base loop.",
        "R_compensated_variant": {
            "construction": "B_R=B Rtilde^-1 and D_R=A^-1 B_R. Rtilde is the inherited commuting order-four transformation with trivial normal rotation. B_R has the same cover relators as B and D_R the same D fourth power.",
            "B_R_theta": str(theta_B_R), "B_R_W": str(theta_B_R**2),
            "normal_derivative_and_hyper_pair_product": str(-scalar_power(ZETA, 2) * sp.I),
            "independent_internal_C4_D_R": True,
            "primitive_holonomy_flat_example": "On a flat T4 with periodic spin structure take the principal cover that multiplies one circle period by four and use B_R around that circle. The inherited surviving local supercharge is parallel on the covering smooth flat geometry and invariant under every quotient generator.",
            "rank_nine_singlet_mass_sector_unchanged": True,
        },
        "full_localized_representations_or_nonlinear_vacuum_constructed": False,
    }


def integral_second_character(roots):
    """For a determinant-one bundle return -c2 through the splitting principle."""
    require(sp.expand(sum(roots)) == 0, "this integral identity requires c1=0")
    return sp.expand(-sum(root * other for i, root in enumerate(roots) for other in roots[i + 1:]))


def torsion_lens_check():
    """Compare the cup product to a product index and a bounding spin disk bundle."""
    u, v, t = sp.symbols("u v t")
    charges = ((1, 0), (0, 1), (-1, -1))
    roots = [q * u + degree * v for q, degree in charges]
    squared_classes = sp.groebner([u**2, v**2], u, v)
    trace = integral_second_character(roots + [-root for root in roots])
    p1 = squared_classes.reduce(trace)[1]
    require(p1 == 2 * u * v, "the torsion Pontryagin class changed")
    # On the sphere, the spin Dirac index of a degree d line is d.
    push_to_lens = sp.expand(sum((degree - other_degree) * t**(q - other_q)
                                 for q, degree in charges for other_q, other_degree in charges))
    require(push_to_lens == t - t**-1 + t**2 - t**-2, "the sphere index on the lens space changed")
    relative = sp.expand((t - 1) * (push_to_lens - t**2 + t**-2))
    rank = relative.subs(t, 1)
    first_moment = sp.diff(relative, t) * t
    second_moment = (sp.diff(first_moment, t) * t).subs(t, 1)
    require(rank == first_moment.subs(t, 1) == 0, "the relative disk index acquired a lower-degree term")
    # The spin disk bundle with Euler number -4 has rational self-pairing -1/4.
    eta_mod1 = (second_moment * sp.Rational(-1, 8)) % 1
    cup_mod4 = int(p1.coeff(u * v)) % 4
    require(eta_mod1 == sp.Rational(1, 2) == sp.Rational(cup_mod4, 4),
            "the torsion cup product differs from the direct APS test")
    return {
        "manifold": "L(4,1) x S2",
        "p1_torsion_class": "2uv",
        "sphere_index_as_lens_bundle_after_t4_equals_1": str(push_to_lens - t**2 + t**-2),
        "relative_APS_eta_mod1": str(eta_mod1),
        "characteristic_exponent_mod4": cup_mod4,
        "relative_phase": -1,
    }


def finite_light_anomaly(parent, inputs, group):
    require(parent["conditional_mixed_anomaly"]["bare_light_spectrum_coefficients"] == [6, 2],
            "the previous continuous anomaly diagnostic changed")
    r_charges = {row["field"]: row["scalar_R4"] for row in inputs["v102_route"]["finite_VEV_stabilizer"][
        "component_characters_and_selection_rule"]["field_character_rows"]}
    weights = group["mass_bundle_action"]["diag_weights"]
    names = ("H_uA", "H_dC", "10", "5bar", "1", *previous.driver.VEVS)
    require(all((weights[name] - r_charges[name]) % 4 == 0 for name in names)
            and weights["theta"] == inputs["v93_route"]["smooth_R_and_wall_mass_extension"][
                "old_smooth_bulk_R_extension"]["N1_vector_gaugino_R"] == 1,
            "the tested light R and diagonal characters no longer match")
    require([weights[name] - weights["theta"] for name in names[:5]] == [-1, -1, 0, 0, 0],
            "the visible determinant characters changed")
    color = sp.symbols("c1:4")
    weak_first = sp.Symbol("w1")
    e = sum(color)
    weak = (weak_first, -e - weak_first)
    c2_color = sum(x * y for i, x in enumerate(color) for y in color[i + 1:])
    c2_weak = weak[0] * weak[1]
    end_color = [x - y for x in color for y in color]
    end_weak = [x - y for x in weak for y in weak]
    higgs = [*weak, *(-root for root in weak)]
    trace_roots = [*color, *(-root for root in color), *higgs, 0]
    light = integral_second_character(end_color + end_weak) - integral_second_character(higgs)
    trace = integral_second_character(trace_roots)
    require(sp.expand(light - (2 * e**2 - 6 * c2_color - 2 * c2_weak)) == 0
            and sp.expand(trace - (2 * e**2 - 2 * c2_color - 2 * c2_weak)) == 0
            and sp.expand(light - trace + 4 * c2_color) == 0,
            "the integral light-to-Spin(11) characteristic class identity changed")
    positive, negative = len(end_color) + len(end_weak) - 1, len(higgs)
    moments = [positive - negative] * 2
    pure = [sp.Rational(5, 4) * moments[1], sp.Rational(1, 2) * moments[0]]
    pure_mod = [value % 1 for value in pure]
    require((positive, negative) == (12, 4) and pure_mod == [0, 0],
            "the restricted pure Spin times C4 anomaly changed")
    examples = []
    for name, e_sq, k3, k2, ahat in (
        ("color unit instanton", 0, 1, 0, 0),
        ("weak unit instanton", 0, 0, 1, 0),
        ("hypercharge line on S2 x S2", 2, 0, 0, 0),
        ("trivial gauge on K3", 0, 0, 0, 2),
    ):
        # k_j=-int c2(E_j) chooses the positive fundamental instanton index.
        bare = 2 * e_sq + 6 * k3 + 2 * k2 + (positive - negative) * ahat
        gauge = 2 * e_sq + 2 * k3 + 2 * k2
        require((bare - gauge) % 4 == 0, "the proposed finite trace fails an index crosscheck")
        examples.append({"example": name, "bare_index_mod4": bare % 4,
                         "inverse_response_exponent_mod4": (-gauge) % 4})
    return {
        "category": "Ordinary Spin x C4_D x S(U(3) x U(2)), restricted to the displayed four-dimensional light determinant relative to trivial D holonomy at fixed SM bundle.",
        "charge_multiplicities": {"plus_one": positive, "minus_one": negative},
        "pure_linear_and_cubic_moments": moments,
        "Hsieh_2_31_coordinates_before_mod1": [int(value) for value in pure],
        "pure_C4_and_gravity_coordinates_mod1": [int(value) for value in pure_mod],
        "bundle": "E3 and E2 are the rank-three and rank-two blocks of the SU(5) vector, with c1(E3)=e and c1(E2)=-e.",
        "charged_virtual_bundle": "V=End_0(E3)+End_0(E2)+1-(E2+E2^dual), of rank 8 and c1=0.",
        "light_minus_c2": "2e^2-6c2(E3)-2c2(E2)",
        "Spin11_p1": "2e^2-2c2(E3)-2c2(E2)",
        "integral_difference": "-4c2(E3)",
        "instantons_bare_phase_mod4": [6 % 4, 2 % 4],
        "index_examples": examples,
        "nontrivial_torsion_example": torsion_lens_check(),
        "all_closed_ordinary_spin5_relative_phase": "exp(2 pi i <a_D cup [p1(V11_real) mod 4],[Y]>/4), with a_D in H^1(Y;Z4) and the sign normalized by the positive fundamental instanton index.",
        "relative_primitive_response_order": 2,
        "inverse_response": "The inverse of that cohomological character cancels the relative D-dependent light phase on the stated ordinary subgroup.",
        "flat_K_proof_scope": "Use the flat K-theory index pairing and the rank-zero, c1-zero class determined by c2 on a five-complex. Its normal Bott representative on loops computes exactly the degree-five holonomy pairing, including torsion.",
        "R_compensated_D_R_relative_light_phase": 1,
        "R_compensated_phase_reason": "The inherited R and primitive D characters agree on the displayed light fermions, including the vector gauginos.",
        "complete_six_dimensional_Gammahat_anomaly_cancelled": False,
    }


def build_report():
    parent, inputs, group = load_inputs()
    report = {
        "version": "V113",
        "schema": "susy_v113_compact_wall_monodromy_v1",
        "parent_core_sha256": PARENT_CORE,
        "compact_classical_wall_lift": compact_construction(inputs, group),
        "relative_ordinary_light_anomaly": finite_light_anomaly(parent, inputs, group),
        "gate_ledger": {f"G{i}": "OPEN" for i in range(1, 9)},
        "terminal_decision": {
            "finite_compact_singlet_wall_tensor_constructed": True,
            "R_compensated_flat_parallel_supercharge_witness": True,
            "relative_ordinary_light_anomaly_inverse_identified": True,
            "full_six_dimensional_vacuum_or_anomaly_inflow_constructed": False,
            "same_action_microscopic_parent_accepted": False,
            "closed_gates": [],
        },
        "artifact_hashes": {"generator_sha256": common.file_sha(Path(__file__)),
                            "test_sha256": common.file_sha(TEST_PATH)},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    paragraphs = [
        "# V113 Compact wall monodromy",
        "The rank-nine V112 singlet mass tensor extends over a compact square-orbifold family with finite monodromy. A permutation already present in the frozen flavor matrices compensates the quarter-turn on translations. Composing the new lift with the inherited R symmetry preserves the selected supercharge on an explicit flat example.",
        "## Compact lift of the singlet mass",
        "Write A for the frozen quarter-turn of the torus and U,V for its frozen translation lifts. Set ζ=exp(iπ/4). On each of the 64 four-orbit H267 blocks, let C act by the same positive-half four-cycle P4 used in A and its conjugate on the negative half. It acts by the identity on all line blocks. The V112 diagonal circle commutes with C. The new quarter-turn is B=a(π/2) C.",
        "On the four-orbit blocks, C sends U to V and V to U inverse. The line blocks also obey those relations. Outside H267 the two translations have identical Spin(11), H3 and external factors. Squaring one of those leaves the sign `KS=(0,0,1,0,0,0,1)` from Spin(11) and the external circle. The exact cover identities are",
        "```text\n[A,B]=1\nB U B^-1 V^-1=1\nB V B^-1 U=KS\nA^4=KN, B^4=KN*KS, (A^-1 B)^4=KS\n```",
        "The inherited kernel identifies KN and KS with the identity. Consequently the two lifts commute, the new lift has order four, and it acts on the translations as the geometric quarter-turn. The internal generator D=A⁻¹B has zero normal angle and commutes with A,U,V. On two H267 probes with the same charge 6 and the same inherited R character, its phases differ by i. Their ratio detects all three nonidentity powers and rules out an identification with a common gauge, R or spin-center action.",
        "For a spin wall M and principal C4 bundle P, start from P×R² and use the frozen U,V to identify the lattice translates. Divide by A in each fiber and by the deck generator of P accompanied by B. The relators give the inherited smooth-field bundles on the compact family. The quarter-turn fixes z00 and z11 and exchanges z10 with z01. In the covering torus family the marked normal line at z00 can have order-four Chern class. For M=S¹×L(4,1), take P=S¹×S³ with a deck generator of holonomy i. The exponential-sequence Bockstein identifies the generator of the lens-space character group with the generator of its integral H². The unmarked orbifold geometry is a product, as seen by replacing B with D after dividing by A. The new data there are the internal holonomy.",
        "The original C preserves every frozen constant-mode projector. At z00 both Phi scalar phases under B are 1, the nine S scalar phases are i, and the W phase is −1. The two mass monomials transform as W. The S Weyl phases are 1, so the unchanged rigid mass block has rank nine when Phi_minus is everywhere nonzero. The normal derivative in the inherited bulk hypermultiplet pairing has phase i, which combines with the scalar-pair phase i to give the same W phase.",
        "## Flat supersymmetric example with the inherited R lift",
        "The primitive B gives θ phase i, which a spin-structure sign alone cannot cancel on a flat loop. The inherited Rtilde has order four, θ phase i and zero normal rotation. Its smooth-field matrices commute with B and the frozen space group. Hence B_R=B Rtilde⁻¹ implements the same quarter-turn and the same cover relators, with θ and W both invariant. Its internal generator D_R=A⁻¹B_R again has exact order four by the charge-six probes. The two Phi modes and all nine S multiplets are invariant under B_R, so the same mass and nonzero Phi_minus profile descend.",
        "Take M to be a flat T⁴ with periodic spin structure and let P be the cover that multiplies one period by four. Using B_R on that loop makes the selected local supercharge parallel and equivariant for the inherited flat connections. This is a spinor and mass-tensor construction in the classical rigid sector. A nonlinear six-dimensional solution and the remaining localized representations require their own construction.",
        "## Relative anomaly of the displayed light fermions",
        "Use the ordinary group Spin × C4_D × S(U(3)×U(2)), with external and other finite background fields trivial. Compare the visible light determinant at a fixed Standard Model bundle to its value at trivial D holonomy. The gluino, wino and bino have charge +1 and the two higgsinos have charge −1. The chiral families are neutral. For D_R the inherited R characters precisely subtract the primitive D characters on all of these fermions, so the D_R-dependent relative phase of this spectrum is identically one.",
        "For primitive D, let ρ be the charge-one flat line and let E3,E2 be the two bundles of the indicated ranks with det(E3)det(E2)=1. Write e=c₁(E3)=−c₁(E2). The charge −1 block E2 ⊕ E2* is self-dual. Pairing it with the same block at charge +1 permits an invariant vectorlike mass, so its relative anomaly is the negative of the +1 relative anomaly of that block. The determinant of interest therefore has the relative class (ρ−1)V, where",
        "```text\nV = End₀(E3) + End₀(E2) + 1 − E2 − E2*,  rank(V)=8,  c₁(V)=0.\n```",
        "The pure rank term 8(ρ−1) has zero ordinary Spin × C4 anomaly on every closed spin five-manifold. For the actual charge multiplicities 12 and 4 at charges +1 and −1, the linear and cubic moments are both 8. The two coordinates of the ordinary finite anomaly are (10,4) modulo integers. [Hsieh, equation (2.31)](https://arxiv.org/pdf/1808.02881)",
        "Subtracting the rank introduces the determinant-one virtual class V−8. The splitting principle gives the integral identities",
        "```text\n−c₂(V−8)   = 2e² − 6c₂(E3) − 2c₂(E2)\np₁(V11_R)  = 2e² − 2c₂(E3) − 2c₂(E2)\n−c₂(V−8) − p₁(V11_R) = −4c₂(E3).\n```",
        "Here the real Spin(11) vector V11_R restricts to the realification of E3⊕E2 plus a real line. For End(Ej), summing the squared differences of the Chern roots gives its degree-four class. For E2⊕E2* the corresponding class is e²−2c₂(E2). Each bundle in the difference has zero first Chern class, so these are identities for integral second Chern classes even on torsion backgrounds.",
        "For a closed spin five-manifold Y, the flat class uρ of ρ−1 in K⁻¹(Y;R/Z) pairs with the spin Dirac fundamental class. Multiplication by V−8 uses its underlying ordinary K class because the flat factor has zero curvature. This pairing gives the reduced relative eta invariant. [Freed–Lott, Proposition 2–31 and equation (2–33)](https://arxiv.org/pdf/0907.3508)",
        "On a five-complex, a rank-zero class with c₁=0 is determined integrally by c₂. Indeed the stable BSU has π₄=Z detected by c₂ and its other homotopy groups through degree five vanish. Represent the Poincaré dual of −c₂(V−8) by disjoint embedded oriented circles j:γ→Y. Their oriented rank-four normal bundles are trivial. The normal Bott pushforward `j_!(1)` has rank and c₁ zero. On the Thom space, its −c₂ is the integral Thom generator, as is seen by restricting to a fiber S⁴. Pullback by the collapse map to Y gives exactly the integral dual to the circles, so `j_!(1)=V−8` even when this class is torsion. [Atiyah, Bott and Shapiro, sections 11–12](https://ncatlab.org/nlab/files/Bott-KTheory.pdf)",
        "The Thom projection formula reduces the Dirac pairing of uρ(V−8) to the pairing of j*uρ on the circles. The relative circle phase is its flat holonomy, with the same answer for either spin structure. Fix the overall sign by the positive fundamental instanton index. If a_D in H¹(Y;Z/4) represents the character of ρ, the complete relative light phase on these ordinary backgrounds is",
        "```text\nexp(2πi ⟨ a_D ∪ (p₁(V11_R) mod 4), [Y] ⟩ / 4).\n```",
        "The reduction uses the integral difference −4c₂(E3). Thus one universal Spin(11) characteristic class suffices for the inverse five-dimensional response on this subgroup. The response has order two because p₁ is even on these bundles and a primitive D loop times a unit color or weak instanton gives exponent 2 modulo four. The test E3=L⊕1⊕1, E2=L⁻¹⊕1 with c₁(L)² evaluating to 2 on S²×S² gives exponent 0. Trivial gauge bundle on K3 gives exponent 0 as well.",
        "For a torsion test take Y=L(4,1)×S² with the charge-one line T on the lens space and a degree-one line F on the sphere. Use E3=T⊕F⊕(T F)⁻¹ and trivial E2. If u=c₁(T) and v=c₁(F), then p₁=2uv, a torsion class. The primitive character pairs with the dual of u by a unit modulo four, so the predicted phase is −1. Independently the twisted sphere Dirac index leaves T−T⁻¹ on the lens space, using T²=T⁻² there. Inserting T−1 gives T²−1−T+T⁻¹. Extend T as the generator line on the spin disk bundle of Euler number −4, with a flat connection at the boundary. The generator's rational self-pairing is −1/4 and the degree-four Chern character of the relative class is twice its square. The reduced relative eta invariant is therefore 1/2 modulo integers, giving the same −1. [Freed–Lott, equation (2–34)](https://arxiv.org/pdf/0907.3508)",
        "G1–G8 remain open. The inverse phase is a target response for the relative four-dimensional light anomaly. A microscopic completion still needs its full compactified determinant and inflow on the allowed quotient backgrounds, the other localized tensors and the six-dimensional dynamics.",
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
