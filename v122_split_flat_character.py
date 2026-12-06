"""Exact Spin(5) relative eta characters of the horizontal coefficient lines."""

from fractions import Fraction
from itertools import product
from math import prod


CHARACTER_BASIS = ("xi(x)", "xi(x*y)", "xi(x*z)", "xi(x*z^2)", "xi(y*z)", "xi(x*y*z)")
MODULI = (4, 2, 8, 2, 4, 2)
ZERO = (0,)*len(MODULI)


def reduced(coordinates):
    return tuple(value % order for value, order in zip(coordinates, MODULI, strict=True))


def line_coordinates(k, r, p):
    """Read the finite-normalized eta of L2^k rho^r sigma^p."""
    r %= 4
    p %= 2
    return ((0, 1, 0, -1)[r], r*p, k*r*r,
            r*(k*(k-1)//2)-k*(r*(r-1)//2), k*p, k*r*p)


def reduce_split_flat_character(spectrum):
    """Reduce signed (L2 power, rho power, sigma power, multiplicity) rows."""
    total = [0]*len(MODULI)
    for k, r, p, multiplicity in spectrum:
        for index, value in enumerate(line_coordinates(k, r, p)):
            total[index] += multiplicity*value
    return reduced(total)


def determinant_square_root_pullback(coordinates):
    """Keep the two finite lines and replace L2 by the square of a new line."""
    pure_rho, pure_mixed, xz, _, yz, _ = coordinates
    return reduced((pure_rho, pure_mixed, 2*xz, xz, 2*yz, 0))


def proof_and_detectors():
    detectors = [
        ("boundary_D(line^4)_over_S2_x_S2", ("-1/4", "0", "0", "0", "0", "0")),
        ("same_boundary_with_sigma=rho^2", ("-1/4", "1/2", "0", "0", "0", "0")),
        ("L3(4)_x_S2_with_unit_h", ("0", "0", "1/8", "0", "0", "0")),
        ("S1_x_S2_x_S2_with_h=u+v", ("0", "0", "1/4", "1/2", "0", "0")),
        ("RP3_x_S2_with_unit_h_and_parity", ("0", "0", "0", "0", "1/4", "0")),
        ("L3(4)_x_S2_with_unit_h_and_sigma=rho^2", ("0", "0", "1/8", "0", "1/2", "1/2")),
    ]
    matrix = [tuple(map(Fraction, row)) for _, row in detectors]
    detections = {
        tuple(sum(weight*coordinate for weight, coordinate in zip(row, coordinates, strict=True)) % 1
              for row in matrix)
        for coordinates in product(*(range(order) for order in MODULI))
    }
    if len(detections) != prod(MODULI):
        raise ValueError("The spin-five probes do not separate the coefficient characters")
    return {
        "basis": list(CHARACTER_BASIS),
        "orders": list(MODULI),
        "detected_group_order": len(detections),
        "geometry": "x=rho-1, y=sigma-1, z=L2-1 in relative K theory.",
        "convention": (
            "Use the reduced complex Dirac eta modulo one, subtracting the same "
            "connected determinant weight with both finite lines trivial."
        ),
        "common_spin_filling": (
            "Forget the finite flat lines to continuous ones. The only total-degree-five "
            "spin AHSS term for BU(1)^3 is (4,1), of mod-two dimension six. Its "
            "outgoing d2 is dual to Sq^2 on single generators, of rank three; "
            "the incoming d2 is dual to Sq^2 on pair products, also of rank three. "
            "Thus all three lines extend over a common spin filling. Every product "
            "of four or more differences of lines has zero six-form APS density."
        ),
        "real_and_conjugate_representations": (
            "The quaternionic spin-five charge conjugation reverses the Dirac operator "
            "on the conjugate twist. For a real coefficient it also gives even kernel, "
            "so the reduced eta is integral. In particular a character of order two "
            "has zero pure eta. Conjugate Weyl line twists give opposite relative eta."
        ),
        "relations": (
            "The real rho^2 twist gives xi(x^2)=-2 xi(x); conjugation gives "
            "xi(x^2)=xi(x^3). The leading products x^3 and x^2*y evaluate the "
            "integral differential cubes of the first Chern characters. Their "
            "relevant mod-two pairings A*T^2 and p*T^2 vanish by Sq^2 on A*T and "
            "p*T, since T has an integral lift. Thus 2 xi(x^3)=0, which gives "
            "4 xi(x)=0, and xi(x^2*y)=0. The real product "
            "(rho^2-1)(sigma-1) then gives 2 xi(x*y)=0. For terms containing z, "
            "the APS identity is xi(x^2*z)=2 xi(x*z)-xi(x*z^2). "
            "Wu gives xi(y*z^2)=0 and 2 xi(x*z^2)=0 from p*H^2 and A*H^2. "
            "The integral cup and the respective flat orders give 8 xi(x*z)=0, "
            "4 xi(y*z)=0 and 2 xi(x*y*z)=0."
        ),
        "line_formula": (
            "For integer k, r mod 4 and p mod 2, the six coordinates are "
            "(s_r, r*p, k*r^2, r*binom(k,2)-k*binom(r,2), k*p, k*r*p), "
            "with s_r=(0,1,0,-1), reduced modulo the six orders."
        ),
        "detectors": [
            {"spin_background": name, "basis_etas_mod1": [str(Fraction(value) % 1) for value in values]}
            for name, values in detectors
        ],
        "detector_derivation": (
            "For the first two probes take the circle boundary of the spin line disk "
            "bundle of Euler class 4b over S²xS², b=u+v. The flat boundary of the "
            "extending line of class b has relative de Rham curvature Thom/4. "
            "The relative integrals of b³ and lambda*b are 1/2 and 4, so the "
            "six-form index b³/6-lambda*b/12 is -1/4. On the pure diagonal "
            "xi(x*y)=-2 xi(x). For the three-dimensional lens products the same "
            "disk computation gives spin relative eta q²/(2n) for a charge q on "
            "the boundary of Euler n over S² (n=4 or 2), with the induced spin "
            "structure. The unit S² determinant index is one. When sigma=rho² "
            "the mixed determinant cube contributes 2/4. On the circle product "
            "the primitive rho holonomy is 1/4, the determinant index on the "
            "four-factor is one, and the determinant-square integral is two."
        ),
        "square_root_effect": (
            "Under z=2z'+z'^2 the coordinates (u,m,U,V,W,Q) become "
            "(u,m,2U,U,2W,0), with the same moduli. The necessary and sufficient "
            "conditions for vanishing on the root cover are u=m=0, U=0 mod 4, "
            "and W=0 mod 2. V and Q always pull back to zero."
        ),
        "references": [
            "https://arxiv.org/abs/hep-th/9405012",
            "https://arxiv.org/abs/0907.3508",
            "https://arxiv.org/abs/1808.02881",
        ],
    }


def build_split_flat_character(v118, v121, spectrum):
    """Add the marked H267 spectral changes to the bound basic wall response."""
    basic = v118["parity_external_and_split_wall"]["retuned_split_joint_wall"]
    central = v121["finite_split_wall_theories"]["central_C2_classification"]
    if (basic["total_split_character"]
            != "(-1)^<a_bar*h_bar*c1(E_c)_bar + p^3*h_bar,[Y]>"
            or basic["phase"] != "-1"
            or central["basis_H2_over_F2"] != ["H", "C", "K", "T", "p²", "A·p"]):
        raise ValueError("The inherited split anomaly or lift classification changed")
    weights = {}
    for sector in spectrum["spatial_sectors"]:
        key = (sector["alpha"], sector["tau"])
        signed = [(row["L2_exponent"], row["rho_exponent_mod4"], row["sigma_exponent"],
                   row["multiplicity"]) for row in sector["H267_modes"]]
        weights[key] = reduce_split_flat_character(signed)

    expected = {(0, 0): (0, 0, 4, 0, 2, 0),
                (0, 1): ZERO, (1, 0): ZERO, (1, 1): (0, 0, 0, 0, 2, 0)}
    if weights != expected:
        raise ValueError(f"The marked Spin(5) character census changed: {weights}")
    rows = []
    basic_weights = weights[(0, 0)]
    for (alpha, tau), value in sorted(weights.items()):
        delta = reduced(tuple(weight-base for weight, base in zip(value, basic_weights, strict=True)))
        circulation = determinant_square_root_pullback(delta)
        if circulation != ZERO:
            raise ValueError("A marked sector leaves a residual determinant-cover eta")
        rows.append({
            "alpha": alpha, "tau": tau,
            "H267_line_eta_coordinates": list(value),
            "H267_change_from_basic_coordinates": list(delta),
            "epsilon_R": int(delta[2] != 0),
            "epsilon_P": int(value[4] != 0),
            "shared_square_root_pullback_coordinates_of_change": list(circulation),
        })

    return {
        "ancestor_cores": {"V118": v118["core_sha256"], "V121": v121["core_sha256"]},
        "exact_spin5_character_reduction": proof_and_detectors(),
        "sector_characters": rows,
        "connected_gauge_and_wall_baseline": (
            "The marked parity twists act trivially on the non-H267 coefficient "
            "sectors. Compare their common relative phase to the V118 basic "
            "character. The varying smooth split Dirac contribution comes from "
            "the H267 vertical zero modes. Positive vertical modes have symmetric "
            "projected Dirac spectrum."
        ),
        "converted_sign": (
            "Write H=r2(c1(L2)), C=r2(c1(E_c)), A=r2(a), T=r2(beta4(a)). "
            "The character 4 xi(x*z) is the sign of A*T*H and 2 xi(y*z) is "
            "the sign of H*p³. This follows by the integral differential cups "
            "and the spin Wu vanishing of A*H² and p*H². The total basic "
            "character with the marked H267 change in each sector is "
            "(-1)^integral(H*(A*C+epsilon_R*A*T+epsilon_P*p³))."
        ),
        "common_minimal_central_C2_extensions": {
            "solutions": central["solutions"],
            "necessary": "The (0,0) sector is the V121 character with exactly four solutions.",
            "sufficient": (
                "The V121 covers set H=tau0*p²+sigma0*A*p on a lift. In the additional "
                "H*A*T term, the first summand is Sq¹(tau0*A*T*p) and pairs to zero "
                "on an oriented manifold, and the second has the factor A²=0."
            ),
            "square_root_of_L2_kills_all_four": True,
        },
        "scope": (
            "Closed spin five-dimensional bases with independent horizontal finite "
            "lines and the marked split product atlas. Localized and nonsplit "
            "fermion responses with other isotropy data require separate matching."
        ),
    }
