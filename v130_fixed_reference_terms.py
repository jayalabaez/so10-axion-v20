"""Flat fixed-section deformations on the marked V129 spin-cover family."""

from fractions import Fraction
from itertools import product


SITES = ("z00", "z11", "z10")
SECTORS = ("A0_T0", "A0_T1", "A1_T0", "A1_T1")


def lens_pairings(order, root_weight, flux=1):
    """Positive linking on L(order,1) and determinant flux on the sphere."""
    if order <= 0 or order % 2 or 8 * root_weight % order:
        raise ValueError("expected an even lens order and an order-dividing-eight flat root")
    root_square = Fraction(flux * root_weight**2, order) % 1
    return root_square, (4 * root_square) % 1


def section_pattern(levels, active_sites, turn):
    """Unit physical-stratum normalization, with levels in the stated site order."""
    if len(levels) != len(SITES):
        raise ValueError("expected one level per physical stratum")
    by_site = dict(zip(SITES, levels))
    return tuple(str(sum((turn * by_site[s] for s in active_sites[key]), Fraction(0)) % 1)
                 for key in SECTORS)


def fourth_root_obstruction():
    """Detect the lens bordism relation without assuming a particular even Brown value."""
    # eta = xi(D_M)-xi(D_1) for the spin structure from the even Euler disk.
    # Its value is one half the relative rational square of an extending line.
    lens_eta, rp_eta = Fraction(1, 16), Fraction(1, 4)
    bound = 8 * 2 * 2   # AHSS pieces H_3(BC8;Z), H_2 and H_1(BC8;F2)
    image_sizes = []
    for brown in (0, 2, 4, 6):
        # Odd-spin T2 times S1 carrying the primitive character has eta zero
        # (the two chiral zero modes cancel), and Smith invariant 4 Arf = 4.
        detected = {((k*lens_eta) % 1, (k*brown + 4*torus) % 8)
                    for k in range(16) for torus in (0, 1)}
        image_sizes.append(len(detected))
        if len(detected) != bound or ((4*lens_eta) % 1, (4*brown) % 8) != (rp_eta, 0):
            raise ValueError("the eta and Smith Brown invariants failed to detect the relation")
    root_on_trivial, _ = lens_pairings(2, 0)
    root_on_sign, _ = lens_pairings(2, 1)
    root_on_lens, target = lens_pairings(8, 1)
    return {
        "spin_bordism_group_under_test": "Omega_3^Spin(BC8)",
        "AHSS_order_upper_bound": bound,
        "joint_eta_ABK_image_sizes_for_even_lens_ABK": image_sizes,
        "eta_turns_L8_RP3_bounding_spins": [str(lens_eta), str(rp_eta)],
        "brown_parity_reason": (
            "For alpha the mod-two part of a C8 character, alpha^2=Sq^1(alpha)=0 "
            "since it lifts to C4. ABK(PD alpha) mod two pairs w1^2 on that "
            "surface, hence equals the integral of alpha^3. On RP3 with "
            "holonomy 4 the mod-two part vanishes identically."),
        "faithfulness_argument": (
            "Eta of sixteen lens multiples distinguishes sixteen residues. "
            "Adding S1 times odd-spin T2 leaves eta fixed and changes ABK by four. "
            "These 32 pairs attain the AHSS upper bound. Four times the lens "
            "therefore equals the RP3 sign-root witness in spin bordism."),
        "bordism_relation": "[RP3, holonomy 4] = 4 [L(8,1), holonomy 1] in spin bordism of BC8",
        "candidate_c_m_squared_turns_L8": str(root_on_lens),
        "fourth_power_turns_L8": str(target),
        "candidate_c_m_squared_RP3_trivial_and_sign_root_turns":
            [str(root_on_trivial), str(root_on_sign)],
        "root_independent_fourth_root_of_B_on_spin_lifted_family": False,
        "proof": (
            "Cross the bordism relation with the unit determinant sphere. On RP3 "
            "the sign and trivial roots square to the same trivial plane, and the "
            "trivial-root background bounds since Omega_3^Spin(pt)=0. A "
            "root-independent bordism character has fourth power +1 on the "
            "primitive lens. B has value -1 there. This rules out dividing B "
            "by four on these data. An additional field or a change of the "
            "prescribed orbifold action requires its own comparison."),
    }


