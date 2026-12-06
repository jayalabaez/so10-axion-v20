"""Finite cost of parity-tagging a spin-index inverse of the dressed curvature."""

from collections import Counter
from fractions import Fraction
from math import gcd, lcm

import sympy as sp

import v122_split_flat_character as one_line
import v124_mixed_normal_character as two_lines


def inverse_lines(point, packet):
    """Signed coefficient lines for the inverse of the V123 physical residual."""
    # T(u,c), T(c,u), U(u), J(u) coefficients of the normal-neutral residual.
    a, b, d, e = {"z00": (-5, 15, 6, -3), "z11": (-16, 12, 12, -6),
                  "z10": (0, 5, 0, 0)}[point]
    residual = Counter()
    for k, nu, count in [(1, 1, a), (-1, 1, a), (0, 1, -2*a),
                         (1, 1, b), (1, -1, b), (1, 0, -2*b),
                         (0, 2, d), (0, 1, -2*d+e)]:
        residual[k, nu] += count
    for k, nu in packet:
        residual[k, nu] += 1
        residual[k, 0] -= 1
    return [(k, nu, -count) for (k, nu), count in sorted(residual.items()) if count]


def cover_character(degree, parity_order, diagonal=False):
    """Pull (sigma-1)(M-1) back under M=Q^degree*sigma^diagonal."""
    if parity_order not in (2, 4) or degree < 1:
        raise ValueError("Require a positive root degree and parity source C2 or C4")

    def tag(k, exponent, count):
        return ((k, 0, exponent, count) if parity_order == 2 else
                (k, 2*exponent, 0, count))

    extra = int(diagonal)
    rows = [tag(degree, extra+1, 1), tag(degree, extra, -1),
            tag(0, 1, -1), tag(0, 0, 1)]
    coords = one_line.reduce_split_flat_character(rows)
    order = lcm(*(n//gcd(n, x) for x, n in zip(coords, one_line.MODULI, strict=True)))
    # Bounding disk of Euler class n over S² gives lens eta q²/(2n).
    # The other S² has unit Q flux, giving two-dimensional index degree.
    n = parity_order
    q = n//2
    lens = Fraction(degree*q*q*((extra+1)**2-extra**2), 2*n) % 1
    if lens.denominator != order:
        raise ValueError("The closed lens probe fails to attain the pullback order")
    return {"one_line_coordinates": list(coords), "order": order,
            "lens_times_unit_flux_exponent_mod_one": str(lens)}


def build_parity_normal_response(v123, mixed):
    c, u, p1 = sp.symbols("c u p1")
    curvature = v123["full_corner_curvature_and_relative_inverse"]["physical_stratum_terms"]
    strata = {}
    for point in ("z00", "z11", "z10"):
        packet = mixed["physical_packets"][point]["weights_k_nu_r_p"]
        inverse = inverse_lines(point, [(k, nu) for k, nu, _, _ in packet])
        density = 0
        for k, nu, multiplicity in inverse:
            weight = k*c+nu*u
            density += multiplicity*(weight**3/6-weight*p1/24)
        target = sp.sympify(curvature[point]["quantized_relative_inverse"])
        if sp.expand(density-target) != 0:
            raise ValueError(f"The virtual lines miss the actual inverse at {point}")
        total_k = sum(k*n for k, _, n in inverse)
        total_nu = sum(nu*n for _, nu, n in inverse)
        mixed_moment = sum(k*k*nu*n for k, nu, n in inverse)
        degree = total_nu % 4
        coords = two_lines.spectrum_coordinates((k, nu, 0, 1, n) for k, nu, n in inverse)
        predicted = tuple(degree if name == "xi(y*w)" else 0 for name in two_lines.BASIS)
        if total_k or mixed_moment % 2 or coords != predicted:
            raise ValueError("Additional mixed coordinates survived the parity tag")
        strata[point] = {
            "inverse_signed_lines_k_nu_count": [list(row) for row in inverse],
            "additional_signed_normal_linear_moment": total_nu,
            "mixed_k_squared_nu_moment": mixed_moment,
            "coefficient_of_parity_normal_generator_mod4": degree,
        }
    sectors = {}
    for name, row in v123["conditional_wall_packets"]["four_quotient_sectors"].items():
        degree = sum(strata[point]["coefficient_of_parity_normal_generator_mod4"]
                     for point in row["active_quotient_packets"]) % 4
        sectors[name] = {
            "common_normal_character_mod4": degree,
            "RP3_times_S2_eta_mod_one": str(Fraction(degree, 4) % 1),
            "C8_disk_eta_mod_one": str(Fraction(degree, 2) % 1),
        }

    covers = {name: cover_character(*parameters) for name, parameters in {
        "split_trivial_extension": (1, 2), "double_normal": (2, 2),
        "lifted_parity_C4": (1, 4), "double_normal_diagonal_parity": (2, 2, True),
        "fourth_normal": (4, 2), "double_normal_and_lifted_parity": (2, 4),
    }.items()}
    return {
        "physical_strata": strata,
        "sectors_for_a_common_independent_M_and_sigma": sectors,
        "universal_for_rho_neutral_tagged_line_inverses": (
            "Take any signed Weyl-line inverse of the displayed curvature with trivial rho "
            "and uniform parity tag. Its finite-normalized character has coefficients "
            "sum(k) mod 4, sum(nu) mod 4, sum(k*nu) mod 2 on yz, yw, yzw. The mixed "
            "gravitational coefficients fix both linear moments. The cubic c^2 u "
            "coefficient fixes sum(k^2*nu), congruent to sum(k*nu) mod 2. Thus "
            "the same single mixed character occurs for every such inverse. "
            "If rho tags are allowed, restricting rho to one gives this necessary test."
        ),
        "exact_flat_inverse": (
            "Let g=xi((sigma-1)(M-1)). For coefficient q the factor exp(-2 pi i q g) "
            "removes the finite change due to tagging the inverse, at fixed ordinary "
            "connections. The virtual product has zero local index density. This is an "
            "explicit spin response on closed five-manifolds; a boundary field realizing "
            "it in the original action needs its own construction."
        ),
        "cover_pullbacks_of_one_generator": covers,
        "classification_on_U1_M_times_C2": (
            "Ordinary central C2 covering groups on this two-factor slice have extension "
            "classes 0, u mod 2, p^2, u mod 2 + p^2 in H^2(B(U1 x C2);F2). For "
            "the normal and diagonal covers use M=Q^2 and M=Q^2 sigma respectively. "
            "For p^2 the parity line is the square of a primitive C4 line. Each "
            "nontrivial single C2 cover leaves an order-two character from g. Either "
            "a fourth root of M or a square root and a simultaneous parity lift kills "
            "g on liftable backgrounds. The split extension has a section. This "
            "classification concerns the independent spin test group and this one "
            "character."
        ),
        "remaining_physics": (
            "These phases compare parity-tagged and untagged choices for a curvature "
            "inverse. They do not specify the normal-dependent eta of the underlying "
            "H267 orbifold operator or its microscopic tensor regulator."
        ),
    }
