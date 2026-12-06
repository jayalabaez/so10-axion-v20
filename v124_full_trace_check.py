"""Cross-check the H267 fixed-point density by tracing full symplectic matrices."""

from collections import defaultdict
from functools import lru_cache
from math import factorial

import sympy as sp

import v122_marked_parity_spectrum as spectrum


POINTS = ("z00", "z11", "z10", "z01")
ZETA = (1 + sp.I) / sp.sqrt(2)
# (normal power, gauge power, coefficient from the tangent A-hat genus)
TERMS = {
    "f3": (0, 3, 1),
    "f_p1T4": (0, 1, -sp.Rational(1, 24)),
    "x_f2": (1, 2, 1),
    "x2_f": (2, 1, 1),
    "x3": (3, 0, 1),
    "x_p1T4": (1, 0, -sp.Rational(1, 24)),
}


@lru_cache(maxsize=None)
def normal_kernel_coefficient(order, power, degree):
    """Differentiate the identity D(x) K(x)=1 and return K^(degree)(0)/degree!."""
    theta_half = ZETA**power if order == 4 else sp.I**power
    derivatives = [
        (theta_half - (-1)**m/theta_half)/2**m for m in range(degree + 1)
    ]
    inverse = [1/derivatives[0]]
    for m in range(1, degree + 1):
        numerator = sum(sp.binomial(m, j)*derivatives[j]*inverse[m-j]
                        for j in range(1, m + 1))
        inverse.append(-numerator/derivatives[0])
    return sp.simplify(inverse[-1]/factorial(degree))


def cover_coefficients(variants):
    """Trace H^j Q^d (P^j-1) directly, retaining both symplectic halves."""
    traces = {point: defaultdict(int) for point in POINTS}
    count_all = count_odd = 0
    for copies, (a, u, v, _, parity, weights) in variants:
        size = len(weights)
        count_all += copies*(size//2)
        count_odd += copies*sum(p for _, _, p in weights[:size//2])
        if parity == sp.eye(size):
            continue
        charge = sp.diag(*(2*k for k, _, _ in weights))
        # Only odd powers of an involution contribute to the difference.
        changed = parity - sp.eye(size)
        moments = [changed*charge**d for d in range(4)]
        words = (a, u*a, u*a**2, v*a**2)
        for point, order, word in zip(POINTS, (4, 4, 2, 2), words, strict=True):
            half_angle = (ZETA if order == 4 else sp.I)*word
            for j in range(1, order, 2):
                insertion = half_angle**j
                for d, moment in enumerate(moments):
                    traces[point][j, d] += copies*sp.trace(insertion*moment)

    result = {}
    for point, order in zip(POINTS, (4, 4, 2, 2), strict=True):
        coefficients = {}
        for name, (normal, gauge, ahat) in TERMS.items():
            total = sum(normal_kernel_coefficient(order, j, normal)*traces[point][j, gauge]
                        for j in range(1, order, 2))
            # Symplectic reality contributes 1/2 and the global C4 average is 1/4.
            coefficients[name] = sp.simplify(ahat*total/(8*factorial(gauge)))
        result[point] = coefficients
    return result, count_all, count_odd


def build_full_trace_check(v123, inputs, compact, retune, v120):
    """Verify the V123 local shifts and the normal charges still needed after dressing."""
    added, removal = spectrum.added_variants(v120)
    inherited, _ = spectrum.inherited_variants(inputs, compact, retune, removal)
    cover, count_all, count_odd = cover_coefficients(inherited + added)
    saved = v123["full_corner_curvature_and_relative_inverse"]
    serialized = {point: {key: str(value) for key, value in row.items()}
                  for point, row in cover.items()}
    spectrum.require(serialized == saved["full_cover_shifts_when_the_local_tag_is_odd"]
                     and count_all == 267 and count_odd == 240,
                     "independent full-matrix trace differs from V123")

    root = sp.Symbol("u")
    moments = {}
    for point in ("z00", "z11", "z10"):
        coeff = cover[point]["x_p1T4"]
        if point == "z10":
            coeff += cover["z01"]["x_p1T4"]
        # x=2u and each left-handed Weyl contributes -nu*u*p1/24.
        raw = 48*coeff
        physical = saved["physical_stratum_terms"][point]
        weights = [sp.sympify(expr).coeff(root) for expr in
                   physical["geometric_packet_weight_in_spin_root_units"]]
        carried = sum(weights)
        after = raw-carried
        residual = sp.sympify(physical["residual_with_actual_normal_weights"])
        spectrum.require(after == 24*residual.coeff(root).coeff(sp.Symbol("p1"))
                         and all(value.is_Integer for value in (raw, carried, after))
                         and carried % 4 == 0,
                         "actual mixed gravitational residual changed")
        moments[point] = {"required_all_Weyls": int(raw),
                          "carried_by_actual_packet": int(carried),
                          "required_additional_Weyls": int(after)}
    return {
        "H267_complex_halves_all_and_parity_odd": [count_all, count_odd],
        "full_matrix_cover_shifts": serialized,
        "normal_linear_moments_by_physical_stratum": moments,
        "conventions": (
            "Use both symplectic halves in the trace of H^j Q^d (P^j-1), with the "
            "half-angle H restored from each full V122 stabilizer matrix. Differentiate "
            "the reciprocal normal denominator and apply the 1/8 reality and quotient "
            "normalization. This bypasses the V123 phase multiplicity calculation."
        ),
        "scope": (
            "The moments 3, 6, 0 apply to all Weyls in the curvature repair or to "
            "extra fields following a normal-neutral packet. With the actual normal "
            "dressing the extra fields require -21, 18, 8. The two versions agree "
            "modulo four and give the same V123 quarter phases and disk signs."
        ),
    }
