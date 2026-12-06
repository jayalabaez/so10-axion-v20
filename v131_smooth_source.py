"""Full integral even-U source on the primitive marked smooth lens family."""

from itertools import combinations


# Degree two is written in F (sphere), u (lens), d (translation sign).
# F²=u²=0 as integral classes by pullback and dimension.
MONOMIALS = ("Fu", "Fd", "ud", "d_squared")
MODULI = (8, 2, 2, 2)


def product(left, right):
    f, u, d = left
    g, v, e = right
    return (f*v+g*u, f*e+g*d, u*e+v*d, d*e)


def scale_sum(*terms):
    return tuple(sum(coefficient * row[i] for coefficient, row in terms) for i in range(4))


def reduced(row):
    return [x % order for x, order in zip(row, MODULI, strict=True)]


def integral_sources(plane_classes, vacuum, b, tau):
    """Evaluate ell=-c2(E)-2s k-2k² and Y=lambda-b ell+tau h'²."""
    s = tuple(map(sum, zip(*plane_classes, strict=True)))
    h = tuple(x+2*y for x,y in zip(s,vacuum,strict=True))
    c2 = scale_sum(*[(1, product(x,y)) for x,y in combinations(plane_classes,2)])
    ell = scale_sum((-1,c2), (-2,product(s,vacuum)), (-2,product(vacuum,vacuum)))
    h_squared = product(h,h)
    return {
        "ell": reduced(ell), "h_squared": reduced(h_squared),
        "Y": [reduced(scale_sum((-bb,ell),(tt,h_squared))) for bb,tt in zip(b,tau,strict=True)],
    }


def lens_sources(flux, dr, b=(2,-1), tau=(-60,-18), vacuum_translation=0, deck_external=1):
    """Fixed vector translations; deck_external=1 is the V113/V115 raw lift."""
    # The D_R gauge twist is [qhat^-1,zeta]. Each vector plane sees
    # zeta^-2 and the exterior vacuum times external-one sees zeta^6.
    planes = [(flux,-2*dr,0),(0,-2*dr,0)]+[(0,-2*dr,1)]*3
    vacuum = (0,deck_external+6*dr,vacuum_translation)
    return integral_sources(planes, vacuum, b, tau)


def build_smooth_source(v113, v115, v116, v119, v130):
    inherited = v130["smooth_tensor"]
    raw = v113["compact_classical_wall_lift"]["R_compensated_variant"]
    ratio = v115["inflow_obstructions"]["induced_gauge_ratio"]
    lines = v116["stratum_line_descent"]
    z00 = lines["strata"]["z00"]
    if ("D_R=A^-1 B_R" not in raw["construction"] or raw["B_R_theta"] != "1"
            or ratio["central_component"] != "g=[qhat^-1,zeta] with g^4=1 in the gauge quotient."
            or ratio["central_twist"] != "E_w and E_c tensor rho^-1, L2 tensors rho."
            or (z00["L2_isotropy_exponent_mod8"],z00["bare_vacuum_exponent_mod8"]) != (0,3)
            or inherited["gauge_translation_signs"] != [1,1,-1,-1,-1]
            or inherited["integral_tadpole"]["required_pi_push_magnetic_current_lens_Z8"] != [0,4]):
        raise ValueError("the geometric lift, gauge action or frozen translations changed")
    fixed = v119["tensor_lattice_and_tadpole_constraints"]["fixed_continuous_factorization"]["embeddings"]["even_U"]
    b, tau = fixed["b"], fixed["source_signs"]["minus_b"]["h_square_coefficient"]
    if fixed["a"] != [2,2] or b != [2,-1] or tau != [-60,-18]:
        raise ValueError("the frozen even hyperbolic tensor factorization changed")
    unit = lens_sources(1,0,b,tau)
    comparison = lens_sources(1,0,b,tau,deck_external=0)
    horizontal = {str(a):lens_sources(1,a,b,tau)["Y"] for a in range(4)}
    for dr in range(4):
        for flux in (-2,0,1,3):
            value = lens_sources(flux,dr,b,tau)
            if (value != lens_sources(flux,dr,b,tau,vacuum_translation=1)
                    or value["Y"] != [[4*flux % 8,0,0,0],
                                      [(6+4*dr)*flux % 8,flux % 2,0,1]]):
                raise ValueError("the integral mixed source or its sign-lift invariance changed")
    return {
        "domain": "X=S² times P with P=(S³ times T²)/C8, primitive lens deck and inherited compensated lift B_R. Pull back the benchmark sphere connection with Ew=F+1, Ec=1³, K=1 before adding the frozen deck and translation actions.",
        "degree_four_coordinates": list(MONOMIALS), "coordinate_moduli": list(MODULI),
        "raw_gauge_lift": "A carries [qhat,1]; D_R carries [qhat^-1,zeta]. Thus B_R=A D_R has trivial five-plane rotation and primitive charge-one external phase zeta at the origin. The five translation signs are (+,+,-,-,-). K is the exterior vacuum of Spin(11) tensored by external charge one. Its character on B_R is zeta. An order-two translation sign on K drops out of the integral sources.",
        "charge_of_independent_D_R": "The gauge vector on each plane has weight -2 in C8 units. The exterior vacuum contributes +5 and external charge one contributes +1, so K has weight 6. At the vertical generator A the bare vacuum has weight -5=3 modulo eight, agreeing with V116.",
        "lambda": "The spin tangent splits as the pullbacks of the lens tangent, the sphere tangent and a real plane with spin root M. The first two half-Pontryagin classes vanish by dimension; the last is 2u²=0 by pullback from the lens. Thus the integral lambda on X is zero.",
        "integral_weak_color_roots_at_unit_flux": ["F","0","d","d","d"],
        "external_and_vacuum_at_zero_horizontal_tag": "h'=F+2u+d and k=u up to a translation sign",
        "raw_primitive_unit_flux": unit,
        "unit_flux_Y_by_horizontal_DR_weight": horizontal,
        "formal_untwisted_external_deck_comparison": comparison,
        "comparison_scope": "Forgetting the frozen charge-one deck factor in K sets deck_external=0 at a=0. This changes the Fu terms in both sources and preserves their V130 pushforwards. It is a different ordinary bundle.",
        "general_sphere_flux": "Write F for the unit generator and n for its flux. With independent horizontal D_R weight a, Y1=4n Fu and Y2=(6+4a)n Fu+n Fd+d². The V130 decorations preserve the ordinary source. Gauge twists outside this specified family may change the answer.",
        "gauge_inputs": {"V113":v113["core_sha256"], "V115":v115["core_sha256"],
                         "V116":v116["core_sha256"], "V119":v119["core_sha256"],
                         "V130":v130["core_sha256"]},
        "scope": "Integral Bianchi class on the smooth covering seven-manifold. The equivariant differential trivialization and microscopic string dynamics require separate data.",
    }
