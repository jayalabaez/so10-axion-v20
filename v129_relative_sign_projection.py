"""Finite integration of the selected wall pair together with its relative normal inverse."""

from fractions import Fraction
from itertools import product
from math import comb


def root_charge_test(j):
    """Give the two Weyls root weights -2+j,6-j while retaining their quadratic coupling."""
    new = (-2+j, 6-j)
    delta = sum(Fraction(m, 2)**3 for m in new) - 26
    return {"root_weights": list(new), "kernel_bits": [m % 2 for m in new],
            "original_unit_cubic_shift": str(delta)}


def spin_square_two(sign_power, line_l, line_v):
    """Return Sq² of x^a H^b v^c. Both line classes lift integrally."""
    a, b, c = sign_power, line_l, line_v
    terms = set()
    if comb(a, 2) % 2:
        terms.add((a+2, b, c))
    if b % 2:
        terms.add((a, b+1, c))
    if c % 2:
        terms.add((a, b, c+1))
    return terms


def spectator_bordism():
    """Relative spin AHSS for two ordinary unitary lines and a comparison sign."""
    target = [(3, 0, 0), (1, 1, 0), (1, 0, 1)]
    probes = [(5, 0, 0), (1, 2, 0), (1, 0, 2)]
    into_31 = [[int(probe in spin_square_two(*row)) for probe in probes] for row in target]
    into_22 = [[int((4, 0, 0) in spin_square_two(2, 0, 0))]]
    if into_31 != [[1, 0, 0], [0, 1, 0], [0, 0, 1]] or into_22 != [[1]]:
        raise ValueError("the degree-four relative bordism targets did not die")
    return {
        "space_pair": "(BU1_L x BU1_V x BC2_x, BU1_L x BU1_V)",
        "relative_integral_H4": "0", "onto_3_1_minor": into_31, "onto_2_2_minor": into_22,
        "relative_spin_bordism_degree_four": "0",
        "reason": (
            "Reduced integral homology of BC2 is in positive odd degrees; BU1² has torsion-free even homology. "
            "The only remaining total-four groups on E2 are (3,1) and (2,2). The displayed d2 minors are "
            "dual to Sq² on x³,xH,xv and x². Integral probes are RP5 and RP1 times either CP², "
            "and the last mod-two probe is RP4. These are homology cycles at the E2 page."
        ),
    }


def anomaly_bits(activated, h, b3, l3, cross_21, cross_12):
    """Five-manifold integration bits, with the oriented Wu relation made explicit."""
    if cross_21 != cross_12:
        raise ValueError("a closed oriented test with integral H must obey the Sq1 relation")
    chi_x = activated*h*(b3 ^ cross_21 ^ cross_12 ^ l3)
    chi_l = activated*h*l3
    shifted_inverse = chi_x ^ chi_l
    return {"selected_pair": chi_x, "relative_normal_inverse_J": shifted_inverse,
            "already_present_inverse": chi_l, "pair_only_total": chi_x ^ chi_l,
            "new_part_only": chi_x ^ shifted_inverse, "combined_total": chi_x ^ shifted_inverse ^ chi_l}


def finite_integral(endpoint_values, baseline_lambda):
    """Translate the groupoid sum of a scalar/even-line section on a connected two-torus."""
    if set(endpoint_values) != set(product(range(2), repeat=2)):
        raise ValueError("the two-torus has four flat bundle classes")
    time, space = baseline_lambda
    return sum(endpoint_values[(time ^ b, space ^ c)] for b, c in product(range(2), repeat=2)) / 2


