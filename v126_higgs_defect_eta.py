"""Spin Thom localization at the actual zero set of the charge-two Higgs."""

from collections import Counter
from fractions import Fraction

from v122_split_flat_character import reduce_split_flat_character
from v125_round_bulk_eta import round_product_xi


# k, r, p, signed multiplicity for L^k rho^r sigma^p on the defect.
DEFECT_PACKETS = {
    "A0_T0": ((0, 0, 1, 2), (1, 0, 1, 3), (2, 0, 1, 1), (-2, 0, 1, 1),
              (0, 1, 1, 1), (-2, 1, 1, 1)),
    "A0_T1": (),
    "A1_T0": (),
    "A1_T1": ((-1, 0, 1, -1),),
}


def spin_euler_times(packet):
    """Multiply by the spin Euler class L-L^-1 of the normal line L²."""
    rows = []
    for k, r, p, n in packet:
        rows.extend(((k+1, r, p, n), (k-1, r, p, -n)))
    return rows


def evaluate_eta_quotient(rows):
    """Identify dual pairs and trivial real-line eta in the spin-five spectrum."""
    counts = Counter()
    for k, r, p, n in rows:
        key = (k, r % 4, p % 2)
        dual = (-k, -r % 4, p % 2)
        if key < dual:
            counts[key] += n
        elif key > dual:
            counts[dual] -= n
        # A self-conjugate line here is a real character with flat sign holonomy.
    return {key: n for key, n in counts.items() if n}


