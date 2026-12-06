"""Test covariant normal derivatives and construct a reduced singlet wall action."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import sympy as sp

import susy_v70_spin11_localized_parent_spin_flavor_completion_audit as charged
import susy_v91_multipath_g1_frontier_master_audit as common
import v92_singlet_projector_certificate as projectors
import v102_driver_mass_background_audit as driver
import v102_full_vev_finite_stabilizer_audit as finite
import v103_normal_frame_tensor_representation_audit as normal


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V112_DIAGONAL_WALL_MASS_COVARIANCE_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
TEST_PATH = ROOT / "test_susy_v112_diagonal_wall_mass_covariance_audit.py"
PARENT_ROUTE = ROOT / "SUSY_V103_NORMAL_PARITY_QUARTIC_TARGET_AUDIT.json"
PARENT_CORE = "cb5074dae5e38ea34c167d869050abd1926053c6bda229edf919b7d7f2e16e53"
NORMAL_CORE = "e7ee0a0c8c19d0ed7f10661719ebe8996f50b164d281c212c97400841a1181d2"
STRATA = {"z00": 4, "z11": 4, "z10": 2, "z01": 2}
SINGLET_ORDER = ("S2", "S4", "S6")


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def load_inputs():
    route = common.load_bound(PARENT_ROUTE, PARENT_CORE)
    obstruction = route["normal_frame_tensor_representations"]
    require(
        obstruction.get("core_sha256") == NORMAL_CORE == common.canonical_sha(obstruction),
        "the frozen normal-frame calculation changed",
    )
    for name in (normal.__name__ + ".py", "test_" + normal.__name__ + ".py"):
        require(
            common.file_sha(ROOT / name) == route["artifact_hashes"][name],
            "the frozen V103 source changed: " + name,
        )
    inputs = normal.load_inputs()
    inputs["v103_route"] = route
    old = projectors.load_parents()
    inputs["v88"] = old["v88"]
    inputs["v91"] = old["v91"]
    return inputs


def first_jet_projector(matrix, order):
    """D_N has phase rho, so its invariant jet comes from scalar phase rho^-1."""
    return projectors.cyclic_projector(matrix, order, exponent=order - 1)


def singlet_first_jets(inputs):
    source = inputs["v92_route"]["smooth_singlet_projectors"]
    blocks = source["eleven_mode_normal_aligned_witness"]["direct_sum_blocks"]
    lift = inputs["v93_route"]["smooth_R_and_wall_mass_extension"]["singlet_R_extension"]
    parity = inputs["v102_route"]["finite_VEV_stabilizer"]["locked_flavor_parity_and_frozen_projectors"]
    r_rows = lift["compressed_direct_sum_blocks"]
    p_rows = parity["compressed_blocks"]
    require(len(blocks) == len(r_rows) == len(p_rows), "the singlet block census changed")
    counts = {point: {"even": 0, "odd": 0} for point in STRATA}
    even_jets = []
    zero_mode_count = 0
    for item, r_item, p_row in zip(blocks, r_rows, p_rows):
        block, copies = item["certificate"], item["copies"]
        r_row = r_item["certificate"]
        identifiers = ("kind", "q_magnitude", "m")
        require(
            all(block[key] == r_row[key] == p_row[key] for key in identifiers)
            and copies == r_item["copies"] == p_row["copies"],
            "the bound projector, R and parity blocks are out of order",
        )
        parity_sign = p_row["P265_sign"]
        for index, (side, charge_sign) in enumerate((("plus", 1), ("minus", -1))):
            constant = driver.matrix(block["constant_projectors"][side])
            zero_mode_count += copies * constant.rank()
            for point, order in STRATA.items():
                stratum = block["strata"][point]
                require(stratum["order"] == order, "fixed-stratum order changed")
                matrix = driver.matrix(stratum[side + "_matrix"])
                jet = first_jet_projector(matrix, order)
                require(
                    projectors.zero(jet * constant) and projectors.zero(jet * jet - jet),
                    "a constant mode entered a nontrivial jet character",
                )
                if jet.rank() == 0:
                    continue
                counts[point]["even" if parity_sign == 1 else "odd"] += copies * jet.rank()
                if parity_sign == 1:
                    even_jets.append({
                        "stratum": point,
                        "Phi_hyper_m": block["m"],
                        "side": side,
                        "signed_charge": charge_sign * block["q_magnitude"],
                        "Rtilde_charge": r_row["N1_plus_minus_scalar_R_charges"][index],
                        "jet_rank": int(jet.rank()),
                    })
    expected = {
        point: {"even": 2, "odd": 137 if order == 4 else 265}
        for point, order in STRATA.items()
    }
    require(counts == expected and zero_mode_count == 11, "the invariant-jet census changed")
    require(
        len(even_jets) == 8
        and all(row["Rtilde_charge"] == 2 and row["jet_rank"] == 1 for row in even_jets),
        "a new P-even, R-neutral singlet jet appeared",
    )
    return {
        "first_jet_dimensions_at_each_stratum_by_P265": counts,
        "P_even_first_jets": even_jets,
        "frozen_singlet_zero_modes_annihilated": int(zero_mode_count),
        "rule": "The invariant first holomorphic normal jet is the rho^-1 scalar eigenspace.",
    }


def charged_hyper_first_jets(inputs):
    old = inputs["v88"]["B_neutral_Gammahat_lift"]["projector_reconstruction"]["rows"]
    masses = inputs["v91"]["quantized_scout"]["bulk_vector_charge_magnitudes"]
    sectors = charged.VECTOR_SECTORS
    invariant = next(row for row in sectors if row["name"] == "singlet")
    require(
        invariant["q_exp_mod4"] == 0 and invariant["w"] == 1
        and invariant["dimension"] == 1 and sum(row["dimension"] for row in sectors) == 11,
        "the vector singlet and normal phases changed",
    )
    r_phases = inputs["v93_route"]["smooth_R_and_wall_mass_extension"]["old_smooth_bulk_R_extension"]
    r_diag = driver.matrix(r_phases["flavor_D_H3"]).diagonal()
    h3_translations = r_phases["H_AC_exponents_mod8"][:3]
    r_charges = [next(n for n in range(4) if sp.I**n == sp.I * phase) for phase in r_diag]
    require(len(old) == len(masses) == 3, "the charged hypermultiplet census changed")
    rows = []
    for index, (source, magnitude) in enumerate(zip(old, masses)):
        phase_mod4_plus = source["m"]
        projector_hash = common.canonical_sha(source)
        require(
            source["all_four_strata_match_V70"]
            and (h3_translations[index] + 2 * magnitude) % 8 == 0,
            "the H3/external translation compensation changed",
        )
        for side_index, (side, phase, sign) in enumerate((
            ("plus", phase_mod4_plus, 1), ("minus", (3 - phase_mod4_plus) % 4, -1),
        )):
            allowed = [point for point, order in STRATA.items() if (phase + 1) % order == 0]
            if allowed:
                rows.append({
                    "species": source["hyper"],
                    "side": side,
                    "signed_external_charge": sign * magnitude,
                    "Rtilde_charge": r_charges[3 * side_index + index],
                    "strata": allowed,
                    "source_projector_row_sha256": projector_hash,
                })
    require(
        [(row["species"], row["side"], row["signed_external_charge"]) for row in rows]
        == [("A", "plus", 6), ("B", "minus", -4), ("C", "plus", 6)],
        "the SM-singlet vector-hyper jets changed",
    )
    return rows


def derivative_screen(inputs):
    registry = inputs["v90"]["charged_neutral_and_compensator_repair"]["operator_charge_registry"]
    vev_rows = {name: registry[name] for name in driver.VEVS}
    require(
        [row["U1_8"] for row in vev_rows.values()] == [8, -8, 4, 6, -6]
        and [row["U1_X"] for row in vev_rows.values()] == [0, 0, 0, 10, -10]
        and all(row["Z4R"] == 0 for row in vev_rows.values()),
        "the frozen Higgs dressing charges changed",
    )
    singlet = singlet_first_jets(inputs)
    vector = charged_hyper_first_jets(inputs)
    channels = inputs["v103_route"]["normal_frame_tensor_representations"][
        "mass_tensor_full_curvature_and_finite_checks"
    ]["finite_original_mass_tensor_checks"]
    require(
        len(channels) == 2 and all(row["scalar_Rtilde_product"] == row["W_Rtilde_phase"] == "-1"
                                   for row in channels) and all(
            row["Rtilde_charge"] != 0 or row["signed_external_charge"] % 4 != 0
            for row in vector
        ),
        "a previously unavailable first-jet coefficient passed the finite/gauge screen",
    )
    return {
        "H267": singlet,
        "SM_singlet_H3_jets": vector,
        "frozen_VEV_registry": vev_rows,
        "direct_derivative_mass_rank_on_frozen_zero_modes": 0,
        "any_single_hyper_jet_with_neutral_VEV_dressing_passes": False,
        "independent_checks": [
            "A derivative insertion gives zero when projected on the covariantly constant external profiles and VEVs.",
            "An odd H267 jet needs another odd factor to produce a P-even coefficient. Both P-even jets carry Rtilde charge 2.",
            "X and Xbar must occur with equal net powers in U(1)_X-neutral dressing of a gauge-singlet jet. The remaining VEV charges generate 4Z. The R-neutral H3 jets have charge 6, outside 4Z.",
            "A gauge connection transforms inhomogeneously, and a smooth geometric tensor of normal weight 1 has no invariant value at a C4 or C2 fixed point.",
        ],
        "scope": "Smooth local holomorphic operators using a single existing hyper jet or direct derivative overlap in the flat, zero-flux truncation. Heavy Kaluza-Klein exchange and flux-supported profiles are distinct dynamical problems.",
    }


def theta_spin_reduction():
    # Write a Spin^c element as [s,b r], with b the normal spin phase and r the first R phase.
    theta_signs = []
    for t, n, _, r, _, _, _ in normal.KERNEL_GENERATORS:
        theta_signs.append([t, (n + r) % 2])
    require(all(t == phase for t, phase in theta_signs), "the superspace Spin^c map does not descend")
    rows = []
    for rank in (3, 9):
        power = (rank - 1) // 2
        require(rank - 2 * power == 1, "the determinant root identity failed")
        rows.append({
            "rank": rank,
            "root": f"det(E_{rank}) tensor W^(-{power})",
            "determinant_section_line": f"W^{rank} tensor det(E_{rank})^(-2)",
            "mod2_obstruction": "w2(Twall)",
        })
    return {
        "theta_map": "[s,b,g,r,H3,H267,u] -> [s,b*r] in Spin^c(4)",
        "kernel_tangent_and_theta_phase_signs": theta_signs,
        "W_is_Spinc_determinant": "W=N tensor R_+^2",
        "odd_rank_cases": rows,
        "proof": "An invertible W-valued symmetric pairing gives det(E)^2 ≅ W^rank. For odd rank it gives a square root of W. Twisting the theta Spin^c structure by the inverse of this root reduces it to Spin(4).",
        "nonspin_test_wall": {
            "base": "CP2 with c1(N)=H, trivial internal curvature along the base, and its Spin^c lift via the tangent/normal pair",
            "w2_Twall": "H mod 2",
            "S4_base_bundle": "trivial rank 3",
            "S4_mass_determinant_Chern_class": "3H",
            "everywhere_invertible_mass_possible": False,
        },
    }


def diagonal_group(inputs):
    higgs = inputs["saved_higgs"]
    selected_profile = "selected_mass_tensor_compensation"
    frozen = higgs["CP3_selected_mass_compensated_cocharacter"]
    h3 = driver.H3_matrix_certificate(inputs, 0)
    h267 = driver.previous.cocharacter_certificate(
        inputs["v92_route"]["smooth_singlet_projectors"], selected_profile
    )
    require(
        h267 == frozen and h3 == inputs["f102_driver"]["CP3_common_tensor_witness_k0"]["old_H3_matrix_certificate"],
        "the full smooth matrix cocharacter changed",
    )
    endpoint = tuple(frozen["lift_endpoint"])
    D, KT, KS = normal.KERNEL_GENERATORS
    KN = tuple((a + b) % 2 for a, b in zip(D, KT))
    require(endpoint == tuple((a + b) % 2 for a, b in zip(KN, KS)), "circle does not close in Gammahat")
    space = inputs["v101_route"]["frozen_space_group_cover_obstruction"]["bound_actual_frozen_data"]
    require(space["saved_fixed_strata"][0]["word"] == "A"
            and space["saved_fixed_strata"][0]["old_power_deck_bits"] == [1, 0]
            and space["old_kernel_generators"]["KN"] == list(KN),
            "the z00 geometric lift changed")
    # The ambient krot lift has a normal central sign, with no tangent spin sign.
    raw_fourth = space["saved_smooth_relation_defects"]["A4"]
    require(raw_fourth == [KN[0] ^ KN[1], *KN[2:]], "the z00 lift does not have order four in Gammahat")
    source = inputs["v92_route"]["smooth_singlet_projectors"]
    orbit_block = next(item["certificate"] for item in
                       source["eleven_mode_normal_aligned_witness"]["direct_sum_blocks"]
                       if item["certificate"]["kind"] == "four_orbit")
    A_flavor = driver.matrix(orbit_block["underlying_flavor"]["A"])[:4, :4]
    nonscalar = [any((A_flavor**power)[i, j] != 0
                    for i in range(4) for j in range(4) if i != j) for power in (1, 2, 3)]
    require(all(nonscalar), "a power of the geometric twist lost its nonscalar block")
    singlet_lift = inputs["v93_route"]["smooth_R_and_wall_mass_extension"]["singlet_R_extension"]
    r_squared = {row["certificate"]["flavor_rho_mod4"] % 2 for row in singlet_lift["compressed_direct_sum_blocks"]}
    require(r_squared == {0, 1}, "Rtilde squared became central on H267")
    # Once A, the circle angle and Rtilde have been eliminated from a kernel
    # element, only tangent Spin(4), Spin(11) and the external gauge factor remain.
    kernel = set()
    for coeff in ((i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)):
        word = tuple(sum(n * g[index] for n, g in zip(coeff, (D, KT, KS))) % 2 for index in range(7))
        kernel.add(word)
    restricted = sorted(word for word in kernel if all(word[i] == 0 for i in (1, 3, 4, 5)))
    require(restricted == [(0,) * 7, KS], "the residual wall-product kernel changed")
    network = inputs["f102_driver"]["source_bound_operator_network"]
    weights = {name: int(weight) for name, weight in driver.cp3_values(0).items()}
    require(weights == inputs["f102_driver"]["CP3_common_tensor_witness_k0"]["selected_component_degrees"],
            "the old allowed tensor weights changed")
    if inputs["v70"]["lorentz_SU2R_and_N1_superfield_lift"]["SU2R_twist"][
        "preserved_supercharge_product_exponents_mod8"
    ] != [0, 0]:
        raise RuntimeError("the frozen wall isotropy phase of theta changed")
    action_fields = {
        row["field"]: row
        for row in inputs["v102_route"]["finite_VEV_stabilizer"][
            "component_characters_and_selection_rule"
        ]["field_character_rows"]
    }
    charges = {"Phi_-": action_fields["Phi_-"]["q8_continuous"]}
    for name in SINGLET_ORDER:
        family = [action_fields[f"{name}_{i}"] for i in range(1, 4)]
        family_charges = {row["q8_continuous"] for row in family}
        require(len(family_charges) == 1 and all(row["is_extra_selected_mode"] for row in family),
                "the selected singlet family charge changed")
        charges[name] = family_charges.pop()
    require(charges["Phi_-"] + charges["S2"] + charges["S6"] == 0
            and charges["Phi_-"] + 2 * charges["S4"] == 0, "the two mass tensors lost continuous gauge invariance")
    wall = inputs["v93_route"]["smooth_R_and_wall_mass_extension"]["fixed_wall_selection"]
    z00 = next(row for row in wall["rows"] if row["point"] == "z00")
    require(
        all(row["orbifold_product_phase"] == row["orbifold_d2theta_phase"] == "1"
            and row["independent_R4_product_phase"] == row["independent_R4_d2theta_phase"] == "-1"
            for row in z00["mass_channels"]) and len(z00["mass_channels"]) == 2,
        "a mass channel failed the actual wall and R phases",
    )
    rows = []
    for row in network:
        if row["include_in_constant_tensor_system"]:
            w = int(driver.line_sum(row["factors"], weights))
            target = 0 if row["operator_kind"] == "Kahler" else 2
            rows.append({"id": row["id"], "diagonal_weight": w, "required_weight": target})
    require(len(rows) == 18 and all(row["diagonal_weight"] == row["required_weight"] for row in rows),
            "a written component tensor fails the reduced circle")
    require(
        all(weights[key] == 0 for key in driver.VEVS)
        and [weights[name] for name in SINGLET_ORDER] == [1, 1, 1],
        "the selected VEV or mass components lost their combined character",
    )
    return {
        "group": "Spin(4) x [(C_Spin11(qhat)^0 x U(1)_8)/<(z11,-1)>] x U(1)_L x C4_Rtilde x C4_A",
        "circle_path": "For angle alpha lift to b=r=u=exp(i*alpha/2), with tangent and Spin(11) factors 1. H3 and H267 are the indicated symplectic flavor paths.",
        "H3_positive_roots": h3["positive_roots"],
        "H267_selected_positive_roots": h267["selected_H267_positive_roots"],
        "H267_other_positive_root": "1/2",
        "circle_lift_endpoint_KN_KS": list(endpoint),
        "A_fourth_power_before_quotient": list(KN),
        "A_nonscalar_powers_on_bound_four_orbit": nonscalar,
        "restricted_kernel": [list(row) for row in restricted],
        "kernel_argument": "The nonscalar four-orbit block excludes nontrivial powers of A from the other factors modulo the scalar kernel. The normal projection then fixes the L angle to zero. Rtilde odd powers have nonreal R phase, and Rtilde squared has a noncentral H267 action. The remaining quotient is exactly KS.",
        "local_geometry": "On an oriented spin four-manifold M, take a unitary line L and the oriented normal disk associated to it. The product of the spin frames and line frames lifts through the circle map, with the chosen gauge bundle if present. A acts fiberwise by the frozen quarter rotation. Its lift commutes with the transition maps, yielding the group and smooth-field bundles on the C4 quotient of the tubular disk.",
        "mass_bundle_action": {
            "diag_weights": {"theta": 1, "W": 2, **weights},
            "Rtilde_theta_W_phases": ["I", "-1"],
            "A_on_selected_bulk_fields_and_theta": "identity",
            "continuous_external_charges": charges,
            "W_wall": "Phi_- * (S2^T S6 + S4^T S4/2)",
            "all_18_component_circle_rows": rows,
        },
        "scope": "A reduction of the classical structure group on the z00 tubular neighborhood. The mass action uses the inherited bulk representations. The rest of the displayed action passes the component circle weights, with full localized representations, compact gluing and the nonlinear quantum theory still subject to construction.",
    }


def rigid_vacuum(inputs, group):
    action = inputs["v90"]["charged_neutral_and_compensator_repair"]
    registry = action["operator_charge_registry"]
    invariants = action["vacuum"]["F_flat_relations"]
    require(invariants == ["Phi+ Phi-=v8^2", "Phi- B0^2/M*=vB^2", "X Xbar=vX^2"],
            "the three driver equations changed")
    plus, minus, b, X, Xbar, scale = sp.symbols("phi_plus phi_minus B0 X Xbar Mstar", nonzero=True)
    values = sp.Matrix([plus, minus, b, X, Xbar])
    products = sp.Matrix([plus * minus, minus * b**2 / scale, X * Xbar])
    jacobian = products.jacobian(values)
    minor = sp.factor(jacobian[:, [0, 2, 3]].det())
    gauge_kernel = sp.Matrix([
        [registry[name][charge] * value for charge in ("U1_8", "U1_X")]
        for name, value in zip(driver.VEVS, values)
    ])
    require(jacobian * gauge_kernel == sp.zeros(3, 2) and
            sp.factor(gauge_kernel[[0, 3], :].det()) == 80 * X * plus and
            minor == 2 * b * minus**2 * Xbar / scale,
            "the rigid F-flat tangent/gauge kernel changed")
    # Every allowed holomorphic term besides the driver terms has at least two
    # factors that vanish at the proposed vacuum.
    network = inputs["f102_driver"]["source_bound_operator_network"]
    for row in network:
        if (row["include_in_constant_tensor_system"] and row["operator_kind"] == "superpotential"
                and row["factors"][0] not in ("S8", "SB", "SX")):
            require(sum(name not in driver.VEVS for name in row["factors"]) >= 2,
                    "an omitted F-term has a nonzero linear source")
    m, A, B = sp.symbols("m A B", positive=True)
    d8 = sum(registry[name]["U1_8"] * v for name, v in
             zip(driver.VEVS, (A**2 / m**2, m**2, B / m, 1, 1)))
    polynomial = m**4 - B * m / 2 - A**2
    require(sp.expand(-m**2 * d8 / 8) == polynomial, "the rigid D-flat equation changed")
    slope = sp.diff(sp.expand(polynomial / m), m)
    require(slope.is_positive, "the positive radial D-flat equation is no longer monotone")
    I, O = sp.eye(3), sp.zeros(3)
    mass = minus * sp.BlockMatrix([[O, O, I], [O, I, O], [I, O, O]]).as_explicit()
    require(mass.det() == -minus**9 and mass * mass == minus**2 * sp.eye(9),
            "the diagonal singlet Hessian changed")
    weights = group["mass_bundle_action"]["diag_weights"]
    require([weights[name] - weights["theta"] for name in SINGLET_ORDER] == [0, 0, 0],
            "diagonal charges of the massive Weyl fermions changed")
    H = inputs["v102_route"]["finite_VEV_stabilizer"]["written_action_and_full_VEV_stabilizer"]
    require(H["stabilizer_order"] == 16 and H["Rtilde_preserved_by_all_five_proposed_VEVs"]
            and finite.quotient(finite.P265) == finite.quotient(
                finite.lift_element((1, 4, 2))
            ),
            "the known finite stabilizer changed")
    return {
        "positive_D_flat_radial_equation": str(polynomial),
        "derivative_of_divided_equation": str(slope),
        "rigid_solution": "A=|v8^2|, B=|Mstar vB^2|, m=|Phi_-|. Pick the unique positive root, |Phi_+|=A/m, |B0|^2=B/m and |X|=|Xbar|. The three product phases can be chosen independently.",
        "driver_Jacobian_rank": 3,
        "driver_Jacobian_minor": str(minor),
        "complexified_gauge_kernel_dimension": 2,
        "singlet_mass_rank": int(mass.rank()),
        "singlet_mass_determinant_identity_normalized_couplings": str(mass.det()),
        "finite_stabilizer_order_in_saved_group": H["stabilizer_order"],
        "scope": "Canonical rigid zero-mode F and D equations with a flat product and the displayed action. Curved wall supersymmetry, the full gauged quaternionic-Kahler equations and bulk source backreaction are separate requirements.",
    }


def mixed_anomaly_shadow(inputs, group):
    weights = group["mass_bundle_action"]["diag_weights"]
    vector = inputs["v70"]["vector_multiplet_zero_modes"]
    require(vector["V_zero_algebra"] == "u(2)+u(3)" and vector["V_zero_complex_dimension"] == 13,
            "the assumed light gauge algebra changed")
    action = inputs["v90"]["charged_neutral_and_compensator_repair"]
    old_higgs = action["corrected_compensator"]["doublet_mass_matrix"]
    require(old_higgs["left_null_light_Hu"] == ["M", "0", "-mu"] and
            old_higgs["right_null_light_Hd"] == ["0", "1", "0"],
            "the light Higgs pair differs from the frozen Hessian")
    theta = weights["theta"]
    require(weights["H_uA"] == weights["D"], "the light Hu mixing does not preserve the diagonal weight")
    require(all(weights[name] == theta for name in ("10", "5bar", "1", "H_uB", "H_dSigma")),
            "a previously neutral fermion has a new diagonal charge")
    require(weights["D"] + weights["Dbar"] == 2 * theta, "the massive pair has a diagonal chiral residue")
    light = [
        {"name": "color gaugino", "weight": theta, "2T3": 6, "2T2": 0},
        {"name": "weak gaugino", "weight": theta, "2T3": 0, "2T2": 4},
        {"name": "light up higgsino", "weight": weights["H_uA"] - theta, "2T3": 0, "2T2": 1},
        {"name": "light down higgsino", "weight": weights["H_dC"] - theta, "2T3": 0, "2T2": 1},
    ]
    coefficients = [sum(row["weight"] * row[key] for row in light) for key in ("2T3", "2T2")]
    vec_trace = [sum(row["dimension"] == dim for row in charged.VECTOR_SECTORS) for dim in (3, 2)]
    require(coefficients == [6, 2] and sp.Matrix([coefficients, vec_trace]).det() != 0,
            "the fixed universal trace test changed")
    return {
        "normalization": "Left Weyl coefficient sum q_L 2T, with 2T=1 for a fundamental and positive instanton-index sign.",
        "light_nonzero_contributions": light,
        "coefficient_order": ["SU(3)^2 U(1)_L", "SU(2)^2 U(1)_L"],
        "bare_light_spectrum_coefficients": coefficients,
        "mixed_coefficient_difference": coefficients[0] - coefficients[1],
        "Spin11_vector_trace_restriction_indices": vec_trace,
        "single_universal_Spin11_trace_can_cancel_both": False,
        "required_nonuniversal_contribution_color_minus_weak": coefficients[1] - coefficients[0],
        "invariant_finite_mass_block": "A nondegenerate mass identifies the finite fermion representation with its dual under the unbroken group. Trace q_L 2T changes sign under duality, so each such block has zero mixed coefficient.",
        "scope": "Conditional four-dimensional zero-mode anomaly for the displayed visible sector with this diagonal circle. It constrains the needed contribution from the complete compactification and inflow.",
    }


def frozen_square_gluing(inputs):
    """Check affine square-fiber gluing using the constructed subgroup."""
    source = inputs["v92_route"]["smooth_singlet_projectors"]
    matrices = source["source_derived_four_orbit_matrices"]
    A, U, V = (driver.matrix(matrices[name]) for name in ("A4", "U4", "V4"))
    images = [(A**k * U * A**(-k), A**k * V * A**(-k)) for k in range(4)]
    expected = [(U, V), (V, U.inv()), (U.inv(), V.inv()), (V.inv(), U)]
    require(images == expected and len({str(u) for u, _ in images}) == 4,
            "the physical translation monodromy in the four-orbit block changed")
    translation_words = ["U", "V", "U^-1", "V^-1"]
    compatibility = [
        {"geometric_rotation_power": rotation, "geometric_twist_factor_power": twist,
         "preserves_frozen_translation_lifts": images[rotation] == images[twist]}
        for rotation in range(4) for twist in range(4)
    ]
    return {
        "square_linear_gluing_scope": "Fixed square periods, a distinguished zero section and affine isometric fiber charts. Transitions on fields belong to the proposed reduced wall group.",
        "image_of_U_under_the_four_rotations": translation_words,
        "all_rotation_and_twist_checks": compatibility,
        "allowed_rotation_and_twist_powers": [[row["geometric_rotation_power"], row["geometric_twist_factor_power"]]
                                               for row in compatibility if row["preserves_frozen_translation_lifts"]],
        "consequence": "The four-orbit translation lifts distinguish the four rotations. Every factor of the proposed group other than A acts as a scalar on this flavor block. The geometric rotation must match the A power, which forces the additional L phase to be one on such transitions.",
        "more_general_compact_gluing_constructed": False,
    }


def build_report():
    inputs = load_inputs()
    group = diagonal_group(inputs)
    report = {
        "schema": "susy_v112_diagonal_wall_mass_covariance_v1",
        "version": "V112",
        "input_core_hashes": {key: value["core_sha256"] for key, value in inputs.items()
                              if isinstance(value, dict) and "core_sha256" in value},
        "normal_derivative_screen": derivative_screen(inputs),
        "odd_rank_global_spin_condition": theta_spin_reduction(),
        "diagonal_wall_group": group,
        "rigid_zero_mode_vacuum": rigid_vacuum(inputs, group),
        "conditional_mixed_anomaly": mixed_anomaly_shadow(inputs, group),
        "frozen_square_gluing": frozen_square_gluing(inputs),
        "terminal_decision": {
            "reduced_classical_z00_singlet_wall_action_constructed": True,
            "nonzero_rigid_singlet_mass_witness": True,
            "independent_normal_symmetry_repaired_on_all_backgrounds": False,
            "same_action_microscopic_parent_accepted": False,
            "full_localized_representations_and_compact_gluing_constructed": False,
            "full_quantum_anomaly_cancelled": False,
            "closed_gates": [],
        },
        "gate_ledger": {f"G{index}": "OPEN" for index in range(1, 9)},
        "artifact_hashes": {"generator_sha256": common.file_sha(Path(__file__)),
                            "test_sha256": common.file_sha(TEST_PATH)},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    group = report["diagonal_wall_group"]
    jets = report["normal_derivative_screen"]["H267"]["first_jet_dimensions_at_each_stratum_by_P265"]
    paragraphs = [
        "# V112 Covariant singlet masses on the reduced orbifold wall",
        "A diagonal normal and internal structure makes the two V93 mass operators covariant on the `z00` wall and its tubular orbifold neighborhood. The existing nine singlets have a rank-nine mass matrix in a rigid four-dimensional vacuum with the written field content. The determinant of an everywhere-invertible mass imposes a tangent spin structure. Extending the reduction through the compact orbifold and canceling its anomalies are open parts of G1–G8.",
        "## Normal derivatives in the frozen background",
        "The two missing factors have normal charge +1. The gauge-covariant holomorphic normal derivative supplies that character. The flat, zero-flux modes used for the mass and Higgs background are parallel, so its direct matrix elements on those profiles vanish. With a flat unitary connection on the smooth torus cover, integration by parts gives `4 ||D_z s||^2 = ||D_5 s||^2 + ||D_6 s||^2` for `D_z=(D_5-i D_6)/2`. Opposite faces cancel by unitary translation equivariance. Smooth equivariant fields include the fixed points on the cover. A bare gauge connection has an inhomogeneous shift, and the C4 and C2 fixed points have no invariant purely geometric tensor of normal weight one. [Groot Nibbelink and Hillenbach, sections 3.1–3.3](https://arxiv.org/pdf/hep-th/0602155) · [von Gersdorff, section 3.3](https://arxiv.org/pdf/hep-th/0612212)",
        "Local first derivatives of projected-out fields can survive. If the derivative has isotropy phase `rho`, the first jet comes from the scalar `rho^-1` eigenspace. The actual singlet projectors give "
        + str(jets["z00"]["even"] + jets["z00"]["odd"]) + " complex jet directions at each order-four stratum and "
        + str(jets["z10"]["even"] + jets["z10"]["odd"]) + " at each order-two stratum. The two parity-even directions at each stratum come from the partners of the two Phi modes and have `Rtilde` charge 2. The mass monomials already have the required charge 2, so their coefficient needs charge 0. The remaining singlet jets are parity odd.",
        "The Standard-Model singlet directions in the three vector hypers give jets in `A_+`, `B_-` and `C_+`. The first and third have external charge 6 and R charge 0. Neutralizing the broken `U(1)_X` charge forces equal net powers of `X` and `Xbar`, whose external charges then cancel. The other frozen VEVs carry external charges 8, −8 and 4. They cannot neutralize 6. The `B_-` jet has charge −4 and R charge 2. Thus a single existing hyper jet dressed by the frozen VEVs cannot serve as either coefficient while preserving the stated gauge and finite symmetries. This calculation concerns direct local overlaps and single-jet dressing. A deformed profile or exchange through massive compactification modes would require its own calculation.",
        "## The odd-rank mass requires a spin wall",
        "After selecting the existing N=1 R line, the map `[s,b,g,r,H3,H267,u] -> [s,b*r]` to `Spin^c(4)` sends each of the three frozen central kernel generators to the identity. Here `b` is the normal spin phase and `r` is the selected R phase. The superspace determinant line is `W=N tensor R_+^2` and satisfies `c1(W) mod 2 = w2(Twall)`. [Dai, section 2.3](https://web.math.ucsb.edu/~dai/book.pdf)",
        "An everywhere-nondegenerate W-valued symmetric mass on a complex rank-m bundle E gives `det(E)^2 ≅ W^m`. For odd m, the genuine line `det(E) tensor W^(-(m-1)/2)` squares to W, including its torsion data. Twisting the Spin^c structure by the inverse line gives a spin structure. This applies to the rank-three `S4` block and also to the full rank-nine mass, allowing mixing. On the nonspin `CP2` test wall with `N=O(1)` and trivial internal base bundles, the S4 determinant is a section of `O(3)`, so it must vanish somewhere. In general the mod-two determinant-zero class is `w2(Twall)` for odd rank. A transverse zero gives a codimension-two mass degeneracy.",
        "## A compatible group at the order-four wall",
        "Take a spin wall M and a Hermitian line L. Embed its circle into the inherited quotient by lifting a rotation of angle alpha with normal spin phase, R phase and external phase all equal to `exp(i alpha/2)`. The H3 positive roots are "
        + ", ".join(group["H3_positive_roots"]) + ". The H267 positive roots for the two Phi species and the three S species come from the verified V101 mass-compensating path. The endpoint at 2 pi is `KN*KS` and hence the identity in the quotient. The resulting theta weight is one, W has weight two, the Phi VEVs have weight zero and each S field has weight one. Those characters give the exact global meaning of the fixed mass matrices on this reduction.",
        "The frozen order-four lift A commutes with the transition group at `z00`. Its first three powers permute the four-orbit flavor block, while the other group factors act there by scalars. The normal projection and the noncentral action of `Rtilde^2` then exclude further product relations. The residual kernel of the tangent and gauge factors is exactly `(z11,-1)` in the Spin(11) and external circle factors. This gives a group acting on the inherited bulk representations over the normal disk of L modulo the frozen quarter rotation. At `z00`, A acts trivially on the mass fields and theta. Both operators also carry zero external gauge charge and the correct R phase. This constructs a classical mass tensor on the reduced wall bundle. The other written couplings pass the 18 diagonal component weight equations.",
        "For the compact square with frozen translation lifts, there is a further restriction. Affine square-fiber charts permit quarter rotations, and the four-orbit block sends U successively to V, U inverse and V inverse. A reduced transition can implement a rotation only if its A power implements that same rotation on the translations. The additional L phase on such transitions must therefore be one. A nontrivial geometric monodromy for L needs additional compact gluing data beyond this reduced group.",
        "## Rigid supersymmetric vacuum and anomaly requirement",
        "Let A and B denote the positive magnitudes of the first two fixed driver products, with the factor `Mstar` included in B. The three F equations give `|Phi_+|=A/m`, `|B0|^2=B/m` and the fixed `X Xbar` product, with `m=|Phi_-|`. Set `|X|=|Xbar|`. The external D equation becomes `m^4-B*m/2-A^2=0`. After division by positive m its left side is strictly increasing from minus to plus infinity. It has one positive root for every pair of positive products. The three driver derivatives have rank three and their two-dimensional kernel is exactly the two complex gauge directions. In the canonical rigid zero-mode truncation, identity normalized Yukawa matrices then give determinant `-Phi_-^9` and rank nine. The finite VEV stabilizer retains the locked parity and the independent R generator.",
        "In the displayed four-dimensional light spectrum, the diagonal circle charges the gluino and wino by +1 and each light higgsino by −1. The chiral matter fermions are neutral. The mixed coefficients, in fundamental instanton-index units, are 6 for `SU(3)^2` and 2 for `SU(2)^2`. The Spin(11) gauge trace shifts the two equally because the vector restricts to a triplet pair, a doublet pair and a singlet. The complete compactified determinant and inflow must therefore supply a color-minus-weak difference of −4. A finite set of fermions with an invariant, invertible mass is self-dual under the unbroken group and contributes zero to these two mixed coefficients. [Martin, sections 3.3 and 4.11](https://arxiv.org/abs/hep-ph/9709356)",
        "G1–G8 remain open. A complete action needs the remaining localized representations, compatible compact gluing, the nonlinear six-dimensional vacuum and the quantum anomaly calculation.",
        f"Certificate SHA-256 core `{report['core_sha256']}`.",
    ]
    return "\n\n".join(paragraphs) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write the JSON certificate and the Markdown report")
    args = parser.parse_args()
    report = build_report()
    if args.write:
        OUT_JSON.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8", newline="\n")
        OUT_MD.write_text(render_markdown(report), encoding="utf-8", newline="\n")
    print(json.dumps({"version": report["version"], "core_sha256": report["core_sha256"],
                      "closed_gates": report["terminal_decision"]["closed_gates"]}, indent=2))


if __name__ == "__main__":
    main()
