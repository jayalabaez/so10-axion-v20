"""Compare the five-dimensional sign cancellation and four-dimensional lift descent."""

from fractions import Fraction
from itertools import combinations, product

from susy_v113_compact_wall_monodromy_audit import require
from v121_wall_topological_lifts import square_root_sum


def verify_endpoint_coboundary():
    """Check δ(ell cup lambda³) on the ordered five-simplex over F2."""
    vertices = tuple(range(6))
    tested = 0
    # The identity is linear in ell. Flat lambda on a simplex is a vertex
    # coboundary, with one redundant common vertex sign.
    for chosen_edge in combinations(vertices, 2):
        def ell(i, j):
            return int((i, j) == chosen_edge)

        for signs in product(range(2), repeat=5):
            potential = (0,) + signs

            def line(i, j):
                return potential[i] ^ potential[j]

            boundary = 0
            for omitted in vertices:
                i, j, k, l, m = (vertex for vertex in vertices if vertex != omitted)
                boundary ^= ell(i, j)*line(j, k)*line(k, l)*line(l, m)
            h012 = ell(1, 2) ^ ell(0, 2) ^ ell(0, 1)
            require(boundary == h012*line(2, 3)*line(3, 4)*line(4, 5),
                    "The endpoint weight misses its bulk coboundary")
            tested += 1
    return tested


def root_sum_on_rp3_circle(activation, physical_parity, comparison_sign):
    """Wall X=RP3 x S1, trivial L, horizontal classes in the RP3 direction."""
    # Let b,t be the degree-one classes of RP3,S1. Then b^4=t²=0,
    # and only the t component of ell=x*b+y*t pairs against b³.
    source = physical_parity ^ (activation & comparison_sign)
    weights = [(-1)**(y*source) for _, y in product(range(2), repeat=2)]
    result = Fraction(sum(weights), 2)
    require(result == square_root_sum((1, 2), False, bool(source)),
            "The four lift weights disagree with character orthogonality")
    return result


def build_marked_wall_descent(v121, v123, v124, bulk):
    endpoints = v121["two_stratum_shared_lift"]["endpoint_sources"]
    require(endpoints["z00"].endswith("+p^3") and "K11" in endpoints["z11"]
            and "delta ell=H" in v121["finite_split_wall_theories"]["square_root"]["field"],
            "The V121 shared determinant root or endpoint sources changed")
    inverse = v124["marked_affine_normal"]["ordinary_curvature_inverse_on_horizontal_sign_root"]
    census = v123["conditional_wall_packets"]["four_quotient_sectors"]
    sectors = {}
    for name, packet in sorted(census.items()):
        d = int("z11" in packet["active_quotient_packets"])
        alpha = int(name[1])
        tau = int(name[-1])
        require(d == alpha ^ tau, "The local z11 isotropy bit changed")
        row = bulk["four_sectors"][name]
        sign = inverse["four_sectors"][name]["eta_coordinate_mod4"]
        require(sign == row["bulk_spin_twist_relative_to_A0_T0_mod4"] == 2*d,
                "The bulk comparison and the ordinary inverse have different spatial patterns")
        require(row["common_bulk_and_localized_spin_twist_mod4"] == 2,
                "The restored marked projected-parity character changed")
        partition = [str(root_sum_on_rp3_circle(d, 0, lam)) for lam in (0, 1)]
        sectors[name] = {
            "z11_activation_bit": d,
            "H267_spin_double_ratio_plus_inverse_mod4":
                (row["bulk_spin_twist_relative_to_A0_T0_mod4"] + sign) % 4,
            "closed_extra_sign_coefficient_before_endpoint_term": d,
            "retuned_root_sum_at_effective_parity_zero_lambda_trivial_or_primitive": partition,
        }

    return {
        "four_sectors": sectors,
        "five_simplex_cup_coboundary_cases": verify_endpoint_coboundary(),
        "two_different_comparisons": (
            "When H267 alone receives the horizontal sign and wall modules stay fixed, form "
            "the spin-twisted over untwisted bulk ratio in each sector and divide by the "
            "same ratio in the undecorated sector. It equals the sign of the V124 ordinary "
            "curvature inverse relative to M=1 and their product is one. Other sectors with "
            "identical transport in the two spatial backgrounds drop out of this double ratio. "
            "For a locked P lift the activated packet fields also carry P. Shifting p to "
            "p_eff=p+lambda leaves the V123 restored V121 target H(AC+p_eff^3) in each "
            "sector. The old wall cancels that target when evaluated on the effective "
            "bundles. Against the fixed p reference the change pairs as H lambda^3: the "
            "other terms pair as Sq^1(H p lambda) and integrate to zero on an oriented "
            "closed base since H lifts integrally. These are finite phase statements."
        ),
        "extra_source_with_independent_comparison_root": (
            "Retain the chosen ordinary index inverse and describe its horizontal comparison "
            "root as the sign lambda. Relative to M=1 it contributes d H lambda^3, where "
            "d=alpha+tau mod 2. At z11 one may add d ell cup lambda^3 to the four-dimensional "
            "action of the existing shared field. Its coboundary is precisely d H cup "
            "lambda^3, so the additional closed inflow cancels. A global comparison sign, "
            "the common determinant and the V121 strip identifications are input here."
        ),
        "forgetting_the_lift": (
            "Test the proposed rule on the spin wall RP3 x S1. Set L,A,C trivial and choose "
            "effective parity zero. Use (p,lambda)=(0,0) or (b,b), with b the primitive "
            "RP3 sign. Using P as the lift of the sign generator gives trivial total "
            "physical parity in both cases. On a singly decorated sector the new source "
            "changes from zero to b^3. Of the four shared roots two contribute each sign, "
            "with automorphism weight 1/2. The partitions are 2 and 0. Multiplying by an "
            "invertible factor cannot equate these magnitudes. Therefore this finite "
            "endpoint prescription fails to descend if only the effective parity and the "
            "original marked geometry are retained. With a chosen extra sign the two "
            "inputs are distinct. This test concerns the specified wall theory."
        ),
        "sign_only_flat_factor_and_explicit_filling": (
            "On closed bases carrying a chosen sign reduction, multiplying the V124 inverse "
            "by (-1)^(d integral H lambda^3) removes its dependence on lambda. The untouched "
            "V121 root sum then sees p_eff alone. This sign has no curvature-free, "
            "spin-bordism-invariant extension as a function of just the two independent "
            "ordinary lines L,M with their original local polynomial fixed. In a single "
            "decoration it is -1 on RP3 x S2 for a primitive lambda on RP3 and a unit L on "
            "S2. This background bounds D(O(2) over CP1) x S2 as a spin manifold with "
            "ordinary lines: extend M by O(1) on CP1 and L by the sphere line. The disk "
            "is spin since the base and its Euler class are even, and its boundary is the "
            "lens space. The ordinary extended M admits a connection restricting to the "
            "boundary sign connection. Every flat bordism character of these ordinary "
            "inputs gives +1 there. The sign reduction itself cannot extend over the "
            "simply connected disk bundle. This leaves microscopic tensor realizations "
            "and refinements with additional structure open."
        ),
    }
