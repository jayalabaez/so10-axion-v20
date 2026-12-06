"""Relative normal-connection response on marked smooth square families."""

from fractions import Fraction

import sympy as sp

import v124_mixed_normal_character as mixed


c, u, u0, p1, path = sp.symbols("c u u0 p1 path")


def relative_density(density):
    """Transgress from u0 to u. The one-form alpha has d alpha = u-u0."""
    varying = u0 + path*(u-u0)
    coefficient = sp.integrate(sp.diff(density, u).subs(u, varying), (path, 0, 1)).expand()
    if sp.expand((u-u0)*coefficient - density + density.subs(u, u0)) != 0:
        raise ValueError("normal-connection transgression failed")
    return coefficient


def point_probe(lines, normal_turns):
    """Circle transport times the four-dimensional index on S² x S²."""
    # Integral c²=2, p1=0; index(L^k)=k². A normal root carries half
    # the specified plane connection difference, including for signed rows.
    return sum(count*k*k*nu*normal_turns/2 for k, nu, count in lines) % 1


def connection_simplices(density):
    """Coefficients of the path, triangle and tetrahedron transgressions."""
    roots = sp.symbols("u0:4")
    # Divided differences of a cubic give the affine simplex integrals.
    # Successive connection differences are one-forms in chronological order.
    weights = [density.subs(u, roots[0])]
    for order in (1, 2, 3):
        last = weights[-1]
        shift = {roots[i]: roots[i+1] for i in range(order)}
        weights.append(sp.cancel((last.xreplace(shift)-last)/(roots[order]-roots[0])))
    if sp.expand(weights[1]-relative_density(density).subs(u, roots[1])) != 0:
        raise ValueError("simplex and cylinder normalizations disagree")
    return weights


def build_geometric_reference(v123, v124, v126):
    original = v123["full_corner_curvature_and_relative_inverse"]["physical_stratum_terms"]
    signed = v124["parity_tagged_inverse"]["physical_strata"]
    sectors = v123["conditional_wall_packets"]["four_quotient_sectors"]
    root_test = v124["marked_affine_normal"]["equivariant_square_root_solutions_for_primitive_normal_at_inertia"]
    if set(original) != {"z00", "z10", "z11"} or any(root_test.values()):
        raise ValueError("the fixed strata or the primitive inertia-root condition changed")
    rows = {}
    for site, row in original.items():
        density = sp.sympify(row["quantized_relative_inverse"], locals={"c": c, "u": u, "p1": p1})
        lines = signed[site]["inverse_signed_lines_k_nu_count"]
        # Under M -> M Lambda only odd normal powers change. Hold L fixed.
        coordinates = mixed.spectrum_coordinates((k,nu,0,nu % 2,n) for k,nu,n in lines)
        charge_L, charge_M = coordinates[4], coordinates[8]
        allowed = {"xi(y*z)": charge_L, "xi(y*w)": charge_M}
        if coordinates != tuple(allowed.get(name, 0) for name in mixed.BASIS):
            raise ValueError("another spin-lift comparison character survived")
        old = sum(count*((k*c+nu*u)**3/6 - (k*c+nu*u)*p1/24) for k, nu, count in lines)
        if sp.expand(density-old) != 0 or density.subs(u, 0) != 0:
            raise ValueError("V123 curvature differs from the signed V124 indices")
        difference = relative_density(density)
        simplex = connection_simplices(density)
        slope = density.expand().coeff(u, 1).coeff(c, 2)
        winding = Fraction(1, 32) if site == "z11" else Fraction(0)
        exponent = point_probe(lines, winding)
        if exponent != Fraction(int(slope))*winding % 1 or not slope.is_Integer:
            raise ValueError("the normal shear disagrees with the product Dirac response")
        rows[site] = {
            "density_P": str(density.expand()), "general_transgression_per_root_difference": str(difference),
            "flat_reference_transgression_per_root_difference": str(difference.subs(u0, 0)),
            "four_manifold_index_slope_per_plane_turn": int(slope),
            "localized_plane_connection_turns": str(winding), "local_relative_eta_mod_one": str(exponent),
            "triangle_per_a01_wedge_a12": str(simplex[2]),
            "tetrahedron_per_a01_wedge_a12_wedge_a23": str(simplex[3]),
            "absolute_root_sign_change_coefficients_g_L_g_M_mod4": [charge_L, charge_M],
        }
    reference = v126["Higgs_defect_fermion_phase"]["comparison_sign"]["sector_coefficients"]
    checks = {}
    for label, sector in sorted(sectors.items()):
        active = sector["active_quotient_packets"]
        phase = sum(Fraction(rows[s]["local_relative_eta_mod_one"]) for s in active) % 1
        total = [sum(rows[s]["absolute_root_sign_change_coefficients_g_L_g_M_mod4"][i]
                     for s in active) % 4 for i in (0,1)]
        d = reference[label]["z11_activation"]
        if phase != Fraction(d, 4):
            raise ValueError("the geometric shear failed on the activated sector")
        checks[label] = {
            "z11_activated": d, "smooth_metric_shear_relative_turns": str(phase),
            "normalized_flat_reference_turns_for_either_lift": ["0", "0"],
            "old_absolute_RP3_x_S2_sign_removed_at_reference": (-1)**d,
            "absolute_root_sign_change_coefficients_g_L_g_M_mod4": total,
            "outside_flat_family_L_trivial_unit_root_flux_RP3_S2_turns": str(Fraction(total[1], 4)),
        }
    z11_density = sp.sympify(rows["z11"]["density_P"])
    cubic = Fraction(z11_density.coeff(u, 3))
    mixed_level = Fraction(z11_density.coeff(u, 2).coeff(c))
    return {
        "category": "smooth marked oriented elliptic torus families with named fibrewise holomorphic quarter-turn, fixed origin and individual order-four strata, smooth metrics, no singular fibres",
        "flat_normal_reference": "evaluation of the Gauss-Manin Hodge eigenline identifies the vertical tangent at each marked point with its dual; polar identification transfers the flat unitary connection to the metric normal",
        "root_difference_form": "alpha=i(nabla_N-nabla_N0)/(4 pi), so d alpha = u-u0 for u=c1(N)_dR/2",
        "normalization": "phase one at the geometric reference connection, with physical determinant, tangential connection and horizontal bundles fixed",
        "point_formulas": rows, "sector_tests": checks,
        "simplex_transport": {
            "triangle": "T01+T12-T02=d S012, with S012=a01 a12 [B c + C(u0+u1+u2)]",
            "tetrahedron": "S123-S023+S013-S012=d V0123, with V0123=C a01 a12 a23",
            "pentagon": "the alternating sum of V on a four-simplex is zero by trilinearity",
            "meaning": "fixed stratum and common determinant/tangent connections; aij are successive normalized half-plane connection differences; the formula regulates their changes at boundaries",
            "z11_even_flux_T4_triangle_turns": str(2*mixed_level/8**2 % 1),
            "z11_T3_tetrahedron_turns": str(cubic/4**3 % 1),
        },
        "example": "S¹ x S² x S², c=x+y and p1=0, with square fibre and a rotation of the horizontal connection supported near z11; its physical normal differs from its flat reference by 1/32 turn",
        "line_ratio_with_a_smooth_root": "APS on a cylinder gives I(nabla_M)/I(nabla_M0), using the same smooth root and spinor convention at both ends; tensoring both ends by a flat sign preserves the ratio",
        "reference_limit": "ordinary curvature and relative transport only; an absolute reference determinant on the full family and a microscopic regulator are additional data",
    }
