"""Continuous and finite anomalies of wall fields charged under the determinant-root kernel."""

from fractions import Fraction
from itertools import product

from v122_split_flat_character import reduce_split_flat_character


def signed_moments(weights):
    """Linear and cubic determinant moments, with negative charges kept signed."""
    return [sum(weights), sum(q**3 for q in weights)]


def tagged_root_retune(tagged_pair, shift):
    """Shift opposite odd-tag lines on the connected determinant double cover."""
    if ([row[1:] for row in tagged_pair] != [[1, 1], [3, 1]]
            or sum(row[0] for row in tagged_pair) != 2):
        raise ValueError("expected the V123 opposite-tag pair of determinant weight sum two")
    old = [2*row[0] for row in tagged_pair]
    new = [old[0]+shift, old[1]-shift]
    old_linear, old_cubic = signed_moments(old)
    linear, cubic = signed_moments(new)
    level = Fraction(cubic-old_cubic, 6)
    if linear != old_linear or level != 2*shift*(shift+old[0]-old[1]):
        raise ValueError("connected moment expansion failed")

    def finite_coordinates(exponents):
        return list(reduce_split_flat_character(
            [(q, r, p, 1) for q, (_, r, p) in zip(exponents, tagged_pair, strict=True)]))

    before, after = finite_coordinates(old), finite_coordinates(new)
    if after != before:
        raise ValueError("the root retune altered a finite horizontal eta coordinate")
    return {
        "shift": shift, "old_cover_weights": old, "new_cover_weights": new,
        "physical_determinant_weights": [str(Fraction(q, 2)) for q in new],
        "root_kernel_acts_nontrivially": bool(shift % 2),
        "old_linear_cubic": [old_linear, old_cubic], "new_linear_cubic": [linear, cubic],
        "old_and_new_finite_coordinates": [before, after],
        "induced_cubic_level_in_r": int(level), "required_inverse_level_in_r": -int(level),
        "induced_CP3_period_in_unit_h_mod_one": str(level / 8 % 1),
    }


def lens_wall_sum(amplitudes, comparison, source=(0, 0), literal_primitive=False):
    """Finite integral on RP³×S¹. K is in the basis (b³,b²t), a root in (b,t)."""
    ls, lt = comparison
    kb3, kb2t = source
    total = Fraction(0)
    for spatial, temporal in product(range(2), repeat=2):
        exponent = temporal*kb3 + spatial*kb2t
        if literal_primitive:
            # (ls*b + lt*t)^3 = ls*b³ + ls*lt*b²t in F2[b,t]/(b⁴,t²).
            exponent += temporal*ls + spatial*ls*lt
        value = amplitudes[(spatial ^ ls, temporal ^ lt)]
        total += (-1)**(exponent % 2)*value
    return total/2


def spatial_gauss_test():
    # An illustrative finite Fock trace with two massive odd oscillators in
    # each spatial sector, energy weights chosen to test a nonconstant measure.
    weights = [(Fraction(1, 2), Fraction(1, 3)), (Fraction(1, 4), Fraction(1, 5))]
    amplitudes = {}
    for spatial, (x, y) in enumerate(weights):
        for temporal in range(2):
            sign = (-1)**temporal
            amplitudes[(spatial, temporal)] = (1+sign*x)*(1+sign*y)
    neutral = lens_wall_sum(amplitudes, (0, 0))
    reindexed = lens_wall_sum(amplitudes, (1, 0))
    with_inflow = lens_wall_sum(amplitudes, (1, 0), literal_primitive=True)
    if neutral != reindexed or not neutral > with_inflow > 0:
        raise ValueError("the two root prescriptions or positive Fock test changed")
    return {
        "test_background": (
            "RP³_space x S¹_thermal, trivial determinant with fixed trivialization and constant "
            "mass, p_eff=0 and rho trivial, a singly decorated sector. The four roots are "
            "s b + t c for primitive spatial b and temporal c. The spatial comparison is lambda=b."
        ),
        "root_reindex_only": (
            "Assume compatible lines for the determinant amplitudes F(R) so the added comparison "
            "sign replaces F(R) by F(R+lambda). The V121 weight (-1)^integral ell K, with "
            "K=AC+p_eff³ fixed, changes by the common sign (-1)^integral lambda K when the "
            "roots are permuted by lambda. Its absolute four-wall compensator is the same "
            "sign. This gives an exact equality of weighted sums under those identifications "
            "and composes by additivity in lambda. It does not identify the residual anomaly "
            "on nonliftable physical backgrounds."
        ),
        "literal_inflow_primitive": (
            "On the four-wall including the V125 weight (-1)^integral ell lambda³ supplies "
            "the residual H lambda³ inflow. At lambda=b the factor is (-1)^t, since "
            "integral c b³=1. After reindexing the spatial root, integration over temporal "
            "holonomy selects the odd kernel-charge states. At lambda=0 it selects the even "
            "states. This is a change in the Gauss constraint with fixed physical parity."
        ),
        "massive_thermal_result": (
            "With an ordinary even vacuum in each spatial sector, the isolated positive-mass "
            "vectorlike Dirac Fock trace with kernel involution inserted equals a positive "
            "vacuum weight times product_j(1-exp(-beta E_j)). The compact smooth spatial "
            "Dirac spectrum grows with finite heat trace; m>0 excludes a factor zero and "
            "the product converges to a strictly positive value. One-particle states also "
            "give strictly positive odd thermal weight. Thus sum_s Z_even,s > sum_s Z_odd,s "
            "> 0 at finite temperature. Free positive-mass odd scalars add factors "
            "(1+exp(-beta E_j))^-1 to the inserted trace and preserve its sign. This is a "
            "fixed-spectator thermal test; it presupposes the displayed vacuum phases and "
            "no other projection, invertible response, or inflow giving an additional charge."
        ),
        "finite_Fock_illustration": {
            "oscillator_weights_in_two_spatial_sectors": [[str(x), str(y)] for x, y in weights],
            "zero_comparison": str(neutral), "spatial_comparison_by_reindexing": str(reindexed),
            "spatial_comparison_with_literal_inflow": str(with_inflow),
        },
    }


