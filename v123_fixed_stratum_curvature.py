"""Quantize the full parity-dependent local polynomial at each quotient stratum."""

from functools import lru_cache

import sympy as sp

import v93_localized_singlet_anomaly as localized
import v122_marked_parity_spectrum as spectrum


require = spectrum.require
POINTS = ("z00", "z11", "z10", "z01")
KEYS = localized.MONOMIALS
c, u, p1 = sp.symbols("c u p1")


@lru_cache(maxsize=None)
def phase_difference(charge, order, weight):
    before = localized.phase_polynomial(charge, order, weight)
    after = localized.phase_polynomial(charge, order, (weight+order//2) % order)
    return tuple(after[key]-before[key] for key in KEYS)


def full_H267_corner_shifts(inputs, compact, retune, v120):
    added, removal = spectrum.added_variants(v120)
    inherited, _ = spectrum.inherited_variants(inputs, compact, retune, removal)
    shifts = {point: [0]*len(KEYS) for point in POINTS}
    for copies, (a, u_gen, v_gen, _, _, weights) in inherited+added:
        n = len(weights)//2
        k, _, parity = weights[0]
        require(all(weight[0] == k and weight[2] == parity for weight in weights[:n]),
                "a compressed block has a nonuniform connected or parity weight")
        if parity == 0:
            continue
        local_words = (a, u_gen*a, u_gen*a**2, v_gen*a**2)
        for point, order, word in zip(POINTS, (4, 4, 2, 2), local_words, strict=True):
            ranks = localized.spectral_multiplicities(word[:n, :n], order)
            for m, rank in enumerate(ranks):
                terms = phase_difference(2*k, order, m)
                for j, value in enumerate(terms):
                    shifts[point][j] += copies*rank*value
    require(shifts["z10"] == shifts["z01"], "the exchanged order-two points differ")
    # c=2f is the honest determinant class and 2u=x is the normal plane class.
    monomials = (c**3/8, c*p1/2, u*c*c/2, 2*u*u*c, 8*u**3, 2*u*p1)
    densities = {point: sp.expand(sum(a*b for a, b in zip(row, monomials, strict=True)))
                 for point, row in shifts.items()}
    return shifts, densities


def line_index(weight):
    return weight**3/6-weight*p1/24


def retagging_obstruction(residuals, packet):
    """Rule out cancellation by choosing different normal weights on the same fields."""
    for point, mixed in (("z00", 15), ("z10", 5)):
        require(residuals[point].coeff(c).coeff(u, 2) == mixed
                and all(k > 0 for k, _, _ in packet["packet_data"][point]["left_Weyl_weights_k_r_p"]),
                "the positivity test for retagging these fixed fields changed")
    t = sp.Symbol("t", integer=True)
    v, e, s = 1+3*t, 5*t-1, 6-8*t
    q = -(t+1)*(t+13)
    require(sp.expand(e+v+s) == 6 and sp.expand(e+9*v+4*s) == 32
            and sp.expand(-e*e+3*v*v+2*q) == -24
            and all(q.subs(t, i) < s.subs(t, i)**2/3 for i in range(-13, 0))
            and residuals["z11"].coeff(p1).coeff(u) == sp.Rational(1, 4)
            and residuals["z11"].coeff(c, 2).coeff(u) == -16
            and residuals["z11"].coeff(c).coeff(u, 2) == 12,
            "the integral normal retagging obstruction at z11 changed")
    return (
        "At z00 and the physical C2 stratum all determinant weights k are positive. "
        "Changing to any normal-root charges nu adds nonnegative sum(k*nu^2)/2 "
        "to the c*u^2 coefficient, which would have to decrease. At z11 denote "
        "the normal weights of k=3 and k=-1 by v,e. The linear cancellation conditions "
        "leave v=1+3t, e=5t-1, and the three k=2 weights must sum to 6-8t. The mixed "
        "quadratic condition requires their square sum to be -(t+1)(t+13). For its "
        "nonnegative range -13<=t<=-1 this violates the three-variable square-sum "
        "lower bound (6-8t)^2/3. Outside that range the required square sum is negative."
    )


def build_fixed_stratum_curvature(inputs, compact, retune, v120, v122, packet):
    shifts, raw = full_H267_corner_shifts(inputs, compact, retune, v120)
    physical = {"z00": raw["z00"], "z11": raw["z11"], "z10": raw["z10"]+raw["z01"]}
    normal_neutral_expected = {
        "z00": -5*c**2*u+15*c*u**2+6*u**3-3*line_index(u),
        "z11": -16*c**2*u+12*c*u**2+12*u**3-6*line_index(u),
        "z10": 5*c*u**2,
    }
    neutral_residues = {point: sp.expand(term) for point, term in normal_neutral_expected.items()}
    mixed_c_square = line_index(u+c)+line_index(u-c)-2*line_index(u)
    mixed_u_square = line_index(c+u)+line_index(c-u)-2*line_index(c)
    pure_u_cube = line_index(2*u)-2*line_index(u)
    require(sp.expand(mixed_c_square) == c**2*u and sp.expand(mixed_u_square) == c*u**2
            and sp.expand(pure_u_cube) == u**3,
            "a virtual spin-index decomposition has the wrong polynomial")
    # These are powers in the undescended normal plane N, before projection.
    # N^(n/2) switches the geometric sign and L2' N^-d removes determinant isotropy.
    dressings = {"z00": (2, 0), "z11": (2, 2), "z10": (1, 1)}
    rows, gauge_polynomials = {}, {}
    for point, density in physical.items():
        sign_power, correction = dressings[point]
        charges = [weight[0] for weight in packet["packet_data"][point]["left_Weyl_weights_k_r_p"]]
        undressed = sum(line_index(k*c) for k in charges)
        actual_weights = [k*c+2*(sign_power-correction*k)*u for k in charges]
        actual = sum(line_index(weight) for weight in actual_weights)
        base = sp.expand(density+undressed)
        residual = sp.expand(density+actual)
        require(sp.expand(base-normal_neutral_expected[point]) == 0
                and residual.subs(u, 0) == 0,
                "the projected wall fields do not match the physical fixed-stratum gauge term")
        rows[point] = {
            "geometric_packet_weight_in_spin_root_units": list(map(str, actual_weights)),
            "H267_local_curvature_shift": str(density),
            "activated_local_Weyl_curvature": str(sp.expand(actual)),
            "normal_neutral_residual": str(base),
            "residual_with_actual_normal_weights": str(residual),
            "quantized_relative_inverse": str(-residual),
        }
        gauge_polynomials[point] = density.subs(u, 0)
    for name, sector in packet["four_quotient_sectors"].items():
        summed = sp.expand(sum(gauge_polynomials[point] for point in sector["active_quotient_packets"]))
        connected = v122["continuous_index_and_B0_defect_inverse"]["four_spatial_sectors"][name]
        expected = sp.sympify(connected["connected_index_polynomial_difference"]).subs(
            sp.Symbol("h"), c)
        require(summed == expected, "the sum of fixed-stratum polynomials misses the V122 index")

    # Splitting the quotient contribution symmetrically between the two cover
    # points leaves half of the physical 5*c*u^2, an illegitimate separate level.
    cp3_half_period = (normal_neutral_expected["z10"]/2).subs({c: 1, u: 1, p1: 4})
    z00_mixed_gravity = raw["z00"].coeff(p1).coeff(u)
    require(cp3_half_period == sp.Rational(5, 2) and z00_mixed_gravity == sp.Rational(1, 8),
            "the local quantization diagnostics changed")
    return {
        "normalization": (
            "Use the V93 half-angle kernel on the full reconstructed H267 matrices. "
            "The order-four shift is measured at the corresponding C4 point and each "
            "order-two cover density uses the original 1/4 average. The physical C2 "
            "quotient stratum has both cover points, so their polynomials add and "
            "the spectral packet is counted once."
        ),
        "characteristic_classes": "c=c1 of the physical determinant, x=2u for the genuine normal spin root, p1=p1(T).",
        "full_cover_shifts_when_the_local_tag_is_odd": {
            point: {key: str(value) for key, value in zip(KEYS, row, strict=True)}
            for point, row in shifts.items()
        },
        "physical_stratum_terms": rows,
        "same_local_gauge_polynomial_on_flat_normal_geometry": True,
        "quantization": (
            "The order-four normal-neutral residuals are integral combinations of J(u) "
            "and the ordinary integral cubic cup terms. The physical order-two "
            "residual is 5*c*u^2. Adding the actual geometric normal powers changes "
            "each residual by differences of honest spin line indices. Each physical "
            "residual has integral periods independently on the stated ordinary spin "
            "domain. Its inverse can be defined by a Spin(5) filling extending the two lines, "
            "using ordinary differential cups and spin line eta. It supplies a quantized "
            "curvature target. Equality of the full equivariant torsion characters "
            "and realization by the microscopic tensor action are open."
        ),
        "explicit_integer_line_index_decomposition": (
            "Set T(v,w)=J(v+w)+J(v-w)-2J(v)=v*w^2 and U(u)=J(2u)-2J(u)=u^3. "
            "The normal-neutral residuals are -5T(u,c)+15T(c,u)+6U(u)-3J(u), "
            "-16T(u,c)+12T(c,u)+12U(u)-6J(u), and 5T(c,u) at z00,z11 and the C2 "
            "stratum respectively. Reverse their signs and subtract each difference "
            "from the actual packet normal weights to obtain quantized APS inverses."
        ),
        "same_fields_with_arbitrary_integral_normal_root_retagging": retagging_obstruction(
            neutral_residues, packet),
        "separate_cover_point_half_period": {
            "test": "CP3, c=u the hyperplane class, p1=4u^2. Split the physical C2 term equally between cover points.",
            "period_at_each_cover_point": str(cp3_half_period),
            "physical_quotient_period": "5",
        },
        "why_integer_normal_powers_alone_do_not_remove_curvature": (
            "At z00 the full H267 coefficient of u*p1 is 1/8. An ordinary Weyl twist "
            "by an integer power of the normal plane has even charge in u, so the sum "
            "of all such mixed gravity coefficients lies in (1/12)Z. It cannot cancel "
            "1/8. This is a curvature constraint on plane-power Weyls even though "
            "the full physical stratum admits an integral spin eta inverse."
        ),
    }
