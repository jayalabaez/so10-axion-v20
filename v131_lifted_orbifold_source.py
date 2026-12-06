"""Integral tensor-source tests on the vertical spin double cover of the orbifold."""

from itertools import combinations

import sympy as sp


f, u, v, d = sp.symbols("f u v d")
PRODUCTS = ((f*u, 8), (f*v, 8), (u*v, 8), (v**2, 8), (f*d, 2),
            (u*d, 2), (v*d, 2), (d**2, 2))


def reduce_four(expr):
    """Reduce with f²=u²=0, 8u=8v=2d=0; further geometric relations may hold."""
    polynomial = sp.Poly(expr, f,u,v,d)
    if any(sum(powers) != 2 or not coeff.is_Integer for powers, coeff in polynomial.terms() if coeff):
        raise ValueError("expected an integral cohomology operation of degree four")
    return sp.Add(*(int(polynomial.coeff_monomial(term)) % order * term for term, order in PRODUCTS))


def coefficients(expr):
    polynomial = sp.Poly(reduce_four(expr), f,u,v,d)
    return [int(polynomial.coeff_monomial(term)) for term, _ in PRODUCTS]


def tensor_classes(b, tau, normal_spin_shift=0, vacuum_sign=0, horizontal_tag=0):
    # Vertical A rotates all five positive planes by i; the commuting
    # horizontal B_R has trivial SO(11) part. Only color has the Wilson sign.
    plane = 2*v-2*horizontal_tag*u
    roots = [f+plane, plane, plane+d, plane+d, plane+d]
    s = sum(roots)
    c2 = sum(x*y for x,y in combinations(roots,2))
    k = (1+6*horizontal_tag)*u+3*v+vacuum_sign*d
    ell = -c2-2*s*k-2*k**2
    h = s+2*k
    # lambda(Spin(2))=2 c1(half-plane)^2. The lens and sphere tangents
    # have vanishing integral lambda and the square of u vanishes on L8.
    lam = 2*(u+(1+4*normal_spin_shift)*v)**2
    return [reduce_four(lam-level*ell+t*h**2) for level,t in zip(b,tau,strict=True)]


def stabilizer_test(order):
    # At a C_n elliptic point, pull the normal rotation back to its spin
    # double C_(2n). For either spin lift its half-normal root is odd.
    lifted_order = 2*order
    chi = 6 % lifted_order
    return {
        "geometric_stabilizer_order": order, "spin_cover_order": lifted_order,
        "chi_Y_restriction": chi, "required_chi_current": -chi % lifted_order,
        "ordinary_unlifted_H4_image": sorted({4*i % lifted_order for i in range(order)}),
        "supported_unit_charge_root_coefficients": [i for i in range(lifted_order)
                                                    if (chi+2*i) % lifted_order == 0],
    }


