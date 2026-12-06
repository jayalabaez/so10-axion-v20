"""Conditional wall Weyl packets for the four V122 marked parity sectors."""

from itertools import combinations_with_replacement, product

import sympy as sp

import v92_singlet_projector_certificate as projectors
from susy_v113_compact_wall_monodromy_audit import require
from v122_split_flat_character import MODULI, reduce_split_flat_character


PLUS_PACKET = (
    (1, 1, 1), (1, 3, 1), (1, 0, 1), (1, 0, 1), (3, 0, 1), (3, 0, 1),
)
XOR_PACKET = ((-1, 1, 1), (2, 0, 1), (2, 0, 1), (2, 0, 1), (3, 3, 1))
PACKETS = {"z00": PLUS_PACKET, "z10": PLUS_PACKET, "z11": XOR_PACKET}
COORDINATE_ORDERS = list(MODULI)


def moments(weights):
    """Compute the linear and cubic connected determinant moments."""
    return [sum(k**power*n for k, _, _, n in weights) for power in (1, 3)]


def cases(record, key):
    """Use the actual marked-sector labels, independently of list order."""
    rows = record[key]
    by_twist = {(row["alpha"], row["tau"]): row for row in rows}
    require(len(rows) == len(by_twist) == 4 and set(by_twist) == set(product(range(2), repeat=2)),
            "the four V122 marked sectors changed")
    return by_twist


def weight_rows(rows):
    return [(row["L2_exponent"], row["rho_exponent_mod4"], row["sigma_exponent"], row["multiplicity"])
            for row in rows]


def monomial_packet(weights):
    return [(k, r, p, 1) for k, r, p in weights]


def sign_isotropy_descent():
    """Check the external determinant and coefficient characters at the three strata."""
    parents = projectors.load_parents()
    # V92's source contract binds the V89 external lifts A:k^0, U,V:k^2.
    projectors.source_contract(parents)
    a_external, u_external = 0, 2
    points = {
        "z00": ("A", 1, a_external, 0, 2),
        "z10": ("UA^2", 2, u_external+2*a_external, 1, 1),
        "z11": ("UA", 1, u_external+a_external, 2, 2),
    }
    rows = {}
    for point, (word, angular_power, external_power, correction, sign_power) in points.items():
        # ζ=e^(πi/4). The determinant has external charge two and the
        # complex geometric normal has char i^angular_power=ζ^(2*angular_power).
        determinant_power = 2*external_power % 8
        normal_power = 2*angular_power % 8
        require((determinant_power-correction*normal_power) % 8 == 0
                and sign_power*normal_power % 8 == 4,
                "the corrected determinant or activating normal character does not descend as specified")
        rows[point] = {
            "stabilizer_word": word,
            "physical_L2_prime_exponent_mod8": determinant_power,
            "complex_normal_exponent_mod8": normal_power,
            "local_determinant_line": (
                "L2' rho^-1" if correction == 0 else f"L2' N_{point}^-{correction} rho^-1"
            ),
            "extra_geometric_sign_line": f"N_{point}^{sign_power}",
            "undecorated_coefficient_character": -1,
        }
    return rows


def retagging_density(weights):
    """Actual continuous-line APS difference when restoring the rho tags."""
    h, beta, b, p1 = sp.symbols("h beta b p1")
    density = 0
    for k, r, p in weights:
        underlying = k*h+p*b
        lifted = underlying+(r if r != 3 else -1)*beta
        density += (lifted**3-underlying**3)/6-p1*(lifted-underlying)/24
    return sp.expand(density)


