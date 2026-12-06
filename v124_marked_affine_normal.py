"""Geometric normal holonomy for marked, flat, oriented affine square orbifolds."""

from fractions import Fraction
from itertools import product

import sympy as sp

from susy_v113_compact_wall_monodromy_audit import require
from v122_split_flat_character import reduce_split_flat_character
from v124_parity_normal_response import inverse_lines


def affine_normalizer():
    """Classify torus affine maps normalizing rotation and preserving the marking."""
    j = sp.Matrix([[0, -1], [1, 0]])
    a, b, c, d = sp.symbols("a b c d")
    matrix = sp.Matrix([[a, b], [c, d]])
    for sign in (1, -1):
        solutions = sp.linsolve(list(matrix*j-sign*j*matrix), a, b, c, d)
        normal_form = sp.Matrix([[sign*d, -sign*c], [c, d]])
        require(solutions == sp.FiniteSet(tuple(normal_form))
                and normal_form.det() == sign*(c**2+d**2),
                "The affine linear normalizer changed")

    # In the positive-determinant branch c²+d²=1 bounds each integer by one.
    rotations = {tuple(sp.Matrix([[d, -c], [c, d]])) for c, d in product(range(-1, 2), repeat=2)
                 if c*c+d*d == 1}
    require(rotations == {tuple(j**k) for k in range(4)}, "Unexpected integral rotation")
    # det(I-J)=2 implies 2d is integral for every admissible translation d.
    shift = sp.eye(2)-j
    require(shift.det() == 2 and all(x.is_Integer for x in 2*shift.inv()),
            "The translation denominator changed")
    offsets = []
    for x, y in product((0, 1), repeat=2):
        twice = sp.Matrix([x, y])
        if all(n % 2 == 0 for n in shift*twice):
            offsets.append([x, y])
    require(offsets == [[0, 0], [1, 1]], "The affine normalizer translations changed")
    return {
        "quarter_turn_matrices": [
            [[int(n) for n in row] for row in (j**k).tolist()] for k in range(4)
        ],
        "allowed_translation_numerators_over_two": offsets,
        "unmarked_oriented_affine_normalizer_order": len(rotations)*len(offsets),
        "fixed_label_subgroup_order": len(rotations),
        "derivation": (
            "For F(x)=Bx+d on the square torus, B is in SL(2,Z) and conjugates J to J or its "
            "inverse. The commuting matrices have determinant a²+b² and the anticommuting "
            "matrices have determinant minus that square sum. Determinant one forces B=J^k. "
            "The translation must satisfy (I-J)d integral. Its two residue classes are zero "
            "and (1/2,1/2). The latter exchanges z00 and z11. Their order-four determinant "
            "inertias differ, and the marking fixes each. Every allowed geometric transition "
            "therefore acts by a vertical rotation."
        ),
    }


def sign_root_inverse(v123, normal_weights):
    """Evaluate the specific ordinary signed line-index inverse for M a flat sign."""
    source = v123["full_corner_curvature_and_relative_inverse"]["physical_stratum_terms"]
    packet = v123["conditional_wall_packets"]
    c, u, p1 = sp.symbols("c u p1")
    local = {}
    for name, powers in normal_weights.items():
        tags = packet["packet_data"][name]["left_Weyl_weights_k_r_p"]
        inverse = inverse_lines(name, [(k, nu) for (k, _, _), nu in zip(tags, powers, strict=True)])
        density = sum(signed*((k*c+nu*u)**3/6-(k*c+nu*u)*p1/24)
                      for k, nu, signed in inverse)
        require(sp.expand(density - sp.sympify(source[name]["quantized_relative_inverse"])) == 0,
                "The signed inverse differs from V123's physical index polynomial")
        eta = reduce_split_flat_character([(k, 0, nu % 2, n) for k, nu, n in inverse])
        require(eta[:4] == (0, 0, 0, 0) and eta[-1] == 0, "An unexpected finite tag survived")
        local[name] = eta[4]
    require(local == {"z00": 2, "z11": 0, "z10": 2}, "The restricted local inverse changed")
    sectors = {}
    for name, row in sorted(packet["four_quotient_sectors"].items()):
        coord = sum(local[point] for point in row["active_quotient_packets"]) % 4
        sectors[name] = {
            "eta_coordinate_mod4": coord,
            "RP3_x_S2_exponent_mod1": str(Fraction(coord, 4) % 1),
        }
    require([r["eta_coordinate_mod4"] for r in sectors.values()] == [0, 2, 2, 0],
            "The sector sums disagree with the activated inverse")
    return {
        "local_eta_coordinate_on_xi_(L-1)(M-1)_mod4": local,
        "four_sectors": sectors,
        "restricted_phase_relative_to_M_trivial": "(-1)^((alpha+tau)*integral(H*lambda^3))",
        "calculation": (
            "Use the negative of V123's specified signed line-index decomposition including its "
            "intrinsic packet corrections. Each line L^k M^nu contributes k*(nu mod 2) modulo "
            "four to xi((L-1)(M-1)). The only other tags in this ordinary inverse are trivial. "
            "For T(u,c), ML and ML^-1 are conjugate, and M is real. T(c,u) contributes twice the "
            "generator; J(u) and U(u) are real-line terms and the packet powers nu are even. "
            "Twice this eta generator gives the V122 sign paired with H*lambda^3. On RP³ x S² "
            "choose lambda primitive on RP³ with the disk-induced spin structure and L of degree "
            "one on S². The generator has eta 1/4 and the displayed signs are detected."
        ),
        "normalization": (
            "This compares the isolated ordinary inverse for sign root M to the same inverse at "
            "M=1, holding L fixed. In a finite-holonomy ratio that changes only rho and sigma "
            "with the same geometry, root, spatial sector and L on both sides, this ordinary "
            "factor cancels. An absolute H267 eta invariant with general normal holonomy and "
            "microscopic gluing are separate calculations."
        ),
    }