def build_lifted_orbifold_source(v116, v119, v130):
    inherited = v119["tensor_lattice_and_tadpole_constraints"]["fixed_continuous_factorization"]["embeddings"]["even_U"]
    if (v116["seven_dimensional_response"]["normal_degree_of_coarse_pullback"] != 4
            or v130["smooth_tensor"]["gauge_translation_signs"] != [1,1,-1,-1,-1]
            or inherited["b"] != [2,-1] or inherited["a"] != [2,2]):
        raise ValueError("the frozen action or fixed-point normal degree changed")
    y1,y2 = tensor_classes(inherited["b"], inherited["source_signs"]["minus_b"]["h_square_coefficient"])
    normal, root = 2*(u+v), u+v
    chi = reduce_four(y1+2*y2)
    # E11-E00=d-N and 4w E00=d² by the independent divisor calculation.
    localized_b = f*(d-normal)+(2*f+2*v)*normal+d**2
    bulk_b = 4*f*u
    w_b = reduce_four(bulk_b+localized_b)
    w_e = reduce_four(-3*root*normal)
    if (reduce_four(w_b-y2) != 0 or reduce_four(y1+2*w_b+w_e) != 0
            or reduce_four(chi-3*root*normal) != 0):
        raise ValueError("the bulk and fixed-stratum currents do not balance the full polynomial")
    # On the diagonal deck the vertical spin character maps to -u and
    # the two rotations cancel as actual rotations on the universal torus.
    free_point = [reduce_four(y.subs({v:-u,d:0}, simultaneous=True)) for y in (y1,y2)]
    if free_point != [0,4*f*u]:
        raise ValueError("the diagonal restriction at a regular torus point changed")
    tag_tests = {}
    for a in range(4):
        tag_y1,tag_y2 = tensor_classes(inherited["b"], [-60,-18], horizontal_tag=a)
        bulk_term = 4*(1+a)*f*u
        wb_tag = reduce_four(bulk_term+localized_b+2*a*u*normal)
        if reduce_four(wb_tag-tag_y2) != 0 or reduce_four(tag_y1+2*wb_tag+w_e) != 0:
            raise ValueError("magnetic current fails under the independent horizontal tag")
        tag_tests[str(a)] = coefficients(tag_y2.subs({v:-u,d:0}, simultaneous=True))[0]
    return {
        "domain": "Ordinary inherited even-U integral characteristics on the Borel family over S2 x L8 x BC8(vertical), with the vertical rotation pulled from C4 to its spin double. The horizontal deck is the primitive B_R lift, with independent horizontal tags zero. The tangent and Spin-c gauge lifts now exist as separate bundles. Additional equivariant torsion corrections are separate action data.",
        "integral_degree_four_basis_for_expansion": [str(term) for term,_ in PRODUCTS],
        "coefficient_moduli": [order for _,order in PRODUCTS],
        "Y1": coefficients(y1), "Y2": coefficients(y2), "chi_Y": coefficients(chi),
        "frozen_lines": "Positive gauge planes have roots (f+2v,2v,2v+d,2v+d,2v+d). The vacuum root K has class u+3v up to the translation sign. The half-normal has class w=u+v, N=2w. Here f is the sphere generator, u the horizontal primitive lens class, v the vertical primitive BC8 class.",
        "annihilator_of_known_string_charge": "chi(p,q)=p+2q is primitive and kills b=(2,-1). chi(Y)=3 lambda-96 h'^2=6w^2.",
        "fixed_restrictions": {str(n):stabilizer_test(n) for n in (2,4)},
        "regular_section": {
            "construction": "Choose a torus point outside all fixed strata and the diagonal deck subgroup (1,-1) in horizontal and vertical C8. Its action on the torus coordinates is the identity and it fixes the chosen point. The induced map from S2 x L8 is disjoint from all fixed strata. On it v=-u, d=0 and N=0.",
            "Y1_Y2_in_units_of_fu_mod8": [int(y.coeff(f*u)) for y in free_point],
            "Y2_in_units_of_fu_for_extra_horizontal_D_R_tag": tag_tests,
            "effect": "4fu is nonzero by integral Kunneth. Every current supported entirely on the orbifold fixed strata restricts to zero here. The conclusion holds for arbitrary lattice charges of those localized currents with the frozen sources.",
        },
        "integral_balancing_coupling": {
            "known_charge": [2,-1], "additional_lattice_vector": [1,0],
            "known_charge_current": "W_b=4fu + f(E11-E00) + (2f+2v)N + 4w E00",
            "additional_charge_current": "W_e=-3w N, with N=E00+E11-E2. E2 is the single degree-two orbit divisor.",
            "horizontal_tag_extension": "For tag D_R^a the formula replaces 4fu by 4(1+a)fu and adds 2au N to W_b. W_e is unchanged. The bulk term vanishes for odd a. Both fixed-period tests survive at every a.",
            "Y_plus_b_Wb_plus_e_We": [coefficients(y1+2*w_b+w_e), coefficients(y2-w_b)],
            "interpretation": "4fu is a bulk class on this family. The other displayed terms are integral supported section classes by the divisor relations. This formal magnetic current is defined after the spin lift. The existence of the additional string in the physical spectrum, its tension, the descent of this construction and its full phase are open.",
        },
    }