def build_relative_sign_projection(v128, v127, v126):
    pair = v127["tagged_wall_pair"]["pairs"]["z11"]["weights_k_r_p"]
    if pair != [[-1, 1, 1], [3, 3, 1]]:
        raise ValueError("the selected wall pair changed")
    sectors = v126["Higgs_defect_fermion_phase"]["comparison_sign"]["sector_coefficients"]
    z11 = {sector: row["z11_activation"] for sector, row in sectors.items()}
    for d, h, b, lam, mix in product(range(2), repeat=5):
        bits = anomaly_bits(d, h, b, lam, mix, mix)
        if bits["new_part_only"] != d*h*lam or bits["combined_total"] or bits["pair_only_total"] != d*h*b:
            raise ValueError("the external normal sign or the internal finite anomaly changed")
    normalized = spectator_bordism()
    rows = v128["compact_operator"]["even_flux_torus_rows"]
    root = [int(r["V121_finite_root_sum"]) for r in rows]
    if root != [2, 2] or [r["complex_zero_modes_of_chiral_wall_operator"] for r in rows] != [0, 4]:
        raise ValueError("the V128 two-flux test changed")

    # Formal endpoint coefficients enforce equality for arbitrary determinant sections, even if zero.
    # The four classes are ordered by temporal then spatial bit and counted with 1/|H0|.
    images = {}
    for time, space in product(range(2), repeat=2):
        images[f"{time}{space}"] = [
            str(finite_integral({bb: Fraction(bb == (i, j)) for bb in product(range(2), repeat=2)}, (time, space)))
            for i, j in product(range(2), repeat=2)
        ]
    return {
        "ordinary_root": {
            "old_pullback_weights": [-2, 6], "old_kernel_bits": [0, 0],
            "retune_examples": {str(j): root_charge_test(j) for j in (-1, 0, 1)},
            "cubic_shift_in_L_units": "3 j (j-8)/2",
            "obstruction": (
                "An honest character of the connected circle R with R²=L has integral root power m. "
                "At fixed original continuous weights m=2k and the kernel is trivial. Opposite odd shifts j,-j "
                "are necessary to preserve the mass and charge both Weyls under the kernel. Their cubic "
                "shift is then half-integral; other unchanged or integrally retuned kernel-neutral fields "
                "cannot compensate it. The V121 root is shared across its strip. Extracting a flat sign "
                "from one root at fixed continuous charge requires a second reference root."
            ),
        },
        "closed_character": {
            "activation_bits": z11, "definitions": "x=b+lambda, b an independently dynamical flat C2, p_eff fixed",
            "chi": "chi(x)=(-1)^(d integral H x³)",
            "Wu_relation": "H(b²lambda+b lambda²)=Sq¹(H b lambda) for integral H mod 2; closed oriented integral is zero",
            "relative_inflow": "J(b,lambda)=I(x)/I(lambda), I the V124 relative ordinary normal inverse with I(0)=1",
            "selected_pair_times_J_external_character": "chi(lambda)",
            "pair_only_after_external_inverse": "chi(b)",
            "combined_character_including_external_inverse": "1",
            "checks_over_Wu_allowed_binary_coefficients": 32,
            "ordinary_curvature_unchanged": True,
            "reason": (
                "For V=L^-2 rho sigma the physical pair is LV plus LV^-1. Its common sign twist has the "
                "V127 character for every ordinary complex V: conjugation gives (x-1)(L-L^-1)V in eta. "
                "On the L² Higgs divisor the V-dependent excess is the mixed differential first-Chern cup, "
                "1/2 integral_Z x r2(c1(V)), zero by the pushforward of the divisor 2h. The relative "
                "ordinary normal inverse has the same order-two character. All x twists are flat."
            ),
        },
        "normalized_endpoint": {
            "bordism": normalized,
            "line": "I(x) tensor DF((x-1)(LV + LV^-1))",
            "argument": (
                "The ratio line has zero curvature, even degree by equality of ordinary indices under the "
                "flat twist, unit closed holonomy and the tautological unit at x=0. The relative bordism "
                "group vanishes with L,V extended as ordinary lines. Transport from the reference over a "
                "spin five-bordism gives an even unit independent of the bordism by gluing. It pulls back "
                "to any physical rho and effective parity through V=L^-2 rho sigma. This identifies lines, "
                "including when an individual determinant section vanishes. Sections themselves are never divided."
            ),
        },
        "even_flux_four_wall": {
            "V121_unchanged_root_weights": root,
            "four_holonomy_coefficients_inside_connected_groupoid_sum": images,
            "time_only_fixed_spatial_sector_zero_mode_even_states": 8,
            "free_zero_mode_trace_unprojected_then_with_temporal_sign": [16, 0],
            "sum_requires_both_spatial_holonomies": True,
            "formula": (
                "Keep all original V121 weights and p_eff. In a fixed marked sector use the normalized "
                "endpoint line to compare each full tagged determinant section A(x) to its reference line. "
                "Integrate A(b+lambda) over flat b with 1/|H^0(X;C2)|. Tensor the resulting sum with the "
                "original root sector wherever the latter decouples. Translation b->b+kappa identifies "
                "lambda and lambda+kappa pointwise on the groupoid; this does not assume equal individual A. "
                "Eight is only the even zero-oscillator subspace in the original spatial sector, with "
                "the Fock vacuum chosen even. The gauged theory also sums the spatially twisted sector."
            ),
        },
        "scope": (
            "An effective finite-gauge construction on closed four-walls and spin five-bordisms of the "
            "fixed marked branch. The independent gauge field and its relative coupling J are new data. "
            "Without J there is a dynamical gauge anomaly on odd-flux closed tests. The absolute gauged "
            "amplitude includes the magnitudes and phases of the full determinants and can differ from the "
            "ungauged theory. The microscopic bulk origin, absence of a deconfined extra gauge sector, "
            "equivariant gluing across changes of stabilizer and any induced absolute dynamics remain unproved."
        ),
        "primary_sources": ["https://arxiv.org/abs/1905.05391", "https://arxiv.org/abs/2209.07471",
                            "https://arxiv.org/abs/hep-th/9405012"],
    }
