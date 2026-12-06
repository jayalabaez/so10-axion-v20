"""Period tests for the conditional diagonal AP fixed-stratum change."""

import sympy as sp

from susy_v113_compact_wall_monodromy_audit import require
from v93_localized_singlet_anomaly import MONOMIALS, phase_polynomial
from v96_local_transport_quantization_audit import ordinary_eta_cs_certificate


def diagonal_changes(v120):
    """Recover the fixed-point increment from the actual replacement labels."""
    points = {name: dict.fromkeys(MONOMIALS, 0) for name in ("z00", "z11", "z10", "z01")}
    matter = v120["empty_orbit_reconstruction"]
    require(matter["unchanged_geometric_cyclic_traces_at_all_four_strata"],
            "the comparison with the undecorated fixed polynomial was lost")
    for row in matter["replacement_orbits"]:
        q = 2*row["L2_exponent"]
        for line in row["lines"]:
            m, p = line["m"], line["sigma_exponent"]
            for point, offset in (("z00", 0), ("z11", 2)):
                # The effective U of a replacement line is -1.
                undecorated = phase_polynomial(q, 4, (m+offset) % 4)
                diagonal = phase_polynomial(q, 4, (m+offset+2*p) % 4)
                for key in MONOMIALS:
                    points[point][key] += diagonal[key] - undecorated[key]
            for point in ("z10", "z01"):
                # Both order-two words contain (AP)^2=A^2 because P^2=1.
                undecorated = phase_polynomial(q, 2, (m+1) % 2)
                diagonal = phase_polynomial(q, 2, (m+1+2*p) % 2)
                for key in MONOMIALS:
                    points[point][key] += diagonal[key] - undecorated[key]

    recorded = v120["reconstructed_wall_checks"]["conditional_AP_diagonal_isotropy"][
        "change_in_pure_normal_polynomial_coefficients_at_z00"]
    z00, z11, z10, z01 = (points[name] for name in ("z00", "z11", "z10", "z01"))
    require(all(z00[key] == sp.Rational(value) for key, value in recorded.items())
            and tuple(z00[key] for key in MONOMIALS) == (
                -sp.Rational(16, 3), sp.Rational(1, 12), 11, sp.Rational(3, 4),
                -sp.Rational(11, 32), -sp.Rational(1, 32))
            and all(z11[key] == -z00[key] and z10[key] == z01[key] == 0 for key in MONOMIALS),
            "the diagonal local shifts no longer form the recorded opposite-corner profile")
    return points


def line_index(root, p1):
    """Six-dimensional characteristic density of a line-twisted spin Dirac index."""
    return root**3/6-root*p1/24