def packet_lower_bound(targets):
    """Prove minimum rank in the specified charge alphabet and activations."""
    alphabet = tuple(range(-4, 5))
    ansatz = (("z00", 6), ("z10", 6), ("z11", 5))
    minima = {}
    candidates = {}
    for name, expected_minimum in ansatz:
        target = targets[name]
        for size in range(expected_minimum+1):
            hit = next((q for q in combinations_with_replacement(alphabet, size)
                        if [sum(q), sum(x**3 for x in q)] == target), None)
            if hit is not None:
                break
        require(hit is not None and size == expected_minimum and len(PACKETS[name]) == size,
                "the packet field-count bound changed")
        minima[name] = size
        candidates[name] = list(hit)
    return {
        "charge_alphabet_k": list(alphabet),
        "minimum_Weyl_count_each_activation": minima,
        "minimum_total_Weyls": sum(minima.values()),
        "first_weight_multiset_at_each_minimum": candidates,
        "reason": (
            "The two single decorations activate the XOR packet and exactly one other "
            "packet. The double decoration activates both other packets. The required "
            "connected moments therefore force the three individual packet moments. "
            "Enumerating sorted charge multisets exhausts the fixed alphabet. The "
            "displayed spectra attain the resulting lower bound and all finite tests."
        ),
        "scope": (
            "Disjoint activated packets of ordinary left Weyl determinant lines with "
            "charges k=-4 through +4 and no additional modes in the undeformed spatial "
            "sector. This bound does not cover other charge alphabets, nonabelian "
            "representations, interacting sectors, or different projection rules."
        ),
    }