def build_fixed_reference_terms(v129, v116):
    probe = v129["combined_spin_refinement"]["normal_reference_lens8_times_sphere"]
    normalization = v116["seven_dimensional_response"]
    degree = normalization["normal_degree_of_coarse_pullback"]
    if (degree != 4 or normalization["orbifold_weighted_WCS_evaluation_identified"]
            or normalization["coarse_pointwise_normal_map"] != "w=z^4"):
        raise ValueError("the V116 normalization hypotheses have changed")
    active = {key: tuple(probe["sectors"][key]["active_packet_turns_by_site"]) for key in SECTORS}
    _, flat_turn = lens_pairings(8, 1)
    assignments = {"".join(map(str, levels)): section_pattern(levels, active, flat_turn)
                   for levels in product((0, 1), repeat=len(SITES))}
    retained = tuple(probe["sectors"][key]["option_retaining_Q_reference_turns"] for key in SECTORS)
    q_levels = {s: Fraction(probe["Q_reference_turns_by_site"][s])/flat_turn for s in SITES}
    if (list(q_levels.values()) != [0, 1, 1] or assignments["011"] != retained
            or assignments["100"] != retained or len(set(assignments.values())) != 4):
        raise ValueError("V129 active sites or lens reference phases have changed")
    return {
        "site_order": list(SITES), "sector_order": list(SECTORS),
        "generator": "B = integral_Y c x^2, where x is the flat differential Chern class of the raw marked plane N0",
        "domain": "Closed smooth spin five-manifolds with determinant L and marked flat C4 plane admitting a flat C8 root; c=c1(L), x=2m in differential cohomology.",
        "ordinary_integral_cup_subgroup": {
            "basis": ["A = integral_Y c^2 x", "B = integral_Y c x^2"],
            "group": "Z2 x Z2",
            "proof": (
                "Among degree-six integral monomials containing x, x^3=8m^3=0 "
                "and 2 c x^2=8 c m^2=0. Twice A is one half the mod-two "
                "number integral r2(t) r2(c)^2. By Cartan and Sq^1 r2(c)=0 this "
                "is Sq^2(r2(t) r2(c)), which pairs to zero by the spin Wu "
                "formula. Two independent witnesses give the stated orders."),
            "A_B_turns_S1_times_two_S2": [str(Fraction(2,4)), "0"],
            "S1_test": "Primitive raw quarter-turn along S1; determinant c=sum of the two sphere generators.",
            "A_B_turns_L8_times_S2": ["0", str(flat_turn)],
            "scope": "Integral cup monomials in c and x on the stated family. Other classes and spin eta operations can supply additional characters.",
        },
        "site_levels_to_sector_turns_on_lens": {k:list(v) for k,v in assignments.items()},
        "kernel_levels_on_lens": sorted(k for k,v in assignments.items() if not any(Fraction(s) for s in v)),
        "levels_reproducing_V129_retained_lens_option": sorted(k for k,v in assignments.items() if v == retained),
        "distinct_sector_patterns_on_lens": len(set(assignments.values())),
        "marked_unit_defect": (
            "Place B at z00 when its packet is active. On the test lens this "
            "gives precisely the retained V129 sector signs. The coefficient is "
            "new action data. B vanishes at t=0 and cancels from comparisons "
            "with fixed (c,t), and it contributes no local curvature polynomial."),
        "pushforward": {
            "marked_coarse": "An oriented unit Thom push along the physical z00 section, using the marked plane on its base, evaluates B once.",
            "uniformizing_normal_degree_at_z00": degree,
            "coarse_pullback_turns_at_z00": str(degree*flat_turn % 1),
            "marked_Borel": "For a torus fibration over Y x BC4, an independently installed unit equivariant Thom term has p_! j_! = 1. Pulling the base result to Y gives B. The vertical inertia contributes its own generator to the full Borel normal line.",
            "weighted_orbifold_WCS_identified": False,
        },
        "fourth_root_obstruction": fourth_root_obstruction(),
        "derived_for_prescribed_six_dimensional_action": False,
        "references": ["https://arxiv.org/abs/math/0211216", "https://arxiv.org/abs/1406.7329",
                       "https://arxiv.org/abs/1812.11959"],
    }
