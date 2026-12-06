"""Anomaly pullback to a finite cover of the V119 ordinary and split slices."""

from fractions import Fraction
from itertools import product

import sympy as sp

from susy_v113_compact_wall_monodromy_audit import require
from v118_full_smooth_index import mod2_rank


def cover_spin_filling():
    """Keep the fourth-root relation and both extended finite lines on a filling."""
    e, k, z, a, B, q_w, q_c, r_c = generators = sp.symbols("e k z a B q_w q_c r_c")
    half_degrees = (1, 1, 1, 1, 1, 2, 2, 3)
    # c1(E_c) = 4z - 2k - e, hence c1(E_c) = e mod 2.
    squares = (e**2, k**2, z**2, a**2, B**2, e*q_w, e*q_c+r_c, e*r_c)

    def basis(degree):
        return [powers for powers in product(*(range(degree//w+1) for w in half_degrees))
                if sum(w*n for w, n in zip(half_degrees, powers, strict=True)) == degree]

    def rank(domain, target):
        columns = {powers: i for i, powers in enumerate(target)}
        rows = []
        for powers in domain:
            monomial = sp.prod(x**n for x, n in zip(generators, powers, strict=True))
            image = sum(sq*sp.diff(monomial, x) for sq, x in zip(squares, generators, strict=True))
            terms = sp.Poly(image, *generators, modulus=2).terms()
            rows.append(sum(1 << columns[powers] for powers, coefficient in terms if coefficient))
        return mod2_rank(rows)

    h4, h6, h8 = (basis(degree) for degree in (2, 3, 4))
    outgoing = rank(h4, h6)
    incoming = rank(h6, h8)
    require(outgoing + incoming == len(h6), "a cover-compatible spin filling was not proved")
    return {
        "extended_group": "G_tilde x U(1)_a x U(1)_B",
        "polynomial_cohomology": (
            "The projection (det E_w,K,Z) of G_tilde onto U(1)^3 has kernel SU(2)xSU(3). "
            "Its universal c2(E_w), c2(E_c), c3(E_c) restrict to fiber generators. "
            "Their monomials give the integral Leray-Hirsch basis over the polynomial base."
        ),
        "mod2_dimensions_H4_H6_H8": [len(h4), len(h6), len(h8)],
        "AHSS_only_total_degree_seven_entry": [6, 1],
        "AHSS_incoming_d2_rank": incoming,
        "AHSS_outgoing_d2_rank": outgoing,
        "spin_bordism_degree_seven": 0,
        "APS_filling": (
            "The only total-degree-seven term is killed by the two d2 maps dual to Sq^2. "
            "Integral homology is free and even, so reduction before the incoming d2 loses no rank. "
            "On this filling extend the C4 and C16 lines as continuous lines and use b=8B. "
            "The gauge lift, its fourth-root isomorphism, and the boundary connections extend together."
        ),
    }


def smooth_index_pullback(v117, v118):
    """Check every monomial of three times the covered residual signed index."""
    a, b, h, s1, s2, lam, B, H, S, Lam = sp.symbols("a b h s1 s2 lam B H S Lam")
    smooth = v118["all_background_ordinary_smooth_index_response"]
    density = sp.sympify(smooth["all_smooth_mixed_inverse"]["bare_APS_density_I8"].replace("lambda", "lam"))
    retune = v117["retuned_same_spectrum_branch"]
    require(retune["odd_and_charge_two_difference"] == [16, 6]
            and not retune["pure_ordinary_inverse_required"], "the V117 pure D_R certificate changed")
    pure_dr = density.subs({b: 0, h: 0, s1: 0, s2: 0})
    line_density = (a**4-lam*a**2)/24
    require(sp.expand(pure_dr + 16*line_density + 6*line_density.subs(a, 2*a)) == 0,
            "the residual does not subtract the V117 pure D_R index")

    covered = sp.expand(3*(density-pure_dr).subs({h: 4*H, s1: 2*S, b: 8*B}))
    on_filling = sp.Poly(covered, a, B, H, S, s2, lam)
    require(all(coefficient.is_Integer for coefficient in on_filling.coeffs()),
            "the covered filling polynomial is not integral before the Wu argument")
    on_boundary = sp.Poly(covered.subs(lam, 2*Lam), a, B, H, S, s2, Lam)
    levels = {"contains_a": [], "contains_B_but_no_a": []}
    for powers, coefficient in on_boundary.terms():
        a_power, B_power = powers[:2]
        order = 4 if a_power else 16
        require((a_power or B_power) and coefficient % order == 0,
                "an integral boundary term survives a flat line order")
        levels["contains_a" if a_power else "contains_B_but_no_a"].append(int(coefficient))
    return {
        "ancestor_APS_density_I8": str(density).replace("lam", "lambda"),
        "subtracted_pure_D_R_density": str(pure_dr).replace("lam", "lambda"),
        "pure_D_R_subtraction": (
            "The V117 lens coordinates detect the order-64 ordinary spin bordism bound for BC4. "
            "The retuned pure D_R character vanishes on those generators. Its signed density is "
            "minus 16 times the charge-one and minus 6 times the charge-two relative line index."
        ),
        "third_multiple_residual_covered_APS_density_I8": str(covered).replace("lam", "lambda"),
        "multiples_by_flat_factor_after_Wu": levels,
        "boundary_lambda_divisibility": (
            "For any closed spin seven-manifold, w4=v4=0 because Sq^4 vanishes on degree three. "
            "Hence lambda=p1/2 has even integral characteristic. For a flat differential factor "
            "its cup product uses the integral characteristic of the other factor. We use this "
            "divisibility only on the boundary, after verifying integrality on the spin filling."
        ),
        "two_primary_index": (
            "Write u=rho-1 and v=sigma-1 in flat differential K. The binomial relations give "
            "4u in (u^2) and 2v in (v^2). Because a product with a flat K class uses the other "
            "factor's underlying K class, u^5=v^5=0 on a seven-complex: the other four factors "
            "are in skeletal filtration F^2 and multiply into F^8. Thus 4^4u=2^4v=0. The signed "
            "relative Dirac pairing lies in the subgroup these classes generate over ordinary K, "
            "so its exponent is two-primary. Multiplying by three is injective on that subgroup."
        ),
        "ordinary_smooth_fermion_character_trivial_on_cover": True,
    }


def inherited_tensor_and_split(v118, v119):
    """Reduce the ordinary even-U differential cup and the split wall sign."""
    relative = v119["prescribed_smooth_and_split_response"]
    beta, h, s, k, ell, lam = sp.symbols("beta h s k ell lam")
    def parse(value):
        return sp.sympify(value.replace("lambda", "lam"), locals={"beta": beta})

    y1, _ = map(parse, relative["inherited_connected_Y"])
    delta = [sp.expand(parse(x).subs(s, h-2*k)) for x in relative["relative_Y_shift"]]
    require(y1 == lam-2*ell-60*h**2
            and delta == [-64*beta**2-116*beta*h-4*beta*k, -16*beta**2-38*beta*h+2*beta*k],
            "the inherited tensor character differs from V119")
    split = v118["parity_external_and_split_wall"]["retuned_split_joint_wall"]["total_split_character"]
    require(split == relative["split_wall_inverse"] == "(-1)^<a_bar*h_bar*c1(E_c)_bar + p^3*h_bar,[Y]>",
            "the inherited split character differs from V118/V119")
    return {
        "relative_Y_shift_after_s_equals_h_minus_2k": list(map(str, delta)),
        "ordinary_smooth_even_U_proof": (
            "Already on the original ordinary slice, 4 beta=0 in differential cohomology, so "
            "Delta Y1=0 and Delta Y2=2 beta (k-19h) has order at most two. The characteristic of "
            "Y1 is even by the spin-seven Wu relation. Hence the V119 relative even-U differential "
            "cup Y1 Delta Y2 vanishes. This uses the fixed inherited source and cup convention."
        ),
        "ordinary_smooth_tensor_character_trivial_on_original_slice": True,
        "split_character_before_cover": split,
        "split_character_trivial_on_cover": True,
        "split_proof": "Every term in the split wall exponent contains h mod 2, which is zero on the cover.",
    }


def minimality(v118, index):
    """Exclude lower two-primary factors in this product-cover ansatz."""
    a, b, h, s1, s2, lam, m, t = sp.symbols("a b h s1 s2 lam m t")
    density = sp.sympify(index["ancestor_APS_density_I8"].replace("lambda", "lam"))
    raw = v118["retuned_smooth_D_R_gauge_products"]["circle_product_and_global_refinement_obstruction"]
    slope = density.coeff(a).subs(b, 0)
    require(slope.subs(s2, s1**2-2*sp.Symbol("d")).expand() ==
            sp.sympify(raw["raw_vector_minus_hyper_holonomy_weighted_index"].replace("lambda", "lam")).subs(
                sp.Symbol("s"), s1), "the linear APS term differs from the frozen circle index")
    # Characteristic numbers on CP^3: integral u^3=1, lambda=2u^2.
    circle_index = sp.expand(slope.subs({h: m, s1: m, s2: m**2, lam: 2}))
    congruence = sp.Poly(sp.expand(3*(circle_index.subs(m, 4*t+2)-2)), t)
    require(circle_index.subs(m, 2) == 158 and all(c % 4 == 0 for c in congruence.coeffs()),
            "the CP3 witness does not exclude root degrees without a factor four")

    p_only = density.subs({a: 0, h: 0, s1: 0, s2: 0})
    require(p_only == -265*(b**4-lam*b**2)/24, "the pure parity line coefficient changed")
    rp7 = v118["joint_finite_lens_tests"]["spin_lens_restrictions"]["C2_Klein_diagonal"]
    rp7_values = [Fraction(row["P265_axis_exponent_mod1"]) for row in rp7]
    require(len(rp7_values) == 2 and all(value.denominator == 16 for value in rp7_values),
            "the original parity-axis witness changed")
    smaller = {str(2*m): Fraction(-265*(m**4-2*m**2), 16*m) % 1 for m in (2, 4)}
    require(smaller == {"4": Fraction(3, 4), "8": Fraction(1, 2)}, "the parity lens exclusions changed")
    return {
        "connected_root_degree_must_be_multiple_of_four": True,
        "circle_witness": (
            "On S1 x CP3 take primitive D_R holonomy on S1 and trivial parity. With integral "
            "u^3=1 choose h=s1=m u, E_w=L2+1, E_c=1^3, K trivial. Then s2=m^2 u^2 and "
            "lambda=2u^2. For any root degree d not divisible by four, m=lcm(d,2)=2 mod 4 "
            "gives an actual root and weighted index 2 mod 4, so the ordinary phase is -1."
        ),
        "circle_weighted_index": str(circle_index),
        "original_C2_parity_exponents_mod1": list(map(str, rp7_values)),
        "parity_lens_third_multiple_exponents_mod1_up_to_orientation": {
            order: str(value) for order, value in smaller.items()
        },
        "parity_lens_proof": (
            "On L^7_{2m}(1,1,1,1) use the spin lift induced by four identical line rotations. "
            "Then lambda=2u^2, the pulled-back sign has b=m u, and the primitive flat linking "
            "value is ±1/(2m). Three times the pure parity density has integral levels for m=2,4. "
            "Its nontrivial phases, together with RP7, exclude C2, C4 and C8 on the parity axis. "
            "An odd factor in a cyclic cover restricts to the same sign on its 2-primary subgroup."
        ),
        "minimality_scope": (
            "Product covers using a root of L2 and a cyclic parity cover, with D_R fixed. The two "
            "axis exclusions are independent. This does not classify entangled or higher extensions."
        ),
    }


def build_minimal_product_cover(v117, v118, v119):
    """Construct the covered anomaly certificate from the parent audit reports."""
    index = smooth_index_pullback(v117, v118)
    return {
        "cover": {
            "connected": "G_tilde={(g,z) in G x U(1): z^4=L2(g)} -> G",
            "connectedness": "L2 has primitive winding (1,1,2) on pi1(G)=Z^3, so the root cover is connected.",
            "finite": "C4_D_R x C16 -> C4_D_R x C2_P, identity on D_R and reduction modulo two on parity",
            "central_kernel_invariant_factors": [4, 8],
            "central_kernel_order": 32,
            "root_c1": "h=4H, s1=4H-2k=2S, b=8B, 4 a=16 B=0 for the two flat lines",
            "local_gauge_algebra_and_particle_representations_preserved_by_pullback": True,
            "lift_conditions": ["h mod 4=0 in H^2(M,C4)", "delta p=0 in H^2(M,C8) for C16 -> C2"],
            "lift_groupoid": "When nonempty, classes form an H^1(M,C4 x C8) torsor, with automorphisms H^0(M,C4 x C8).",
        },
        "cover_compatible_spin_filling": cover_spin_filling(),
        "smooth_relative_index": index,
        "inherited_tensor_and_split": inherited_tensor_and_split(v118, v119),
        "minimality_within_product_ansatz": minimality(v118, index),
        "ordinary_smooth_character_trivial_on_cover": True,
        "split_character_trivial_on_cover": True,
        "scope": (
            "This is a theorem about the prescribed ordinary smooth and split wall anomaly characters "
            "after changing the global form. The ordinary covering proof uses independent spin and "
            "finite backgrounds. The split result uses the inherited split or fixed atlas character. "
            "It leaves a coherent microscopic six-dimensional sector on the original backgrounds, "
            "and the nonsplit orbifold anomaly and its gluing law, open."
        ),
    }
