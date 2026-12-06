"""Localized Weyl spectra for the two V120 split wall characters."""

from collections import Counter
from itertools import product
from math import factorial

import sympy as sp

from susy_v113_compact_wall_monodromy_audit import require


COLOR = (
    (1, 1, 2, 0),
    (1, 0, 0, 0),
    (0, 1, 0, 0),
    (-1, 0, 2, 0),
    (0, -1, 2, 0),
    (-1, -1, 0, 0),
)
PARITY = ((1, 0, 0, 0),)*2+((-1, 0, 0, 1),)*2
SHORT_PARITY = ((2, 0, 0, 0), (-2, 0, 0, 1))
TARGET = "(-1)^<a_bar*h_bar*c1(E_c)_bar + p^3*h_bar,[Y]>"


def aps_line_product(*line_classes):
    """Index density through degree six of the product of line differences."""
    weights = [(sum(line for line, included in zip(line_classes, picks, strict=True) if included),
                (-1)**(len(line_classes)-sum(picks)))
               for picks in product(range(2), repeat=len(line_classes))]
    character = [sp.expand(sum(sign*weight**degree for weight, sign in weights)/factorial(degree))
                 for degree in range(4)]
    require(character[:3] == [0, 0, 0], "the wall product acquired a lower Chern character")
    return character[3]


def virtual_terms(*line_weights):
    """Expand a product of formal line differences in the weight basis."""
    return [(tuple(sum(q*bit for q, bit in zip(axis, picks, strict=True))
                   for axis in zip(*line_weights, strict=True)),
             (-1)**(len(line_weights)-sum(picks)))
            for picks in product(range(2), repeat=len(line_weights))]


def conjugation_reduced_weights(terms):
    """Identify negative anomaly summands with conjugate Weyl representations."""
    counts = Counter()
    for (h, c, r, p), n in terms:
        if (h, c) == (0, 0) and r % 2 == 0:
            continue  # This line is real and admits an invariant Majorana mass.
        if (h, c) < (0, 0):
            h, c, r, p, n = -h, -c, -r, -p, -n
        counts[h, c, r % 4, p % 2] += n
    return {key: count for key, count in counts.items() if count}


def invariant_mass_entries(weights):
    """One upper-triangular slot per symmetry-allowed Weyl mass matrix entry."""
    return [[i+1, j+1] for i, (h, c, r, p) in enumerate(weights)
            for j in range(i, len(weights))
            if (g := weights[j])[0]+h == 0 and g[1]+c == 0
            and (g[2]+r) % 4 == 0 and (g[3]+p) % 2 == 0]


def spectrum(weights):
    """Record the continuous moments and exact invariant quadratic constraints."""
    moments = {(a, b): sum(h**a*c**b for h, c, _, _ in weights)
               for a, b in ((1, 0), (0, 1), (3, 0), (2, 1), (1, 2), (0, 3))}
    require(not any(moments.values()), "the defect packet has a continuous local anomaly")
    mass_entries = invariant_mass_entries(weights)
    require(not mass_entries, "the proposed defect packet has an invariant quadratic slot")
    return {
        "left_Weyl_count": len(weights),
        "left_Weyl_weights_L_K_D_R_P": [list(weight) for weight in weights],
        "continuous_linear_L_K_and_cubic_L3_L2K_LK2_K3": list(moments.values()),
        "local_continuous_I6": "0",
        "allowed_symmetric_mass_slots": mass_entries,
        "max_invariant_quadratic_mass_rank": 0,
    }


def color_block(orientation=1):
    """Use K for any honest vacuum or determinant line on one stratum."""
    require(orientation in (-1, 1), "the stratum sign must be plus or minus one")
    weights = tuple((orientation*h, orientation*k, r, p) for h, k, r, p in COLOR)
    return {"orientation": orientation,
            "virtual_representation": f"{orientation:+d}*(R-1)*(L-1)*(K-1)",
            **spectrum(weights)}