def build_conditional_wall_packets(v122):
    """Restore the undeformed marked anomaly by exact conditional quotient packets."""
    projected = cases(v122["projected_H267_spectra"], "spatial_sectors")
    normalized = v122["flat_spin5_eta_calculation"]
    saved = cases(normalized, "sector_characters")
    connected = v122["continuous_index_and_B0_defect_inverse"]["four_spatial_sectors"]
    require(normalized["exact_spin5_character_reduction"]["orders"] == COORDINATE_ORDERS
            and normalized["exact_spin5_character_reduction"]["detected_group_order"] == 1024,
            "the independent six-coordinate detectors changed")

    geometric_lines = sign_isotropy_descent()
    packet_rows = {}
    h, beta, b, p1 = sp.symbols("h beta b p1")
    standard_density = beta**2*(h+b)
    for point, weights in PACKETS.items():
        full = monomial_packet(weights)
        require(all(p == 1 for _, _, p in weights), "a conditional packet lost its parity sign")
        pairs = moments(full)
        density = retagging_density(weights)
        expected = standard_density-4*beta*h*(h+b) if point == "z11" else standard_density
        coords = reduce_split_flat_character(full)
        require(density == sp.expand(expected) and coords == (
            (0, 0, 2, 1, 0, 0) if point == "z11" else (0, 0, 2, 1, 2, 0)
        ), "an actual conditional packet changed its finite refinement")
        packet_rows[point] = {
            **geometric_lines[point],
            "left_Weyl_weights_k_r_p": [list(weight) for weight in weights],
            "linear_cubic_moments": pairs,
            "neutral_reference_APS_density": str(sp.expand(pairs[1]*h**3/6-pairs[0]*h*p1/24)),
            "relative_rho_retagging_density_with_parity_kept": str(density),
            "six_relative_eta_coordinates": list(coords),
        }

    base = weight_rows(projected[0, 0]["H267_modes"])
    base_moments = moments(base)
    base_coords = reduce_split_flat_character(base)
    require(base_moments == [18, 108] and base_coords == (0, 0, 4, 0, 2, 0),
            "the undeformed reference spectrum changed")
    sector_rows = {}
    required_moments = {}
    for (alpha, tau), row in sorted(projected.items()):
        key = f"A{alpha}_T{tau}"
        local_p = row["local_isotropy_P_exponents"]
        require(local_p == {"z00": alpha, "z11": alpha ^ tau, "z10": tau, "z01": tau},
                "the actual V122 isotropy decorations changed")
        quotient_character = {point: -(-1)**local_p[point] for point in PACKETS}
        active = [point for point, character in quotient_character.items() if character == 1]
        original = weight_rows(row["H267_modes"])
        extras = [weight for point in active for weight in monomial_packet(PACKETS[point])]
        original_coords = reduce_split_flat_character(original)
        packet_coords = reduce_split_flat_character(extras)
        full_moments = moments(original+extras)
        full_coords = reduce_split_flat_character(original+extras)
        delta_moments = moments(extras)
        require(list(original_coords) == saved[alpha, tau]["H267_line_eta_coordinates"]
                and all((x+y) % order == 0 for x, y, order in zip(
                    saved[alpha, tau]["H267_change_from_basic_coordinates"], packet_coords, MODULI, strict=True
                )) and full_coords == base_coords and full_moments == base_moments
                and [-value for value in delta_moments] == connected[key]["connected_linear_cubic_difference"],
                "the conditional projection does not restore the exact V122 reference")
        required_moments[alpha, tau] = delta_moments
        sector_rows[key] = {
            "active_quotient_packets": active,
            "decorated_geometric_packet_characters": quotient_character,
            "additional_Weyl_modes": len(extras),
            "connected_moments_required_and_supplied": delta_moments,
            "packet_six_finite_eta_coordinates": list(packet_coords),
            "restored_connected_moments": full_moments,
            "restored_six_finite_eta_coordinates": list(full_coords),
            "finite_ratio_and_neutral_reference_restored": True,
        }
    require([row["active_quotient_packets"] for row in sector_rows.values()]
            == [[], ["z10", "z11"], ["z00", "z11"], ["z00", "z10"]]
            and [row["additional_Weyl_modes"] for row in sector_rows.values()] == [0, 11, 11, 12],
            "the four exact conditional activation cases changed")

    first, second, both = (required_moments[key] for key in ((0, 1), (1, 0), (1, 1)))
    targets = {point: [] for point in PACKETS}
    for y, x, z in zip(first, second, both, strict=True):
        require((x+z-y) % 2 == (y+z-x) % 2 == (x+y-z) % 2 == 0,
                "the inverse moments do not factor into integral conditional packets")
        targets["z00"].append((x+z-y)//2)
        targets["z10"].append((y+z-x)//2)
        targets["z11"].append((x+y-z)//2)
    lower_bound = packet_lower_bound(targets)
    require(lower_bound["minimum_total_Weyls"] == sum(len(packet) for packet in PACKETS.values()) == 17,
            "the realized packet count differs from the restricted lower bound")
    return {
        "packet_data": packet_rows,
        "four_quotient_sectors": sector_rows,
        "five_dimensional_flat_eta_orders": COORDINATE_ORDERS,
        "restricted_minimum": lower_bound,
        "neutral_reference": (
            "Set the two horizontal finite bundles to the identity while keeping "
            "the same spatial α,τ. In this reference the signed difference between "
            "transformed and original undeformed wall spectra sees L2 alone and has "
            "both linear and cubic determinant moments zero. Its APS density vanishes "
            "identically, and Omega5^Spin(BU(1))=0 by the V122 filling calculation. "
            "Adding the six calibrated finite coordinates thus restores the full "
            "exponentiated marked relative phase and its connected reference. "
            "The other V122 contributions are unchanged."
        ),
        "finite_retagging_interpretation": (
            "A pair of opposite rho tags gives the degree-six density beta^2(h+b); "
            "the extra terms at z11 are multiples of four in the flat rho character "
            "and vanish. On spin five-manifolds beta^2 b has zero evaluation by the "
            "Wu pairing in V122. Two active packets supply 2 beta^2 h, precisely "
            "the Bockstein sign, while their parity coordinates restore the basic "
            "p^3 h sign. The full six-coordinate check also excludes any residual "
            "pure finite or joint mixed character."
        ),
        "quotient_projection_assumption": (
            "This is a conditional zero-mode construction with the fixed marked "
            "geometry and an invariant-field projection for localized coefficient "
            "bundles. The chosen transverse normal power has old stabilizer sign -1. "
            "Every candidate Weyl is P odd, so the projection retains it exactly "
            "when the stabilizer carries P. The lone order-two quotient stratum is "
            "represented by z10; its z01 image is counted once. No propagating "
            "mode is added in the undecorated reference sector. Decorated sectors "
            "have 11 or 12 additional physical Weyls at this projection level."
        ),
        "scope": (
            "Marked products with horizontally trivial normal geometry and the same "
            "horizontal bundles as V122. Relative phases and anomaly polynomials are "
            "verified after projection. This construction does not define an "
            "absolute local microscopic path integral at separately varied strata, "
            "cancel independent-corner half periods, establish allowed interactions, "
            "or prove gluing on nonsplit or unmarked orbifolds."
        ),
    }