def build_marked_affine_normal(v123):
    """Restrict the independent normal-root test to the flat compensated marked family."""
    projection = v123["marked_projection_and_transport"]
    inertia = projection["physical_determinant_exponents_mod8_z00_z11_z10_z01"]
    require(inertia == [0, 4, 4, 4] and projection["C2_orbit_projection_ranks"] == [0, 1, 0, 1],
            "The fixed labels or induced orbit of the marked presentation changed")
    normalizer = affine_normalizer()
    packet_rows = v123["conditional_wall_packets"]["packet_data"]
    strata = ("z00", "z11", "z10")
    corrections = projection["local_determinant_normal_corrections"]
    normal_inertia = projection["normal_exponents_mod8_z00_z11_z10_z01"]
    require(len(corrections) == len(normal_inertia) == 4 and normal_inertia == [2, 2, 4, 4],
            "The angular inertia at the marked strata changed")
    weights = {}
    for index, name in enumerate(strata):
        stabilizer_order = 8//normal_inertia[index]
        s = corrections[index]
        require((inertia[index]-s*normal_inertia[index]) % 8 == 0,
                "The V123 determinant normal correction does not remove the inertia")
        weights[name] = [2*(stabilizer_order//2-s*k)
                         for k, _, _ in packet_rows[name]["left_Weyl_weights_k_r_p"]]
    require(sum(map(len, weights.values())) == 17
            and all(nu % 2 == 0 for group in weights.values() for nu in group),
            "A marked V123 packet couples to the residual sign root")
    inertia_roots = {str(order): [r for r in range(order) if 2*r % order == 1] for order in (2, 4)}
    require(not any(inertia_roots.values()), "A primitive even-order inertia character acquired a root")

    # Lift a geometric C4 transition twice to C8 on the smooth spin cover.
    # Their difference gives the possible horizontal character on the comparison.
    root_differences = sorted({(s-t) % 8 for s, t in product(range(8), repeat=2) if (s-t) % 4 == 0})
    require(root_differences == [0, 4], "The raw spin lifts no longer differ just by a sign")
    disk = v123["independent_normal_root_torsion_probe"]["normal_root_C8_spin_disk"]
    require(disk["relative_integrals_b_cubed_and_p1_b"] == ["1/4", "16"],
            "Unexpected C8 spin disk normalization")

    def disk_index(n):
        return Fraction(n**3-16*n, 24)

    toggles = {}
    for exponent in [1, *root_differences]:
        phases = {(disk_index(exponent*nu+2*r+4)-disk_index(exponent*nu+2*r)) % 1
                  for nu, r in product(range(8), range(4))}
        toggles[str(exponent)] = [str(x) for x in sorted(phases)]
    require(toggles == {"1": ["0", "1/2"], "0": ["0"], "4": ["0"]},
            "The raw and rebased disk toggle comparison changed")
    pure_sign = reduce_split_flat_character([(0, 0, 1, 1)])
    require(pure_sign == (0,)*6, "A rank-zero pure sign line has nonzero spin-five eta")
    return {
        "oriented_affine_normalizer": normalizer,
        "derivative_after_rebasing": (
            "An oriented affine marked transition has derivative J^k. Compose it with the inverse "
            "vertical J^k gauge identification. The horizontal derivative becomes the identity. "
            "At z10 and z01 the two permutations cancel as well. This uses the distinguished "
            "product flat connection and the V123 compensated internal deck lift."
        ),
        "raw_smooth_cover_root": (
            "On the smooth torus cover the normal has C4 character t. When it lifts to a flat C8 "
            "character, choose one lift for the compensating rotation. Any second lift projects "
            "to the same t, so their ratio is a horizontal sign character classified by H¹(Y;C2). "
            "A common lift gives the trivial horizontal root. The actual tangent/R compensation "
            "still requires the trivialization of the horizontal Sigma*r product in V123."
        ),
        "relative_horizontal_root_exponents_mod8": root_differences,
        "intrinsic_packet_root_weights": weights,
        "all_17_insensitive_to_horizontal_root_choice": True,
        "equivariant_square_root_solutions_for_primitive_normal_at_inertia": inertia_roots,
        "inertia_root_scope": (
            "An ordinary equivariant line on B C_n cannot square to the primitive normal character "
            "for n=2 or 4, since 2r=1 mod n has no solution. A chosen smooth-cover root or the "
            "relative horizontal sign is different data. Only an appropriate combined module, "
            "such as the separately specified compensated V123 spin/R module, may descend."
        ),
        "C8_disk_toggle_exponents_by_root_power": toggles,
        "ordinary_curvature_inverse_on_horizontal_sign_root": sign_root_inverse(v123, weights),
        "pure_parity_normal_product_at_trivial_determinant_and_rho": (
            "For any flat sign root M and parity line sigma, the three lines sigma*M, sigma, M "
            "are all signs. Each rank-zero pure sign eta vanishes on spin five-manifolds by the "
            "V122 character. Additivity then gives xi((sigma-1)(M-1))=0."
        ),
        "scope": (
            "This geometric result assumes marked oriented affine transitions, a product flat "
            "normal connection and V123's internal and spin/R choices for the packet statement. "
            "It does not classify arbitrary lifts or non-affine atlas changes. Independent normal "
            "lines and connections can still carry V123's torsion sign on a larger domain."
        ),
    }