def color_pair_lower_bound():
    """Exclude one or two vectorlike line pairs with arbitrary C4 charges."""
    # A left Weyl in Fρ^r pairs with the conjugate of Fρ^s in the continuous census.
    # On a C4 lens with the canonical spin lift use eight times the reduced eta.
    lens = (0, 3, 4, 3)
    residues = set()
    for m, n, r, s in product(range(8), range(8), range(4), range(4)):
        d, ell = r-s, lens[r]-lens[s]
        residues.add(((d*m*m) % 4, (d*n*n) % 4, (d*m*n) % 4, (ell*m) % 8, (ell*n) % 8))
    moduli = (4, 4, 4, 8, 8)
    target = (0, 0, 2, 0, 0)
    require((0, 0, 0, 0, 0) in residues and target not in residues
            and all(tuple((x-y) % mod for x, y, mod in zip(target, vector, moduli, strict=True))
                    not in residues for vector in residues),
            "one or two pairs can now realize the target color character")
    witness = [(1, 1, 2, 0), (1, 0, 0, 2), (0, 1, 0, 2)]
    witness_residues = [
        ((r-s)*m*m, (r-s)*n*n, (r-s)*m*n, (lens[r]-lens[s])*m, (lens[r]-lens[s])*n)
        for m, n, r, s in witness
    ]
    require(tuple(sum(row) % mod for row, mod in zip(zip(*witness_residues, strict=True), moduli,
                                                      strict=True)) == target,
            "the three-pair witness changed")
    return {
        "ansatz": (
            "Any number of Weyl pairs vectorlike under U(1)_L x U(1)_K, each pair of charges "
            "plus/minus (m,n), with arbitrary independent C4 tags. Set P trivial."
        ),
        "necessary_residues": list(target),
        "moduli": list(moduli),
        "enumerated_single_pair_vectors": len(residues),
        "minimum_number_of_Weyl_fields_in_ansatz": 6,
        "witnesses": (
            "On S1 x S2 x S2 use primitive C4 circle holonomy and respectively h=u+v, "
            "k=u+v, or h=u,k=v. They give the diagonal and mixed charge residues mod4. "
            "On L3(4;1,1) x S2 with either h or k the sphere generator, the canonical "
            "lens eta coordinates (0,3,4,3)/8 give the two linear residues mod8."
        ),
        "scope": "No lower bound here for arbitrary non-pairwise or nonabelian wall spectra.",
    }


