"""Exact smooth-lens probe of the frozen compensated D_R action."""

from fractions import Fraction
from itertools import combinations, product

import sympy as sp

import susy_v113_compact_wall_monodromy_audit as compact
from susy_v70_spin11_localized_parent_spin_flavor_completion_audit import VECTOR_SECTORS
from v92_c4_section_eta_certificate import (
    fermion_lens_test,
    multiplicities,
    tangent_lambda,
    u_wcs_relative_action,
)
from v103_locked_parity_quantum_boundary_audit import rp7_complex_xi


def charge_census(inputs, compact_lift):
    """Count complex halves after composing the actual gauge and flavor lifts."""
    old = inputs["v93_route"]["smooth_R_and_wall_mass_extension"]["old_smooth_bulk_R_extension"]
    A = old["A3_exponents_mod8"][:3]
    B = compact_lift["nonsinglet_relators"]["B_H3_exponents_mod8"]
    R = compact.matrix(old["flavor_D_H3"])
    scout = inputs["v91"]["quantized_scout"]
    charges = scout["bulk_vector_charge_magnitudes"]
    unit_phases = (1, sp.I, -1, -sp.I)
    require = compact.require
    require(len(A) == len(B) == len(charges) == 3 and R == sp.diag(-sp.I, -sp.I, -sp.I, sp.I, sp.I, sp.I),
            "the frozen H3 shifts changed")
    h3_shift = [
        unit_phases.index(compact.scalar_power(compact.ZETA, b-a+q) / R[i, i])
        for i, (a, b, q) in enumerate(zip(A, B, charges, strict=True))
    ]
    vector_weights = [
        -row["q_exp_mod4"] % 4 for row in VECTOR_SECTORS for _ in range(row["dimension"])
    ]
    h3 = multiplicities([shift + weight for shift in h3_shift for weight in vector_weights], 4)

    h267_charges = []
    for row in compact_lift["flavor_checks"]["all_H267_block_rows"]:
        power = row["charge_magnitude"] - 2 * row["Rtilde_flavor_exponent_mod4"]
        total = compact.projectors.clean(
            compact.matrix(row["D_flavor_plus"]) * compact.scalar_power(compact.ZETA, power)
        )
        require(total.is_diagonal() and total.rows == row["hypermultiplets_per_copy"],
                "the saved H267 compensated matrix is not a diagonal complex-half lift")
        h267_charges.extend(
            [unit_phases.index(total[j, j]) for j in range(total.rows)] * row["copies"]
        )
    h267 = multiplicities(h267_charges, 4)
    hyper = [x + y for x, y in zip(h3, h267, strict=True)]
    vector = multiplicities([a+b for a, b in combinations(vector_weights, 2)] + [0], 4)
    require(scout["H_V_T"] == [sum(hyper), sum(vector), 1], "the smooth fermion census differs from V91")
    require((h3_shift, h3, h267, hyper, vector) ==
            ([1, 0, 3], [11, 6, 10, 6], [243, 0, 16, 8], [254, 6, 26, 14], [26, 5, 20, 5]),
            "the frozen D_R eigenspaces changed")
    return {
        "H3_compensated_hyper_shifts": h3_shift,
        "H3_complex_half": h3,
        "H267_complex_half": h267,
        "hyper": hyper,
        "vector": vector,
        "hyper_minus_vector": [h-v for h, v in zip(hyper, vector, strict=True)],
    }