def build_determinant_root_charge(v123, v127):
    parent = v123["conditional_wall_packets"]
    previous = v127["tagged_wall_pair"]
    sites = {}
    for site, packet in parent["packet_data"].items():
        rows = packet["left_Weyl_weights_k_r_p"]
        moments = signed_moments([row[0] for row in rows])
        tagged = sorted((row for row in rows if row[1] % 2), key=lambda row: row[1])
        if moments != packet["linear_cubic_moments"] or tagged != previous["pairs"][site]["weights_k_r_p"]:
            raise ValueError("V123 and V127 disagree on a sourced wall packet")
        # Each finite-coordinate polynomial on the cover is periodic in q
        # modulo eight, including binom(q,2) modulo two. This checks a full period.
        for shift in range(8):
            tagged_root_retune(tagged, shift)
        example = tagged_root_retune(tagged, 1)
        sites[site] = {
            "actual_physical_moments": moments,
            "actual_cover_moments": signed_moments([2*row[0] for row in rows]),
            "tagged_pair_at_j_one": example,
            "full_packet_new_cubic_mod8_with_arbitrary_even_spectators": sum(example["new_cover_weights"]) % 8,
            "fixed_cubic_mod8": (8*moments[1]) % 8,
        }
    residue_table = [q**3 % 8 for q in range(8)]
    if residue_table != [q if q % 2 else 0 for q in range(8)]:
        raise ValueError("unexpected cube parity")
    choices = []
    for selected in previous["solutions"]:
        sectors = {}
        for sector, active in previous["active_packets"].items():
            charged = [site for site in active if site in selected]
            residue = sum(sites[s]["full_packet_new_cubic_mod8_with_arbitrary_even_spectators"]
                          for s in charged) % 8
            sectors[sector] = {"selected_active_sites": charged, "cubic_residue_mod8": residue,
                               "fixed_cubic_obstructed_by_mod8": residue != 0}
        choices.append({"selected_sites": selected, "sectors": sectors})
    return {
        "category": (
            "Ordinary common determinant line on the marked branch, other connected directions "
            "held at the V120 reference embedding. Its square root R maps by z -> z². Original "
            "line of weight k pulls back to weight 2k, so the automorphism -1 acts trivially. "
            "A field of odd root charge changes the connected Lie algebra charge."
        ),
        "actual_packets": sites, "sector_choices": choices, "cube_residue_table": residue_table,
        "integer_no_go": (
            "The fixed Higgs coefficient has weight -4 on R. An odd pair admitting its cross mass "
            "has q1+q2=4. Each odd q obeys q³=q modulo 8, while every even cube vanishes modulo 8. "
            "The whole pair contributes cubic residue four on the cover. Arbitrarily retuned even "
            "spectators, signed multiplicities of even lines, and odd vectorlike additions cannot "
            "supply residue four. With a single such pair in either singly decorated sector, "
            "preserving the inherited local cubic by these retunes alone is impossible."
        ),
        "odd_spectator_constraint": (
            "Cancellation by additional kernel-odd matter requires its signed sum of root weights "
            "to be 4 modulo 8. This is its net sphere index at unit root flux. A separate ordinary "
            "sign-preserving mass purporting to gap that new chiral sector everywhere is obstructed "
            "there. Mixing it with the original odd fields changes the block tested in V128."
        ),
        "quantized_cover_inverse": (
            "At arbitrary odd j the cover shifts are +j,-j. All six normalized V122 coordinates "
            "are unchanged. The induced local density is 2j(j+2(k1-k2)) r³, where r=c1(R), "
            "and there is no linear mixed gravitational change. Its negative is an integral "
            "differential cup Chern-Simons theory on the root cover. Every term in "
            "(rhat+mhat)^3-rhat^3 contains the flat sign mhat of order two. The even level "
            "annihilates this difference as a differential character on closed products and "
            "general lifted backgrounds with an actual flat sign comparison. This establishes "
            "a candidate response on the cover; boundary transport still requires a line law."
        ),
        "pure_cubic_descent_test": (
            "With h=2r the induced density has physical coefficient j(j+2(k1-k2))/4. The pair "
            "differences at the three sites are 0 or -4, so every odd retune has fractional "
            "period 1/4 on spin CP³ with unit h and all auxiliary finite and normal data trivial. "
            "That determinant does not lift there. An independent ordinary spin response on all "
            "physical lines with this same curvature polynomial cannot realize the cover term."
        ),
        "spatial_Gauss_test": spatial_gauss_test(),
        "bare_root_action_supplies_selective_sign_with_original_charges": False,
        "cover_inverse_restores_changed_pair_local_and_normalized_finite_anomalies_on_lifts": True,
        "microscopic_equivariant_descent_or_gates_closed": False,
    }