def build_higgs_defect_eta(v125, v122):
    projected = v122["projected_H267_spectra"]["spatial_sectors"]
    old = v125["absolute_projected_H267_operator"]["four_sectors"]
    packets = {}
    for sector in projected:
        name = f"A{sector['alpha']}_T{sector['tau']}"
        actual = [(w["L2_exponent"], w["rho_exponent_mod4"], w["sigma_exponent"],
                   w["multiplicity"]) for w in sector["H267_modes"]]
        packet = DEFECT_PACKETS[name]
        pushed = spin_euler_times(packet)
        if evaluate_eta_quotient(actual) != evaluate_eta_quotient(pushed):
            raise ValueError("The spin Thom packet differs from the H267 representation modulo eta duality")
        flat = reduce_split_flat_character(pushed)
        r_tag, p_tag = old[name]["absolute_finite_sign_coefficients_AHT_Hp3"]
        if flat != (0, 0, 4*r_tag, 0, 2*p_tag, 0):
            raise ValueError("The defect misses a V125 horizontal finite character")
        rank = sum(n for _, _, _, n in packet)
        squared = sum(n*k*k for k, _, _, n in packet)
        if [2*rank, 2*rank+6*squared] != old[name]["APS_linear_and_cubic_moments"]:
            raise ValueError("The spin Thom packet misses the untagged APS density")
        packets[name] = {
            "rows_k_r_p_count": [list(row) for row in packet], "signed_rank": rank,
            "signed_squared_charge_sum": squared, "finite_eta_coordinates": list(flat),
        }
    if set(packets) != set(DEFECT_PACKETS):
        raise ValueError("The H267 marked sectors changed")

    # Now sigma in the reducer denotes the *comparison* sign Lambda, not the
    # independent parity tag sigma in the H267 packets above.
    defect_flat = [(0, 0, 1, 1), (0, 0, 0, -1)]
    sign = reduce_split_flat_character(spin_euler_times(defect_flat))
    if sign != (0, 0, 0, 0, 2, 0):
        raise ValueError("The sign on the B0 zero locus differs from H lambda³")
    sectors = {}
    for name, row in v125["wall_coboundary_and_descent_test"]["four_sectors"].items():
        d = row["z11_activation_bit"]
        if 2*d != old[name]["bulk_spin_twist_relative_to_A0_T0_mod4"]:
            raise ValueError("The induced sign inverse differs from the marked sector sign")
        sectors[name] = {"z11_activation": d, "coefficient_of_lambda_normal_eta_mod4": 2*d}
    sheet = round_product_xi(1, 1)-round_product_xi(1, 0)
    if sheet != Fraction(1, 4) or (2*sheet) % 1 != Fraction(1, 2):
        raise ValueError("The induced lens spin structure no longer detects two unit vortices")
    return {
        "H267_spin_Thom_packets": packets,
        "H267_quotient_identity": (
            "Write e=L-L^-1. In each marked sector xi_Y(H267)=xi_Y(e F) mod one for "
            "fixed connections. Charge conjugation on spin five-manifolds negates eta for a "
            "dual line, and the pure real sign lines have trivial exponentiated reduced eta. "
            "In sector 00 drop the dual pair L^4,L^-4. Factor out sigma. Replace 2L by "
            "L-L^-1, 2L³ by L³-L^-3, 3L² by 3(L²-1), and rho L+rho^-1 L³ by "
            "rho(L-L^-3). Their sum is e times 2+3L+L²+L^-2+rho(1+L^-2). In sector "
            "11 discard the dual pairs and write sigma(L^-2-1)=-e sigma L^-1. "
            "Both single-decoration spectra are entirely dual pairs. These are identities "
            "of five-dimensional eta phases modulo integers. They specify virtual "
            "coefficient bundles and do not assert physical mass terms for the projected fields."
        ),
        "geometric_index": (
            "For a transverse section B0 of L² on a closed spin five-manifold Y, orient "
            "Z=B0^-1(0) by the transverse complex line. Its normal L² has the specified "
            "spin root L. This induces the spin structure on Z. The complex Euler class "
            "is 1-L^-2; tensoring with L gives the spin Euler class e=L-L^-1. The Gysin "
            "image of a restricted bundle i*F in topological K theory is e F. A degree-zero "
            "flat relative differential K class pairs with ordinary spin K-homology, "
            "so the projection formula gives xi_Y(e G)=xi_Z(i*G) for any flat difference "
            "G, including an ambient flat difference multiplied by an ordinary K class. "
            "In the differential index formula the local transgression term for that "
            "difference vanishes because its Chern character form vanishes."
        ),
        "finite_tag_localization": (
            "Set F0 equal to the packet with rho=sigma=1 at the same L. The flat part "
            "of the full H267 phase is exactly xi_Z(i*(F-F0)). Its independence of "
            "the chosen transverse representative follows also by a generic homotopy: "
            "the zeros in Y x I give a spin bordism between the two three-dimensional "
            "defects, the ambient lines extend and the rank-zero relative index density "
            "vanishes. This assigns a homotopy-invariant flat response by perturbation "
            "when the original section is singular. For the connected part, xi_Y(e F0) "
            "and xi_Z(i*F0) differ by a connection and metric transgression in general."
        ),
        "comparison_sign": {
            "sector_coefficients": sectors, "pushed_flat_coordinates": list(sign),
            "identity": (
                "For Lambda the flat sign of the chosen comparison lift lambda, the exact "
                "relative eta of Lambda-1 on Z obeys xi_Z(i*(Lambda-1))=xi_Y(e(Lambda-1)) "
                "=2 xi_Y((L-1)(Lambda-1))=<H lambda³,[Y]>/2 mod one. The middle identity "
                "also follows directly by charge conjugation of L^-1 with the real virtual "
                "coefficient Lambda-1; its pure spin-five eta vanishes. Thus the activated "
                "B0 defect phase supplies precisely the V125 extra sign. A plain mod-two "
                "integral of lambda³ on Z is always zero since its pushforward pairs with "
                "2h mod 2. The induced spin eta retains the missing information."
            ),
            "two_vortex_test": {
                "geometry": (
                    "Use Y=RP³ x S², L pulled back with degree one on S², and a section of "
                    "L² with two simple positive zeros there. Z is two copies of round RP³ "
                    "with the disk-induced spin choice. Lambda pulls back from primitive "
                    "parity on RP³. Each sheet gives a fourth root phase i."
                ),
                "one_sheet_eta_relative_mod_one": str(sheet),
                "both_sheets_eta_relative_mod_one": str((2*sheet) % 1),
                "ordinary_mod_two_divisor_pairing": 0,
            },
            "boundary_scope": (
                "On a four-dimensional wall a transverse zero locus is a surface. The "
                "three-dimensional relative eta is the anomaly of one two-dimensional "
                "complex chiral fermion twisted by Lambda and one oppositely chiral neutral "
                "fermion. Their gravitational chiral central charges cancel. This identifies "
                "an anomaly theory; a chosen microscopic surface operator and gluing on "
                "boundaries still require their own construction. Where B0 is nowhere "
                "zero the divisor term is the unit, leaving the original finite root sum "
                "unchanged. The construction uses a specified comparison sign in both "
                "terms and establishes cancellation on closed backgrounds."
            ),
        },
        "references": ["https://arxiv.org/abs/0907.3508", "https://math.berkeley.edu/~lott/ind.pdf",
                       "https://arxiv.org/abs/hep-th/9405012"],
    }
