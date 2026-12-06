"""Reduce the marked comparison anomaly along a flux sphere and test its C4 boundary."""

from fractions import Fraction
from itertools import product

from v121_wall_topological_lifts import square_root_sum


def primitive(g, h):
    """C4 inhomogeneous two-cochain: low bit of g times high bit of h."""
    return (g % 2) * ((h % 4) // 2)


def primitive_coboundary(g, h, k):
    """The inhomogeneous bar coboundary in mod-two additive notation."""
    return (primitive(h, k) + primitive(g + h, k) + primitive(g, h + k) + primitive(g, h)) % 2


def torus_lifts(lambda_a, lambda_b):
    """Evaluate the boundary primitive on [g|h]-[h|g] for all four lifts."""
    if lambda_a not in (0, 1) or lambda_b not in (0, 1):
        raise ValueError("torus holonomies are mod-two bits")
    rows = []
    for high_a, high_b in product((0, 1), repeat=2):
        g, h = lambda_a + 2*high_a, lambda_b + 2*high_b
        rows.append({"C4_holonomies": [g, h], "sign": (-1)**(primitive(g, h) ^ primitive(h, g))})
    return rows


def build_flux_symmetry_extension():
    """Anomaly at odd flux, its C4 primitive, and the kernel-gauged torus amplitude."""
    for g, h in product(range(4), repeat=2):
        carry = ((g // 2) + (h // 2) + ((g+h) % 4)//2) % 2
        if carry != (g % 2)*(h % 2):
            raise ValueError("the C4 carry fails the chosen Bockstein representative")
    for g, h, k in product(range(4), repeat=3):
        if primitive_coboundary(g, h, k) != (g % 2)*(h % 2)*(k % 2):
            raise ValueError("the pullback of lambda cubed did not trivialize")
    torus = {}
    for a, b in product((0, 1), repeat=2):
        lifts = torus_lifts(a, b)
        value = Fraction(sum(row["sign"] for row in lifts), 2)
        if value != (0 if a or b else 2):
            raise ValueError("finite kernel integration disagrees with character orthogonality")
        torus[f"{a}{b}"] = {"C4_lifts": lifts, "partition": str(value)}
    # pi1(RP³)=C2, so the generator can only map into order-dividing-two elements.
    order_dividing_two = [g for g in range(4) if 2*g % 4 == 0]
    root_factors = {
        str(n): str(square_root_sum((1, 2), bool(n % 2), False)) for n in (0, 1, 2)
    }
    return {
        "compactification": "On M³ x S²_n with lambda pulled back from M and d=1, (-1)^integral H lambda³ reduces to (-1)^(n integral_M lambda³).",
        "RP3_primitive_sign_by_flux_n_0_1_2": [(-1)**n for n in (0, 1, 2)],
        "RP3_test": "H*(RP³;F2)=F2[b]/b^4 and integral b³=1. The odd-flux response is nontrivial on a closed spin three-manifold and has order two.",
        "RP3_C4_possible_images_of_generator": order_dividing_two,
        "RP3_primitive_C2_lifts_to_C4": any(g % 2 for g in order_dividing_two),
        "primitive": "For a C4 connection g=lambda+2b with binary coordinates, delta b=lambda cup lambda. The normalized 2-cochain phi(g,h)=(g mod 2) floor(h/2) mod 2 has delta phi=lambda³.",
        "carry_pairs_checked": 16, "bar_coboundary_triples_checked": 64,
        "finite_sum": "Fix the original C2 bundle and divide by the order two of the kernel automorphism group on each connected torus. All lifts are counted. Representatives of the fundamental bar cycle give weight (-1)^(phi(g,h)-phi(h,g)).",
        "torus": torus,
        "absolute_spin_counterterms": (
            "The total-degree-two spin bordism spectral sequence for BC4 has at most "
            "two order-two factors, H0(BC4;Omega2^Spin) and H1(BC4;Omega1^Spin), "
            "since H2(BC4;Z)=0. Arf(s) and Arf(s+lambda)-Arf(s) are independent "
            "bordism numbers already on tori with liftable lambda. Hence all normalized "
            "absolute spin surface characters of BC4 depend only on spin and the low "
            "bit. They multiply all lifts of a fixed lambda by the same sign and "
            "preserve every zero of the finite sum."
        ),
        "inherited_V121_four_wall_root_on_T2_x_S2_by_flux": root_factors,
        "scope": (
            "The C4 construction is a possible new symmetry extension of the odd-flux "
            "two-dimensional defect. Its kernel-gauged boundary can have several states. "
            "It fails as an isolated invertible wall comparison, which must have a nonzero "
            "amplitude on equivalent lifts. This does not exclude a boundary coupled to "
            "additional anomalous fields or higher-dimensional inflow. At even flux the "
            "compactified anomaly is trivial, and the C4 construction is unnecessary. "
            "The four-dimensional free-fermion countertest uses even degree to retain "
            "the original V121 root factor. That original factor is independent of lambda "
            "at fixed trivial effective parity, color and order-four background."
        ),
        "primary_sources": [
            {"topic": "symmetry-extension boundaries", "url": "https://arxiv.org/abs/1705.06728"},
            {"topic": "finite integration for spin boundaries", "url": "https://arxiv.org/abs/1905.05391"},
            {"topic": "finite-group spin bordism and surface invariants", "url": "https://arxiv.org/abs/1812.11959"},
        ],
    }
