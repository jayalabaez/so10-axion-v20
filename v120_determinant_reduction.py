"""Reduce the frozen ordinary smooth fermion and tensor responses."""

import sympy as sp

from susy_v113_compact_wall_monodromy_audit import require


def divisible_polynomial(poly, divisor, *variables):
    """Check divisibility in the integral polynomial ring."""
    return all(value.is_Integer and value % divisor == 0
               for value in sp.Poly(poly, *variables).coeffs())


def parse_polynomial(value):
    """Parse the parent expressions using a non-keyword symbol for p1/2."""
    return sp.sympify(value.replace("lambda", "lam"), locals={"beta": sp.Symbol("beta")})


def build_determinant_reduction(v118, v119):
    """Compare every ordinary smooth bundle to the same-determinant reference."""
    full_index = v118["all_background_ordinary_smooth_index_response"]
    tensor = v119["prescribed_smooth_and_split_response"]
    require(full_index["spin_filling"]["bordism_Omega7"] == 0
            and full_index["spin_filling"]["AHSS_total_degree_7_only_entry"] == [6, 1]
            and full_index["spin_filling"]["middle_homology_dimension"] == 0,
            "the V118 common spin filling certificate changed")

    h, a, b, s, s1, s2, d, lam, k, half_lam, ell, beta = sp.symbols(
        "h a b s s1 s2 d lam k half_lambda ell beta"
    )
    ring = (h, a, b, d, k, half_lam, ell)
    index = parse_polynomial(full_index["all_smooth_mixed_inverse"]["bare_APS_density_I8"])
    reference = sp.expand(index.subs({s1: h, s2: h*h}, simultaneous=True))
    general = index.subs({s1: s, s2: s*s-2*d}, simultaneous=True)
    difference = sp.expand(general-reference)
    expected = (a*((lam+22*h*h)*(s-h)-2*(s**3-h**3)+4*s*d)
                +a*a*(6*(s*s-h*h)-8*d)-8*a**3*(s-h))
    require(difference == sp.expand(expected) and difference.subs(a, 0) == 0
            and index.subs({a: 0, b: 0}) == 0 and reference.subs({a: 0, b: 0}) == 0,
            "the determinant-relative signed index identity changed")
    on_boundary = sp.expand(difference.subs({s: h+2*k, lam: 2*half_lam}))
    require(divisible_polynomial(on_boundary, 4, *ring),
            "the difference is not four times the flat order-four line")
    boundary_factor = sp.expand(on_boundary/(4*a))
    require(divisible_polynomial(boundary_factor, 1, *ring),
            "the boundary cup quotient is not integral")

    reference_y = [parse_polynomial(value) for value in tensor["inherited_connected_Y"]]
    shifts = [parse_polynomial(value).subs(beta, a) for value in tensor["relative_Y_shift"]]
    expected_shifts = [sp.expand(a*(2*s-118*h)-64*a*a), sp.expand(a*(-s-37*h)-16*a*a)]
    require(reference_y == [lam-2*ell-60*h*h, lam+ell-18*h*h]
            and shifts == expected_shifts,
            "the inherited ordinary even-U source changed")
    y1, y2 = reference_y
    dy1, dy2 = shifts
    tensor_cup = sp.expand(y2*dy1+y1*dy2+dy1*dy2)
    require(tensor_cup == sp.expand(
        parse_polynomial(tensor["standard_relative_tensor_density"]).subs(beta, a)
    ), "the inherited ordinary even-U relative cup changed")
    require(divisible_polynomial(dy1.subs(s, h+2*k), 4, *ring)
            and divisible_polynomial(
                (dy2+2*(h+k)*a).subs(s, h+2*k), 4, *ring
            )
            and divisible_polynomial(y1.subs(lam, 2*half_lam), 2, *ring)
            and divisible_polynomial(
                tensor_cup.subs({s: h+2*k, lam: 2*half_lam}), 4, *ring
            ), "the inherited tensor variation fails the boundary cup test")

    return {
        "scope": "Closed ordinary smooth spin seven-manifolds with the V118 connected gauge bundle and independent flat C4 and C2 lines.",
        "reference_gauge_bundle": {
            "E_w": "L2 + 1",
            "E_c": "1 + 1 + 1",
            "K": "1",
            "same_data": "Keep L2 with its connection, both finite lines, and the tangent spin data. Extend the reference gauge bundle on the common V118 spin filling using its extension of L2.",
        },
        "classes": {
            "h": "c1(L2)",
            "a": "c1(rho); the boundary differential character is flat of order dividing four",
            "b": "c1(sigma); the boundary differential character is flat of order dividing two",
            "s": "c1(E_w + E_c)",
            "d": "c2(E_w + E_c)",
            "k": "c1(K^-1), so s=h+2k",
            "lam": "p1(T)/2",
            "half_lambda": "Any integral half of lambda on the seven-dimensional boundary",
            "ell": "(p1(V)-h^2)/2",
        },
        "reference_bare_APS_density": str(reference),
        "general_minus_reference_bare_APS_density": str(difference),
        "integral_boundary_factor_of_four_a": str(boundary_factor),
        "why_lambda_is_even": (
            "Spin implies w4=v4. On a closed seven-manifold, v4 pairs trivially with every "
            "degree-three mod-two class by the instability of Sq4. Mod-two Poincare duality "
            "gives w4=0, and the integral class lambda reduces to w4. The coefficient exact "
            "sequence therefore gives an integral half of lambda on the boundary."
        ),
        "why_the_integral_difference_is_invisible": (
            "The integer-coefficient difference on a common filling is a Chern-Weil "
            "polynomial for an integral degree-eight differential character, so its "
            "integral modulo one is the boundary evaluation. For a flat first Chern "
            "character represented by u in H^1(R/Z), multiplication by any differential "
            "class uses the cup product of u with the other class's integral characteristic "
            "class. Taking one factor a flat, the complementary product only sees "
            "s=h+2k and lambda=2 half_lambda in integral cohomology. Its factor of four "
            "annihilates u. No differential half of lambda is needed."
        ),
        "bare_fermion_phase_equals_same_determinant_reference": True,
        "inherited_even_U": {
            "exact_source_shifts": list(map(str, shifts)),
            "boundary_differential_source_shifts": ["0", "-2*(h+k)*a"],
            "first_reference_source_has_even_integral_characteristic_class": True,
            "relative_phase": "1",
            "reason": (
                "The V119 ordinary even-U relative exponent is the variation of the "
                "cup product Y1*Y2. The first shift is zero as a differential character. "
                "The remaining Y1 times the second shift is zero by the flat product rule "
                "and the even integral characteristic class of Y1. The locked C2 parity "
                "has trivial tensor-source projection."
            ),
        },
        "remaining_smooth_data": ["spin", "L2", "rho", "sigma"],
        "nonsplit_orbifold_response_evaluated": False,
    }
