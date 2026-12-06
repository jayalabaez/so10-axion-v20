"""Integral Thom classes of the quarter-turn sections and the translation-sign line."""


def normalize_class(coefficients, deck_order):
    degree, base, translation = coefficients
    return (degree, base % deck_order, translation % 2)


def fixed_section_classes(deck_order):
    """H² coordinates relative to the origin Thom class, deck line and translation sign."""
    if deck_order < 4 or deck_order % 4:
        raise ValueError("the deck group must act through a primitive quarter-turn")
    normal = deck_order // 4

    def from_sections(degree, origin, diagonal):
        # The origin divisor restricts to N at the origin and to zero at the
        # diagonal fixed point. The translation sign restricts there to 0 and n/2.
        base = (origin - degree*normal) % deck_order
        difference = (diagonal - base) % deck_order
        if difference not in (0, deck_order//2):
            raise ValueError("incompatible torus degree and restriction characters")
        return (degree, base, int(difference != 0))

    return {
        "E0": from_sections(1, normal, 0),
        "E1": from_sections(1, 0, normal),
        "E2": from_sections(2, 0, 0),
        "N": from_sections(0, normal, normal),
        "d": from_sections(0, 0, deck_order//2),
    }


def sum_divisors(classes, weights, deck_order):
    coefficients = [sum(weight*classes[key][i] for key, weight in weights.items()) for i in range(3)]
    return normalize_class(coefficients, deck_order)


def effective_c4_restriction_products():
    # Effective C4 fixed orbit orders. Excision off the three orbits proves
    # H^4 is detected by their restrictions (the complement quotient is a surface).
    orders = (4, 4, 2)
    restrictions = {
        "E0": (1, 0, 0), "E1": (0, 1, 0), "E2": (0, 0, 1),
        "N": (1, 1, 1), "d": (0, 2, 1),
    }

    def cup(left, right):
        return [a*b % n for a, b, n in zip(restrictions[left], restrictions[right], orders, strict=True)]

    return {"d_square": cup("d", "d"), "N_E2": cup("N", "E2"), "N_d": cup("N", "d"),
            "N_square": cup("N", "N"), "N_E0": cup("N", "E0")}


def build_origin_thom(v130):
    smooth = v130["smooth_tensor"]
    target = smooth["integral_tadpole"]["required_pi_push_magnetic_current_lens_Z8"]
    if target != [0, 4] or smooth["gauge_translation_signs"] != [1, 1, -1, -1, -1]:
        raise ValueError("the V130 torus and magnetic projection changed")
    universal, lens = fixed_section_classes(4), fixed_section_classes(8)
    for order, classes in ((4, universal), (8, lens)):
        if (sum_divisors(classes, {"E0": 1, "E1": 1, "E2": -1}, order) != classes["N"]
                or sum_divisors(classes, {"E1": 2, "E2": -1}, order) != classes["d"]):
            raise ValueError("the fixed-section divisor relations failed")
    products = effective_c4_restriction_products()
    if products["d_square"] != products["N_E2"] or products["d_square"] != [0, 0, 1]:
        raise ValueError("fixed-point restrictions fail to reproduce d²")
    coarse = {key: list(sum_divisors(lens, {key: degree}, 8))
              for key, degree in (("E0", 4), ("E1", 4), ("E2", 2))}
    if any(value != [4, 0, 0] for value in coarse.values()):
        raise ValueError("a coarse local divisor has an unexpected pullback")
    return {
        "scope": "Universal flat pointed square-torus family with C4 action by J. "
                 "E0,E1 denote integral Thom classes of the z00,z11 sections and "
                 "E2 of the degree-two z10,z01 orbit. N is the vertical normal line. "
                 "d is the common sign of both translations, trivial on the origin deck.",
        "degree_two_basis": ["origin divisor", "primitive deck line", "translation sign"],
        "degree_two_coordinates_universal_C4": {k:list(v) for k,v in universal.items()},
        "degree_two_coordinates_lens_C8": {k:list(v) for k,v in lens.items()},
        "degree_two_proof": "The abelianization of Z² semidirect C_n is C_n x C2, since "
                    "coker(J-1)=C2. Its two characters generate torsion H² by Bockstein. "
                    "Rational H² of T²//C_n has rank one by finite averaging. The "
                    "origin Thom class has fibre degree one and splits off the free summand. "
                    "This also holds on W=(S³ x T²)/C8 by transfer. At z00 the normal "
                    "is the quarter-turn and d is trivial. At (1/2,1/2), lifting the "
                    "deck uses (1,0)J, so d restricts to the sign. These two "
                    "restrictions and the fibre degree uniquely determine each class.",
        "universal_relations": ["N=E0+E1-E2", "d=2E1-E2", "d²=N E2"],
        "effective_C4_degree_four_restrictions": products,
        "cup_proof": "The strata are disjoint and the vertical normal is N, so "
                     "Ei Ej=0 for i!=j and Ei²=N Ei. Squaring d=2E1-E2, using 4N=0, "
                     "gives d²=N E2. Independently, in the effective C4 Borel space the "
                     "complement of the invariant disks is free with a two-dimensional "
                     "quotient. Excision, Thom and the pair sequence give H⁴=C4 x C4 x C2 "
                     "with restriction to each orbit multiplication by its primitive "
                     "Euler class on the corresponding H². Both classes have coordinates (0,0,1).",
        "C8_lifted_identity": "d²=2N E0=j00_!(2N). Indeed E2=2E0-2N+d. When N=2M "
                            "and 8M=0, Nd=0 and 2N²=0. This is a full integral equality "
                            "on every pullback of the lifted flat pointed family.",
        "flat_refinement": "The flat differential products d², N·E2 and (on the lift) "
                           "2N·E0 are defined by cupping the flat character of their flat factor "
                           "with the integral class of the other. On the universal Borel spaces "
                           "with finite deck group, H³(R)=H³(T²;R)^deck=0. The Bockstein "
                           "injects H³(R/Z) into H⁴(Z), so the equal characteristic classes "
                           "give equal flat characters, preserved by pullback.",
        "primitive_lens_independent_check": "By Poincare duality H⁴(W)=H1(W)=C8 x C2. "
                           "The V130 pushforward fixes the deck coordinate of d² to 4. "
                           "For a the mod-two translation character, r2 c1(d)=Sq¹a=a². "
                           "The translation coordinate is detected by integrating a⁵. "
                           "Sq²(a³)=a⁵, and the spin manifold W has Wu class v2=0. "
                           "Thus PD(d²)=(4,0), exactly four times the origin deck loop.",
        "smooth_degree_four_PD_d_square": [4,0],
        "nonbasic_current": "For basic determinant flux F the class d²+F d is represented "
                            "by 2F E1+(N-F)E2, or on the lifted family by 2N E0+F(2E1-E2). "
                            "The latter exhibits the residual after adding the V130 origin current. "
                            "These identities specify integral classes and signed supported currents.",
        "coarse_divisor_pullbacks_lens": coarse,
        "coarse_image_degree_two": ["4E0","primitive base lens class u"],
        "coarse_obstruction": "The coarse total lens family is L(8,1) x (T²/C4), since "
                              "deck rotation acts trivially on the coarse sphere. Pullback of "
                              "its generating point divisor is 4E0 by the local map z→z⁴. "
                              "By Kunneth, in the external S²-flux summand all integral "
                              "degree-four coarse classes therefore have coefficients in "
                              "<4E0,u> inside H²(W)=Z E0 + C8 u + C2 d. An odd coefficient "
                              "of F d cannot come from any integral coarse current. The orbit "
                              "Thom classes used in the displayed repair are on the smooth "
                              "family with its C4 symmetry.",
        "primary_reference": "https://arxiv.org/abs/1509.09194",
    }
