"""Scope tests for finite and single-stage higher symmetry extensions."""

from fractions import Fraction


def build_higher_extension_tests(v119, v118):
    if v119["parent_core_sha256"] != v118["core_sha256"]:
        raise ValueError("V119 does not descend from the supplied V118 core")

    witness = v119["source_free_index_crosscheck"]
    line_indices = witness["unit_line_indices_k0_through_4"]
    if witness["manifold_data"] != (
        "A Wall spin six-manifold with H^2=Z h, integral h^3=2, p1=64 h^2 and b3=4."
    ):
        raise ValueError("The source-free Wall manifold data changed")
    if line_indices != [0, -5, -8, -7, 0]:
        raise ValueError("The Wall line indices changed")

    wall_pairing = 2
    restricted_circle_index = (2 * (wall_pairing + line_indices[1])) % 4
    for row in witness["crosscheck_against_full_APS"]:
        if (
            row["weighted_Dirac_index"] % 4 != restricted_circle_index
            or row["source_class_coefficients"] != [0, 0]
            or row["fermion_phase"] != "-1"
            or row["ordinary_tensor_ratio"] != "1"
        ):
            raise ValueError("The source-free circle phase or source changed")

    lens_rows = v118["joint_finite_lens_tests"]["spin_lens_restrictions"]["C4_diagonal"]
    parity_exponents = tuple(Fraction(row["P265_axis_exponent_mod1"]) for row in lens_rows)
    if parity_exponents != (Fraction(1, 4), Fraction(3, 4)):
        raise ValueError("The two pure parity C4 lens exponents changed")

    split_inverse = v119["prescribed_smooth_and_split_response"]["split_wall_inverse"]
    if split_inverse != "(-1)^<a_bar*h_bar*c1(E_c)_bar + p^3*h_bar,[Y]>":
        raise ValueError("The split response changed")

    return {
        "ancestor_cores": {"V118": v118["core_sha256"], "V119": v119["core_sha256"]},
        "ordinary_finite_extensions_over_fixed_connected_group": {
            "hypothesis": (
                "An ordinary finite-kernel extension of the reduced symmetry whose identity "
                "component maps isomorphically onto the original connected gauge group."
            ),
            "lift": (
                "The flat circle bundle lifts by choosing any preimage of a generator of "
                "C4_D. Its powers define a homomorphism from pi1(S1)=Z. Conjugation by "
                "that preimage on the connected component is trivial because its projection "
                "is central and the projection is injective on that component. The same "
                "connected bundle over the Wall manifold therefore combines with the lift."
            ),
            "inherited_circle_exponent_mod1": str(Fraction(restricted_circle_index, 4)),
            "inherited_tensor_ratio": "1",
            "pullback_trivializes_inherited_response": False,
        },
        "one_stage_parity_postnikov_extensions": {
            "hypothesis": (
                "On restriction to the pure parity axis, the background projection is "
                "a fibration with fiber K(A,d-1), for a finite abelian C2-module A "
                "and a single Postnikov class k in H^d(BC2;A), d >= 3."
            ),
            "proof": {
                "periodicity": (
                    "Cup product by the canonical generator x of H^2(BC2;Z) gives "
                    "cyclic group cohomology periodicity with local coefficients. "
                    "For q:C4 -> C2 and t the canonical generator on BC4, q*x=2t."
                ),
                "odd_degree": (
                    "Write d=2j+1 and k=c*x^j, j>=1. H^1(BC2;A)=ker(1+g)/(g-1)A "
                    "is killed by 2 since 2c=(1-g)c on ker(1+g). Thus q*c*(2t)^j=0."
                ),
                "even_degree": (
                    "Write d=2j and k represented by u*x^j for u in A^C2, j>=2. "
                    "Its pullback is represented by 2^j*u*t^j. On the factored C4 "
                    "module, 4u=N_C4(u) is zero in positive even cohomology, so q*k=0."
                ),
                "obstruction": (
                    "The spin scalar lens L^7(4) with parity q of its standard "
                    "C4 bundle and trivial remaining backgrounds lifts. The inherited "
                    "relative anomaly survives on this lift in both spin structures."
                ),
            },
            "pure_parity_lens_exponents_mod1": [str(value) for value in parity_exponents],
            "pullback_trivializes_inherited_response": False,
        },
        "restricted_mixed_degree_three_descent": {
            "background": (
                "Take a in Z^1(-;Z4) for C4_D, h=c1(L2) for the baseline determinant, "
                "and B in C^2(-;Z4) with delta B = a cup r4(h). Here r4 is reduction mod 4."
            ),
            "smooth_circle_scope": (
                "For the D_R circle in the V119 gauge slice with lambda=32 h^2, "
                "the spin index of L2 is -5*integral(h^3)/2. The inherited index "
                "mod 4 is 2*(integral(h^3)+ind(L2)) = integral(h^3) mod 4."
            ),
            "smooth_circle_inverse": "-B cup r4(h)^2 / 4",
            "smooth_circle_coboundary": "-a cup r4(h^3) / 4",
            "split_color_inverse": "-2 B cup r4(c1(E_c)) / 4",
            "split_color_coboundary": "-2 a cup r4(h) cup r4(c1(E_c)) / 4",
            "split_inherited_inverse": split_inverse,
            "wall_lift_obstruction": (
                "On the Wall witness, h is primitive and a has unit circle holonomy. "
                "The defining class a cup r4(h) evaluates to 1 mod 4 on the product "
                "of S1 and a two-cycle pairing to 1 with h. No B exists there."
            ),
            "scope": (
                "The cochains give relative descent for the indicated representatives "
                "on liftable backgrounds. The split formula treats only the color term. "
                "A complete anomaly response and a dynamical tensor realization are open."
            ),
        },
        "references": {
            "higher_symmetry_backgrounds": "https://arxiv.org/abs/1803.09336",
            "cyclic_cohomology_periodicity": "https://link.springer.com/book/10.1007/978-1-4684-9327-6",
        },
    }
