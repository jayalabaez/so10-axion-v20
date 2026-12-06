"""A gauge-covariant chiral zero mode on the V116 unit-winding spacetime plane."""

from fractions import Fraction


def angular_coefficients(ell, adjoint=False):
    """Constant and gauge coefficients in each diagonal radial numerator."""
    k_f, k_g = -1, -3
    if adjoint:
        return ((-ell-1, k_f), (ell-1, -k_g))
    return ((ell, -k_f), (-ell, k_g))


def trial_profile(radius):
    """Return M, a, w for the dimensionless, finite-energy plane example."""
    if radius < 0:
        raise ValueError("radius must be nonnegative")
    h = (1+radius**2)**Fraction(-1, 2)
    g = radius*h
    # Factor 1-h = r² h²/(1+h) to retain the regular core at tiny r.
    a = (g*g/(1+h))*(2+2*h-2*h*h-h**3)/4
    return g**3, a, 1+h


def build_straight_string(v116):
    winding = v116["rigid_vortex_constraints"]
    old = v116["rigid_vortex_numerical_witness"]
    charges = [[4, 0], [-4, 0], [2, 0], [3, 1], [-3, -1]]
    n = winding["unit_B0_joint_winding"]
    gauges = [Fraction(x) for x in old["asymptotic_angular_gauge_fields"]]
    if (winding["winding_field_order"] != ["Phi_+", "Phi_-", "B0", "X", "Xbar"] or
            old["field_order"] != ["Phi_plus", "Phi_minus", "B0", "X", "Xbar"] or
            old["charge_matrix"] != charges or n != old["winding_vector"] or n != [2, -2, 1, 0, 0] or
            gauges != [Fraction(1, 2), Fraction(-3, 2)] or
            [sum(q*x for q, x in zip(row, gauges, strict=True)) for row in charges] != n):
        raise ValueError("the V116 charge, unit winding or vacuum gauge data changed")
    annuli = [[r["inner_radius"], r["outer_radius"]] for r in old["runs"] if r["converged"]]
    if (annuli != [[1e-4, 8.0], [1e-4, 12.0], [1e-5, 16.0]] or
            not all(x > 0 for x in old["asymptotic_scalar_magnitudes"])):
        raise ValueError("the V116 finite-annulus or nonzero vacuum input changed")
    return {
        "input_field_order": old["field_order"], "input_scalar_charges": charges,
        "input_windings": n, "input_asymptotic_angular_gauges": list(map(str, gauges)),
        "V116_numerical_annuli": annuli,
        "geometry": (
            "The transverse plane lies inside the four-dimensional spacetime of the z11 wall, "
            "normal to the straight string. The orbifold fibre normal to that wall is a different "
            "plane. Use smooth Cartesian spin and regular gauge; the gauge flux of L is 1/2 "
            "for one unit B0 vortex on the noncompact plane."
        ),
        "unit_core_fluxes_F_G": [str(-gauges[0]), str(-3*gauges[0])],
        "mass_winding_and_core_order": [n[1]+n[2], abs(n[1])+abs(n[2])],
        "hypotheses": (
            "Translation invariance along the string; reduced free Weyl pair with no X charge; "
            "radial smooth external connection a(r)dtheta, a=O(r²) at zero and a->1/2; "
            "s=M(r) exp(-i theta), M=O(r³) with smooth Cartesian core and positive real vacuum "
            "limit after one constant rephasing. Nonnegative real M for the exact count."
        ),
        "regular_radial_channel": (
            "With nabla=d-i k a dtheta, k_F=-1 and k_G=-3, the equal-angular-momentum "
            "zero channel obeys u'=a u/r - M v, v'=-3a v/r - M u. The coefficient matrix "
            "is regular at zero and tends to [[0,-m],[-m,0]] with m>0 at infinity. Its "
            "one-dimensional complex stable space yields an exponentially decreasing "
            "solution which extends regularly to the origin and has finite norm in r dr."
        ),
        "positive_mass_angular_count": {
            "T_mode_angular_labels": ["l", "l"], "T_adjoint_angular_labels": ["l+1", "l-1"],
            "I": "exp integral_0^r 2 a(x)/x dx",
            "T_identity": "(I Re(u* v))' = -I M (|u|² + |v|²)",
            "adjoint_identity": "((r²/I) Re(u* v))' = (r²/I) M (|u|² + |v|²)",
            "boundary_terms": (
                "I tends to 1 at zero. In each nonzero T angular channel smooth components "
                "vanish at zero. Every regular adjoint channel has zero boundary term because "
                "r²/I vanishes there. At infinity the integrating factors are polynomially "
                "bounded and the normalizable solutions decay exponentially. If M>=0, "
                "positive near infinity, each zero integral forces both components to vanish "
                "there and then everywhere by uniqueness."
            ),
            "complex_ker_and_coker": [1, 0],
        },
        "explicit_complete_plane_witness": {
            "profile": "h=(1+r²)^(-1/2), g=r h; scalar magnitudes v_i g^|n_i| in the exact V116 vacuum",
            "gauge": "a=(2-4h²+h³+h⁴)/4, a_X=-3a",
            "mass_and_component_ratio": "M=g³, w=v/u=1+h, unit dimensionless vacuum mass",
            "exact_mode": "u(r)=exp integral_0^r (a(x)/x - M(x) w(x)) dx, v=w u",
            "Riccati_test": "w'= -4 a w/r + M(w²-1)",
            "integration_limits": (
                "a=r²/8+O(r⁴) at zero and 1/2+O(r^-2) at infinity. The spinor is smooth "
                "at zero and its logarithmic derivative tends to -1 at infinity. The "
                "driver and D densities fall as O(r^-4), the scalar gradient terms as "
                "O(r^-6), and the magnetic energy as O(r^-8). These are integrable with "
                "area measure r dr. No finite-radius cutoff is used."
            ),
            "stationary_solution_proved": False,
        },
        "infinite_domain_stationarity_follows_from_V116": False,
    }