def build_diagonal_normal_quantization(v120):
    """Compute independent-corner quantization, leaving correlated inflow separate."""
    points = diagonal_changes(v120)
    f, x, p1, c, u = sp.symbols("f x p1 c u")
    terms = (f**3, f*p1, x*f**2, x*x*f, x**3, x*p1)
    delta = sum(points["z00"][key]*term for key, term in zip(MONOMIALS, terms, strict=True))
    covered_density = sp.expand(delta.subs({x: 2*u, f: c/2}))
    j_u, j_c, j_sum = (line_index(root, p1) for root in (u, c, u+c))
    old_determinant_index = ordinary_eta_cs_certificate()
    require(old_determinant_index["charge_two_singlet_is_a_genuine_gauge_representation"]
            and sp.sympify(old_determinant_index["J2_in_integral_determinant_class"]).subs(
                sp.Symbol("p"), p1) == j_c,
            "the independent V96 Spin^c(11) determinant normalization changed")
    differential_cup = -6*u**3-c**3+10*u*c*c+2*u*u*c
    double_index = j_u+2*j_sum-4*j_c
    require(sp.expand(2*covered_density-double_index-differential_cup) == 0
            and sp.expand(covered_density.subs(c, 0)-3*j_u/2+3*u**3) == 0,
            "the diagonal polynomial does not match the claimed doubled spin index")
    # (S2)^3 has p1=0 and c1(M)=(1,1,1), with cube 6.
    normal_period = 6*covered_density.subs({c: 0, p1: 0}).coeff(u, 3)
    # CP3 at normal class zero with E=L_c+1^4 has c=H, p1=4H^2 and integral H^3=1.
    gauge_period = covered_density.subs({u: 0, p1: 4*c*c}).expand().coeff(c, 3)
    require((normal_period, gauge_period) == (-sp.Rational(33, 2), -sp.Rational(1, 2)),
            "the independent quantization witnesses lost their half periods")
    return {
        "fixed_stratum_increments": {
            point: {name: str(value) for name, value in row.items()}
            for point, row in points.items()
        },
        "scope": (
            "Conditional diagonal AP isotropy with the same geometric rotation and V93 kernel. "
            "The comparison is relative to the old fixed response. The period tests assume "
            "independent ordinary tangent spin, a genuine normal line root, and arbitrary "
            "admissible connected gauge bundles on closed spin six-manifolds. They do not "
            "assert that this whole category is realized by the frozen compact orbifold."
        ),
        "characteristic_classes": {
            "x": "normal SO(2) class",
            "u": "c1 of a chosen normal Spin(2) line, x=2u",
            "f": "V93 continuous U(1)_8 curvature in covering normalization",
            "c": "c1 of the Spin^c(11) gauge determinant, c=2f",
            "p1": "first Pontryagin class of the tangent bundle",
            "normalization_source": (
                "V94 uses 2f=c with c=c1(E) mod 2 in the U(5) reduction. V96 identifies "
                "the physical determinant character (g,z)->z^2 of Spin^c(11). The tangent "
                "spin condition in this test is separate from that gauge-group quotient."
            ),
        },
        "z00_delta_in_covering_classes": str(delta),
        "z00_delta_in_integral_generators": str(covered_density),
        "period_class_mod_Z": "(integral J(u) - integral c^3)/2 mod Z, where J(t)=t^3/6-t*p1/24",
        "period_witnesses": {
            "normal_only": {
                "manifold": "(S2)^3 with product spin structure, c=0 and u the sum of sphere generators",
                "integral_u_cubed": 6, "integral_J_u": 1, "integral_delta": str(normal_period),
            },
            "gauge_only": {
                "manifold": "CP3 with tangent spin, u=0, and c the positive generator H",
                "gauge_bundle": "E=L_H+1^4 with determinant c=H, giving c=c1(E) mod 2. In the U(2)xU(3) reduction put L_H in E_w and take K trivial.",
                "p1": "4H^2", "integral_J_c": 0, "integral_delta": str(gauge_period),
            },
        },
        "minimum_integral_multiple_on_spin_product_domain": 2,
        "double_delta_quantization": {
            "integer_spin_eta_index_terms": "J(u)+2 J(u+c)-4 J(c)",
            "integral_differential_cup_terms": str(differential_cup),
            "construction": (
                "Use integer powers of exponentiated reduced eta for the three genuine lines "
                "with roots u, u+c, and c. Use degree-six differential cup characters for "
                "the other terms. Invert this action for the doubled positive-corner delta "
                "and reverse its sign at the other order-four corner."
            ),
            "cancels_the_single_corner_delta": False,
        },
        "independent_single_corner_Weyl_or_absolute_CS_repair_exists": False,
        "obstruction": (
            "Any genuine localized Weyl representation defines an integer twisted spin index "
            "on these examples, and an absolute quantized spin Chern-Simons response has "
            "integral curvature periods. Their sum cannot supply the half period at either "
            "witness. Mixed R and nonabelian polynomials cannot alter the normal-only witness "
            "with those gauge curvatures turned off."
        ),
        "remaining_scope": (
            "The opposite signs of the two increments leave correlated, relative or "
            "isotropy-dependent inflow open. The separate corner fillings may not be varied "
            "independently in such a construction. Neither a microscopic Green-Schwarz "
            "term nor a supersymmetric orbifold gluing law is proved here."
        ),
    }