def build_smooth_lens(inputs, compact_lift):
    """Evaluate the ordinary spin lens and the involutive subgroup with fixed U."""
    require = compact.require
    require(compact_lift["full_cover_power_and_relator_bits"]["D4"] == [0, 0, 1, 0, 0, 0, 1]
            and compact_lift["R_compensated_variant"]["independent_internal_C4_D_R"],
            "compensated fourth power does not descend through KS")
    spin = inputs["v70"]["genuine_spin_lift"]
    require(spin["lifts"]["qhat"] == "product_(a=1..5) exp(pi B_a/4)"
            and spin["exact_relations"]["qhat_fourth"] == "-1",
            "the Spin(11) cocharacter endpoint changed")
    census = charge_census(inputs, compact_lift)
    lens_rows = [fermion_lens_test(census, 4, shift) for shift in (0, 2)]
    # MM F.1 specializes to the three factors 1/(16 sin^4(pi*j/4)).
    fixed_point_factors = (Fraction(1, 4), Fraction(1, 16), Fraction(1, 4))
    real_character = (1, 0, -1, 0)
    for row in lens_rows:
        shift = row["spin_shift"]
        direct = [
            sum(factor * (real_character[(j*(charge+shift)) % 4]-real_character[(j*shift) % 4])
                for j, factor in enumerate(fixed_point_factors, 1)) / 4
            for charge in range(4)
        ]
        require(direct == [Fraction(value) for value in row["reduced_complex_Dirac_xi_by_charge"]],
                "the direct fixed-point eta sum differs from the V92 polynomial")
        row["direct_MM_F1_reduced_weights"] = [str(value) for value in direct]
    bare = [Fraction(row["MM_bare_fermion_phase_exponent_mod1"]) for row in lens_rows]
    require(bare == [Fraction(1, 16), Fraction(9, 16)], "the D_R lens eta phase changed")

    source = inputs["v103_route"]["locked_parity_quantum_boundary"]["ordinary_even_U_WCS_boundary"]["frozen_data"]
    a, b = source["a"], source["b"]
    topology = inputs["v91"]["finite_G8_topology"]
    tau = topology["new_scout_tau_mod4"]
    require((a, b, tau) == ([2, 2], [2, -1], [0, 2])
            and topology["fixed_connected_coefficient"] == "-b*lambda_c"
            and source["lattice"] == "U with Omega=[[0,1],[1,0]]",
            "the frozen ordinary tensor data changed")
    # First compute the integral coefficient on the continuous cocharacter.
    # This avoids dividing a torsion Pontryagin class by two.
    gauge_plane_weights, determinant_weight = [-1]*5, 1
    half_p1_minus_det_square = (sum(w*w for w in gauge_plane_weights) - determinant_weight**2) // 2
    frozen_gauge = [(-bi*half_p1_minus_det_square + ti) % 4 for bi, ti in zip(b, tau, strict=True)]
    tangent = [tangent_lambda(4, shift) for shift in (0, 2)]
    require(frozen_gauge == [0, 0] and tangent == [2, 2], "the frozen gauge or tangent class changed")
    actions = {
        u_wcs_relative_action(4, (g1, g2), gravity=(2, 2), linking_sign=sign)
        for g1, g2, sign in product(range(4), range(4), (1, -1))
    }
    require(actions == {Fraction(k, 4) for k in range(4)}
            and all((value-action) % 1 for value in bare for action in actions),
            "an ordinary even-U degree-four refinement unexpectedly cancels")

    # Restrict C4 to its square. The odd charges become the nontrivial C2 line.
    odd = census["hyper_minus_vector"][1] + census["hyper_minus_vector"][3]
    rp7 = [(-odd*(rp7_complex_xi(1, shift) - rp7_complex_xi(0, shift))) % 1 for shift in (0, 1)]
    require(odd == 10 and rp7 == [Fraction(5, 8), Fraction(3, 8)]
            and all((value-action) % 1 for value in rp7 for action in (Fraction(0), Fraction(1, 2))),
            "the square-subgroup smooth probe changed")
    return {
        "category": "Closed smooth ordinary Spin x C4_D_R with the actual compensated gauge and flavor matrices. The result constrains completions admitting this smooth restriction.",
        "normal_split": "S7 in H^2 with deck left multiplication by i. The right quaternionic fields x i and x j are orthonormal tangent fields invariant under the deck action. They frame a trivial normal two-plane downstairs. Any of the two total spin lifts induces Spin(5) on its complement with the framed Spin(2) normal lift.",
        "lens_is_realized_as_a_frozen_compact_torus_orbifold_family": False,
        "internal_lift": "D_R closes only modulo the original KS. The normal and R phases cancel, so its finite flat lift is independent of the spin structure. The actual flavor matrices preserve the six-dimensional symplectic reality.",
        "complex_half_census": census,
        "eta_tests": lens_rows,
        "eta_convention": "V92 Monnier–Moore vector-minus-hyper chirality. Each complex half represents one half of the quaternionic trace. Neutral gravity and tensor determinant terms cancel in the same-manifold holonomy ratio.",
        "gauge_projection": {
            "generator": "[qhat^-1,zeta] in determinant-mu4 G8",
            "cocharacter_vector_weights": gauge_plane_weights,
            "cocharacter_determinant_weight": determinant_weight,
            "lambda_c_coefficient": half_p1_minus_det_square,
            "derivation": "The continuous path has angles minus theta in all five planes and external phase exp(i theta/2). At 2 pi the two signs form KS. Its free pullback gives (p1-c1(det)^2)/2=2u^2 before restriction.",
        },
        "ordinary_wcs": {
            "source_a": a, "source_b": b, "source_tau": tau,
            "frozen_flat_gauge_class_mod4": frozen_gauge,
            "flat_lift": "H^3(L7_4;R)=0, so a zero characteristic flat degree-four class vanishes as a differential class.",
            "tangent_lambda_mod4_both_spin_lifts": tangent,
            "relative_frozen_WCS_exponent_mod1": "0",
            "all_possible_exponents_mod1": [str(action) for action in sorted(actions)],
            "any_matching_refinement": False,
        },
        "square_subgroup_RP7": {
            "odd_hyper_minus_vector": odd,
            "bare_exponents_mod1": [str(value) for value in rp7],
            "ordinary_WCS_exponents_mod1": ["0", "1/2"],
            "any_matching_refinement": False,
        },
        "exclusion_scope": "With tensor lattice U and its standard action, ordinary integral degree-four source refinements and terms supported only on orbifold fixed strata cannot cancel this smooth restriction. An independent invertible response, changed microscopic fields or a theory with a smaller domain needs a separate analysis.",
    }
