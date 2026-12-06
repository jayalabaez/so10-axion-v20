"""Finite-normalized spin-five eta for two ordinary and two finite lines."""

from math import prod

import sympy as sp

import v122_split_flat_character as determinant


NORMAL_BASIS = ("xi(x*w)", "xi(x*w^2)", "xi(y*w)", "xi(x*y*w)", "xi(x*z*w)", "xi(y*z*w)")
NORMAL_ORDERS = (8, 2, 4, 2, 4, 2)
BASIS = determinant.CHARACTER_BASIS + NORMAL_BASIS
ORDERS = determinant.MODULI + NORMAL_ORDERS


def line_coordinates(k, nu, r, p):
    """Coordinates of (rho^r sigma^p - 1) L^k M^nu with integral powers."""
    r %= 4
    p %= 2
    ordinary = determinant.line_coordinates(k, r, p)
    normal = determinant.line_coordinates(nu, r, p)[2:]
    mixed = (r*k*nu, p*k*nu)
    return tuple(v % n for v, n in zip(ordinary + normal + mixed, ORDERS, strict=True))


def spectrum_coordinates(spectrum):
    """Sum signed rows (determinant power, normal power, R tag, P tag, count)."""
    total = [0] * len(ORDERS)
    for k, nu, r, p, count in spectrum:
        for i, coordinate in enumerate(line_coordinates(k, nu, r, p)):
            total[i] += count*coordinate
    return tuple(v % n for v, n in zip(total, ORDERS, strict=True))


def build_mixed_normal_character(v123):
    """Read the projected packet powers and the actual normal weights from V123."""
    c, u = sp.symbols("c u")
    packets = v123["conditional_wall_packets"]["packet_data"]
    curvature = v123["full_corner_curvature_and_relative_inverse"]["physical_stratum_terms"]
    if set(packets) != {"z00", "z11", "z10"} or set(curvature) != set(packets):
        raise ValueError("The three physical V123 strata changed")
    physical = {}
    for point in sorted(packets):
        packet = packets[point]
        supplied_weights = curvature[point]["geometric_packet_weight_in_spin_root_units"]
        spectrum = []
        for (k, r, p), weight in zip(packet["left_Weyl_weights_k_r_p"], supplied_weights, strict=True):
            actual = sp.sympify(weight, locals={"c": c, "u": u}).expand()
            nu = actual.coeff(u)
            if nu.is_Integer is not True or actual != k*c + nu*u:
                raise ValueError("A V123 coefficient is not an honest two-line weight")
            spectrum.append((k, int(nu), r, p, 1))
        coordinates = spectrum_coordinates(spectrum)
        if list(coordinates[:6]) != packet["six_relative_eta_coordinates"] or any(coordinates[6:]):
            raise ValueError(f"The finite-normalized projected determinant changed at {point}")
        physical[point] = {
            "weights_k_nu_r_p": [list(row[:4]) for row in spectrum],
            "full_relative_eta_coordinates": list(coordinates),
            "normal_and_cross_coordinates": list(coordinates[6:]),
        }
    return {
        "definition": (
            "On a closed spin five-manifold let L,M be two ordinary unitary lines with "
            "connection, rho and sigma flat lines of orders dividing four and two. "
            "The finite-normalized eta subtracts the same lines with both finite tags "
            "trivial. The normal-dependent change further subtracts the M=1 result. "
            "Here x=rho-1, y=sigma-1, z=L-1, w=M-1."
        ),
        "basis": list(BASIS),
        "orders": list(ORDERS),
        "line_generated_character_group_order": prod(ORDERS),
        "one_line_rule": (
            "Use the six V122 coordinates at k. Append its last four coordinates at "
            "nu, followed by r*k*nu and p*k*nu modulo four and two."
        ),
        "derivation": (
            "The spin bordism AHSS for BU(1)^4 has only H4(-;F2) in total degree "
            "five. The outgoing d2 on this ten-dimensional term is dual to Sq^2 "
            "on degree two, of rank four. The incoming d2 from integral H6 has "
            "rank six, since Sq^2(t_i*t_j)=t_i^2*t_j+t_i*t_j^2 for i<j and "
            "Sq^2(t_i^2)=0. Consequently the four underlying lines extend on a "
            "common spin filling, with connections unconstrained in the interior. "
            "The degree-six index of any product of four line differences vanishes. "
            "Use the V122 reduction on each ordinary line alone. The additional "
            "piece is (rho^r sigma^p-1)(L^k-1)(M^nu-1). Only its cubic part "
            "k*nu*(r*x+p*y)*z*w contributes. Each cubic is the integral differential "
            "cup of the three first Chern classes. Its evaluation is the finite "
            "line holonomy class in H^1(R/Z) paired with c1(L)c1(M), so its order "
            "divides four or two respectively."
        ),
        "separation": (
            "Restrict M=1 to separate the six V122 coordinates. Set L=1 and use "
            "the same V122 probes with M in place of L to separate the four additional "
            "one-line coordinates. With those coefficients zero, use S1 x S2 x S2 "
            "with c1(L) and c1(M) the respective unit sphere fluxes. A unit rho "
            "holonomy on S1 detects xi(x*z*w)=1/4, and a unit sigma holonomy "
            "instead detects xi(y*z*w)=1/2. The other finite line is trivial in "
            "each experiment. These tests attain both orders independently. "
            "Every displayed generator is an integer sum of finite-normalized line "
            "etas, giving the indicated order for their generated subgroup."
        ),
        "physical_packets": physical,
        "interpretation": (
            "For each projected V123 packet, the tagged normal reweighting eta "
            "equals the connected untagged normal reweighting eta modulo one. "
            "This identity holds for arbitrary ordinary L,M connections, including "
            "torsion, on the independent spin test domain. It supplies the exact "
            "finite refinement of the packet contribution to the V123 curvature "
            "inverse on that domain. Additional Weyls proposed to cancel the raw "
            "normal curvature still face the separate V123 torsion test."
        ),
        "scope": (
            "The group order refers to characters generated by these Weyl line "
            "twists. The full equivariant H267 normal eta, realization of independent "
            "horizontal lines on a given orbifold atlas, and microscopic gluing "
            "require separate input."
        ),
        "index_references": [
            "https://arxiv.org/abs/hep-th/9405012",
            "https://arxiv.org/abs/0907.3508",
        ],
    }