def build_wall_fermion_packet(v120):
    """Construct two localized split-wall inverse spectra without changing the bulk."""
    require(v120["reconstructed_wall_checks"]["basic_split_fermion_character_after_reconstruction"] == TARGET
            and v120["empty_orbit_reconstruction"]["relative_ordinary_smooth_anomaly_phase"] == "1",
            "the V120 smooth or split baseline changed")
    u, b, h, c = sp.symbols("u b h c")
    color_density = aps_line_product(u, h, c)
    parity_density = aps_line_product(b, b, h)
    shorter_difference = aps_line_product(b, h, h)
    require((color_density, parity_density, shorter_difference) == (u*h*c, b*b*h, b*h*h),
            "the wall APS density changed")
    r_line, s_line, l_line, c_line = (0, 0, 2, 0), (0, 0, 0, 1), (1, 0, 0, 0), (0, 1, 0, 0)
    for weights, terms in (
        (COLOR, virtual_terms(r_line, l_line, c_line)),
        (PARITY, virtual_terms(s_line, s_line, l_line)),
        (SHORT_PARITY, [(q, -n) for q, n in virtual_terms(s_line, (2, 0, 0, 0))]),
    ):
        require(conjugation_reduced_weights((q, 1) for q in weights) == conjugation_reduced_weights(terms),
                "an actual Weyl packet does not realize the relative virtual class")
    long_packet = spectrum(COLOR+PARITY)
    short_packet = spectrum(COLOR+SHORT_PARITY)
    require(long_packet["left_Weyl_count"] == 10 and short_packet["left_Weyl_count"] == 8,
            "the physical Weyl counts changed")
    return {
        "target_inverse": TARGET,
        "split_lines": {"R": "rho^2", "S": "sigma", "L": "L2", "C": "det(E_c)"},
        "virtual_color": "(R-1)*(L-1)*(C-1)",
        "virtual_parity": "(S-1)^2*(L-1)",
        "APS_density": str(color_density+parity_density),
        "APS_explanation": (
            "The classes u=c1(R), b=c1(S), h=c1(L), c=c1(C) extend as ordinary line classes. "
            "The common spin filling exists since Omega5^Spin(BU(1)^n)=0. The only AHSS "
            "entry in total degree five is H4(-;Z/2), and the two adjacent d2 maps "
            "kill it: Sq2 of the degree-two generators gives the squares, and Sq2 of "
            "each mixed degree-four monomial gives a distinct nonzero cubic combination. "
            "Each triple line difference has rank, ch1 and ch2 zero, so the APS index "
            "density is exactly the indicated integral degree-six product. On the "
            "boundary the flat holonomy representatives for R and S are a_bar/2 and p/2. "
            "Multiplication by a flat differential character uses the other integral "
            "classes. Reduction of c1(S) is Sq1(p)=p^2, giving the two desired sign terms."
        ),
        "actual_ten_Weyls": long_packet,
        "actual_eight_Weyls": short_packet,
        "virtual_to_actual": (
            "Expand the virtual triple products. A negative summand is replaced by a left "
            "Weyl with its conjugate representation because the spin-five eta character "
            "changes sign under conjugation. Rank-one neutral or finite real sign "
            "summands admit invariant Majorana masses and carry no anomaly. After "
            "dropping them the color piece has six Weyls and the parity piece has four."
        ),
        "short_parity_proof": (
            "The two Weyls L^2 and S L^-2 give −(S−1)(L^2−1) after dropping real neutral "
            "signs and a vectorlike reference. Since S^2=1 on the boundary, this equals "
            "(S−1)^2(L−1)−(S−1)(L−1)^2 as a boundary class. The last term has six-form "
            "APS density b h^2 and flat boundary value <p h_bar^2>/2=0: on a spin "
            "five-manifold Sq2(p h_bar)=p h_bar^2 and the second Wu class vanishes."
        ),
        "color_pair_lower_bound": color_pair_lower_bound(),
        "separate_geometric_strata_candidate": {
            "z00_color": color_block(-1),
            "z11_color": color_block(1),
            "z00_parity": spectrum(SHORT_PARITY),
            "honest_local_lines": {
                "L00": "L2' rho^-1",
                "L11": "L2' N11^-2 rho^-1",
                "K00": "kappa00",
                "K11": "kappa11 rho^-1",
            },
            "line_descent_and_split_comparison": (
                "In the V116 oriented marked strata the charge-two external line L2' is "
                "isotropy-even at z00 and sign at z11. The equivariant complex normal "
                "line N11 has phase i at z11, so N11^-2 compensates this sign. On the "
                "split family it is horizontally trivial and L00=L11=L2. The oriented "
                "V116 vacuum lines satisfy kappa11/kappa00=C rho on split backgrounds. "
                "The rho^-1 decoration removes the extra Bockstein term."
            ),
            "localized_left_Weyl_total_with_short_parity": 14,
            "local_continuous_I6_each_stratum": "0",
            "arbitrary_nonsplit_phase_matching_established": False,
        },
        "mass_and_scope": (
            "On the original spin wall backgrounds the full connected line charges and "
            "both finite tags forbid every quadratic mass matrix entry in either packet. "
            "An everywhere invertible ordinary quadratic mass respecting the full "
            "group pairs dual representations or acts on a self-dual real representation, "
            "whose symmetric Majorana term gives an invariant regulator. Such a packet "
            "would have trivial anomaly and cannot have this nontrivial inverse. The "
            "proposed Weyls are new four-dimensional gapless defect modes and are absent "
            "on smooth backgrounds without strata. Couplings to existing modes, "
            "symmetry-breaking gaps, or interacting topological order are different "
            "physical branches and are not established here."
        ),
        "primary_sources": [
            "https://arxiv.org/abs/hep-th/9405012",
            "https://arxiv.org/abs/2311.18023",
        ],
    }
