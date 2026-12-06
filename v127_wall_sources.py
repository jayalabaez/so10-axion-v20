"""Flat tensor sources and tagged wall pairs on the marked comparison tests."""

from fractions import Fraction
from itertools import product
import math

from v125_round_bulk_eta import round_product_xi


SITES = ("z00", "z10", "z11")
BITS = (0, 1)


def linking_sign(left, right):
    """Linking in the ordered basis (u h, u t) on RP³ × S² × S²."""
    return (-1) ** ((left[0]*right[1] + left[1]*right[0]) % 2)


def tensor_test(v116, v119, comparison):
    sources = v119["prescribed_smooth_and_split_response"]["inherited_connected_Y"]
    if sources != ["-2*ell - 60*h**2 + lambda", "ell - 18*h**2 + lambda"]:
        raise ValueError("the inherited connected tensor sources changed")
    degree = v116["seven_dimensional_response"]["normal_degree_of_coarse_pullback"]
    if degree != 4:
        raise ValueError("the z11 coarse normal degree changed")
    rows = []
    for left, right in product(product(BITS, repeat=2), repeat=2):
        rows.append({"left": list(left), "right": list(right), "phase": linking_sign(left, right)})
    sectors = {}
    for name, item in comparison["sector_coefficients"].items():
        d = item["z11_activation"]
        sign = linking_sign((d, 0), (0, d))
        if sign != (-1)**(item["coefficient_of_lambda_normal_eta_mod4"]//2):
            raise ValueError("the tensor product disagrees with the parent on the unit-flux test")
        sectors[name] = sign
    return {
        "domain": "ordinary oriented coarse product X=Y x S² with unit point Thom class t; marked sectors",
        "frozen_connected_sources": sources,
        "candidate_flat_source_shifts": ["d h m", "d t m"],
        "symbols": "m is the flat differential sign line, u=beta_2(lambda); H=r2(h); d is z11 activation",
        "relative_exponent_mod_one": "d/2 integral_Y lambda (H r2(pi_!Y2) + r2(j*Y1) + H lambda^2)",
        "probe": "RP³ x S²_h x S²_t; primitive b on RP³, unit h,t; E_w=L+1, E_c=1³",
        "original_integral_characteristic_classes": [[0, 0], [0, 0]],
        "torsion_basis": ["u h", "u t"],
        "linking_matrix_in_turns": [["0", "1/2"], ["1/2", "0"]],
        "all_ordered_source_characteristic_shifts": rows,
        "negative_phases": sum(row["phase"] == -1 for row in rows),
        "sectors_unit_flux": sectors,
        "supported_coarse_Thom_pullback_degree": degree,
        "pulled_back_flat_Thom_shift_coefficient_mod2": degree % 2,
        "orbifold_tensor_action_derived": False,
    }


def packet_test(v116, v123, comparison):
    packets = v123["conditional_wall_packets"]
    pairs = {}
    for site in SITES:
        fields = packets["packet_data"][site]["left_Weyl_weights_k_r_p"]
        pair = sorted((row for row in fields if row[1] % 2), key=lambda row: row[1])
        if [row[1:] for row in pair] != [[1, 1], [3, 1]] or sum(row[0] for row in pair) != 2:
            raise ValueError("the conjugate finite tags or the determinant-weight sum changed")
        shifts = []
        for common_sign in BITS:
            turns = sum(round_product_xi(k, 1-common_sign) - round_product_xi(k, common_sign)
                        for k, _, _ in pair) % 1
            if turns != Fraction(1, 2):
                raise ValueError("the rank-one sign fails the independent round-product test")
            shifts.append(str(turns))
        pairs[site] = {"weights_k_r_p": pair, "Euler_coefficient_L_exponent": pair[0][0]-1,
                       "probe_exponents_at_both_common_signs": shifts}
    active = {name: row["active_quotient_packets"] for name, row in packets["four_quotient_sectors"].items()}
    wanted = {name: item["z11_activation"] for name, item in comparison["sector_coefficients"].items()}
    assignments = []
    for selection in product(BITS, repeat=len(SITES)):
        chosen = [site for site, bit in zip(SITES, selection, strict=True) if bit]
        response = {name: sum(site in chosen for site in retained) % 2 for name, retained in active.items()}
        assignments.append({"twisted_sites": chosen, "sector_bits": response, "matches": response == wanted})
    winding = v116["rigid_vortex_constraints"]
    winds = dict(zip(winding["winding_field_order"], winding["unit_B0_joint_winding"], strict=True))
    return {
        "domain": "V123 conditional independent-spin packets, flat marked normal geometry",
        "pairs": pairs, "site_order": list(SITES), "active_packets": active, "target_bits": wanted,
        "site_assignments": assignments,
        "solutions": [row["twisted_sites"] for row in assignments if row["matches"]],
        "mass_coefficient": "Phi_- B0 / M_* on z11",
        "determinant_exponents_of_coefficient": [-4, 2],
        "unit_vortex_winding_of_coefficient": winds["Phi_-"] + winds["B0"],
        "selective_comparison_sign_derived_from_original_lift": False,
    }


def mass_obstruction(pairs):
    """Compare the round eta of an odd Weyl block with its mass determinant line."""
    per_unit = round_product_xi(1, 1) - round_product_xi(1, 0)
    residues = []
    for k in range(4):
        residues.append({"K_mod4": k, "turns_mod_one": str((k*per_unit) % 1),
                         "mass_determinant_degree_mod8": (-2*k) % 8})
    blocks = {}
    for site, pair in pairs.items():
        weight = sum(k for k, _, _ in pair["weights_k_r_p"])
        blocks[site] = {"odd_block_c1_degree_on_sphere": weight, "mass_determinant_degree": -2*weight}
    return {
        "category": "finite complex 4d Weyl blocks; scalar bilinear masses even under the comparison sign; arbitrary integer weights and mixing within each sign block",
        "test": "RP³ x S²; other finite twists trivial; unit determinant flux on S²",
        "turns_per_unit_of_odd_block_first_chern_number": str(per_unit),
        "all_charge_residues": residues,
        "mass_determinant_bundle": "(det E_odd^*)^2",
        "V123_odd_blocks": blocks,
        "everywhere_nonsingular_mass_and_probe_minus_sign_compatible": False,
    }


def composite_mass_divisor(z11_pair, coefficient_weights):
    """Smooth product section on CP¹, pulled back across the round RP³."""
    k1, k2 = (row[0] for row in z11_pair["weights_k_r_p"])
    coefficient_degree = sum(coefficient_weights)
    if coefficient_degree != -2 or k1+k2+coefficient_degree != 0:
        raise ValueError("the singlet mass no longer lies in the inverse square")
    # Take a conjugate quartic and a holomorphic quadratic, with disjoint
    # simple zeros. A complex conjugation reverses the local real orientation.
    sheets = [1 if degree > 0 else -1 for degree in coefficient_weights for _ in range(abs(degree))]
    positive_sheet = round_product_xi(1, 1)-round_product_xi(1, 0)
    divisor_eta = sum(sheets)*positive_sheet
    return {
        "mass_line_degree": coefficient_degree, "normal_spin_root": "L^-1",
        "Euler_factor": "L^-1 - L",
        "comparison_eta_identity": "xi_Y(change) = -xi_Zs((Lambda-1) V) mod 1",
        "V_determinant_weight": k1-1,
        "sphere_simple_zero_orientations": sheets,
        "divisor_eta_in_turns": str(divisor_eta),
        "pushed_relative_exponent_mod_one": str((-divisor_eta) % 1),
        "dynamical_defect_spectrum_derived": False,
    }


def free_pair_test(cutoff=3):
    """Thermal spin circle and three equal spatial circles, all of unit length, mass one."""
    if cutoff < 1:
        raise ValueError("use a positive shell cutoff")
    terms = []
    for n in product(range(-cutoff, cutoff+1), repeat=3):
        energy = math.sqrt(1 + 4*math.pi**2*sum(k*k for k in n))
        terms.append(2*math.atanh(math.exp(-energy)))
    partial = math.fsum(terms)
    # Each omitted cube shell has 24k²+2 points and E >= 2 pi k.
    s = cutoff + 1
    q = math.exp(-2*math.pi)
    geometric = (24*(s*s/(1-q) + 2*s*q/(1-q)**2 + q*(1+q)/(1-q)**3) + 2/(1-q))
    tail_bound = 2*q**s*geometric/(1-q**(2*s))
    return {
        "background": "flat T³ x S¹; temporal antiperiodic spin; trivial L,rho,p_eff; constant nonzero mass",
        "scope": "free Gaussian pair at fixed spectators; equal supersymmetric scalar masses for the whole-pair ratio",
        "log_fermion_ratio": "-4 sum_n log coth(beta E_n/2)",
        "log_two_chiral_multiplets_ratio": "-8 sum_n log coth(beta E_n/2)",
        "analytic_upper_bound_on_whole_pair_ratio": "tanh(beta |m|/2)^8 < 1",
        "unit_benchmark_sides_beta_mass": [1, 1, 1],
        "cube_cutoff": cutoff,
        "whole_pair_ratio_truncated": format(math.exp(-8*partial), ".10g"),
        "omitted_absolute_log_ratio_upper_bound_estimate": format(8*tail_bound, ".5g"),
        "target_invertible_phase_on_this_wall": 1,
    }
