"""Compare two presentations of a compensated square-orbifold family."""

from fractions import Fraction
from itertools import product


def rotate(vector, exponent):
    x, y = vector
    return ((x, y), (-y, x), (-x, -y), (y, -x))[exponent % 4]


def multiply(left, right, deck, rotation_order=4):
    """Space group on the universal torus cover, with lens deck group C8."""
    v, i, j = left
    w, l, h = right
    x, y = rotate(w, i + deck*j)
    return ((v[0]+x, v[1]+y), (i+l) % rotation_order, (j+h) % 8)


def rebase_element(element, shift, rotation_order=4):
    v, i, j = element
    return (v, (i+shift*j) % rotation_order, j)


def rebase_tags(deck, tag, parity, alpha, shift):
    return ((deck-shift) % 4, (tag+shift) % 4, (parity+alpha*shift) % 2)


def total_action(element, deck, tag, parity, alpha, tau):
    """Exponents of rotation A, horizontal D_R and P, plus the two Wilson translations."""
    (x, y), i, j = element
    return ((i+deck*j) % 4, (tag+deck)*j % 4,
            (alpha*i+parity*j+tau*(x+y)) % 2, (x, y))


def lens_pairing(order, left, right):
    """Integrated differential cup on an oriented lens space with primitive linking +1/order."""
    return Fraction(left*right, order) % 1


def cup_value(levels, order, tag_charge, normal_charge):
    aa, at, tt = levels
    return (aa*lens_pairing(order, tag_charge, tag_charge)
            + at*lens_pairing(order, tag_charge, normal_charge)
            + tt*lens_pairing(order, normal_charge, normal_charge)) % 1


def classify_cups():
    """Unit determinant flux on each sphere. Charges refer to the primitive lens line."""
    characters, invariant = set(), []
    for levels in product(range(4), range(2), range(2)):
        witnesses = ((4, 1, 0), (8, 0, 2), (8, 2, 2))
        characters.add(tuple(cup_value(levels, *w) for w in witnesses))
        agrees = all(cup_value(levels, 8, 2*a, 2*t) == cup_value(levels, 8, 2*(a+t), 0)
                     for a, t in product(range(4), repeat=2))
        aa, at, tt = levels
        if agrees != (at == 0 and tt == aa % 2):
            raise ValueError("lens probes disagree with the bilinear descent identity")
        if agrees:
            invariant.append(list(levels))
    if len(characters) != 16:
        raise ValueError("the three spin probes do not separate the marked cup coefficients")
    return {
        "coefficient_order_aa_at_tt": [4, 2, 2],
        "distinct_marked_characters_on_three_probes": len(characters),
        "rebasing_invariant_levels_aa_at_tt": invariant,
        "proof": "4R=0 and N=2M with 8M=0 imply 4R^2=2RN=2N^2=0. On L4 and L8 times a unit-flux sphere, the three pairs of lens charges (1,0), (0,2), (2,2) separate all sixteen choices. The difference from the split value is c[(at-2aa)RN+(tt-aa)N^2].",
        "generator": "c(R+N)^2, of order four; fixing its split response to one on all split backgrounds kills the entire descended subgroup of this ansatz.",
        "primitive_split_L4_turns_for_generator": str(cup_value((1, 0, 1), 4, 1, 0)),
    }


def build_atlas_rebasing(v122, v123, v129):
    tags = v122["marked_monodromic_cover_reduction"]["effective_horizontal_holonomies"]
    if (tags["D_R"], tags["P"]) != ("a+t", "p+alpha*r2(t)"):
        raise ValueError("V122 compensated deck tags changed")
    if v123["marked_projection_and_transport"]["C2_orbit_projection_ranks"] != [0, 1, 0, 1]:
        raise ValueError("V123 physical order-two orbit changed")
    parent = v129["combined_spin_refinement"]
    sectors = {}
    for label, witness in parent["normal_reference_lens8_times_sphere"]["sectors"].items():
        alpha, tau = int(label[1]), int(label[4])
        active = [s for s, bit in zip(("z00", "z11", "z10"), (alpha, alpha ^ tau, tau)) if bit]
        total_level = sum(parent["sites"][s]["corrected_Spin_c_basis_A_Q_B_I"][1] for s in active)
        raw_turns = total_level*lens_pairing(8, 2, 2) % 1
        split = rebase_tags(1, -1, alpha, alpha, 1)
        if (raw_turns != Fraction(witness["option_retaining_Q_reference_turns"])
                or raw_turns != Fraction(alpha, 2) or split != (0, 0, 0)):
            raise ValueError("the compensated lens witness fails to match V129")
        sectors[label] = {
            "alpha": alpha, "tau": tau, "active_sites": active, "sum_Q_levels": total_level,
            "raw_t_a_p": [1, 3, alpha], "split_t_a_p": list(split),
            "raw_Q_turns": str(raw_turns), "split_Q_turns": "0",
            "V129_uncompensated_input_rebased_t_a_p": list(rebase_tags(1, 0, 0, alpha, 1)),
        }
    return {
        "sectors": sectors, "ordinary_cup_classification": classify_cups(),
        "geometric_isomorphism": "On the common universal cover use F_b(v,i,j)=(v,i+bj,j). The rotation exponent i+t j is the same for target deck t-b. Thus F_b preserves the semidirect multiplication, translations, the vertical generator and its physical fixed strata. The inverse is F_-b. The base deck and metric are unchanged.",
        "total_bundle_isomorphism": "The commuting deck B_R=A D_R and vertical A P^alpha give horizontal tags (a+b,p+alpha*b) in the new presentation. The equality holds on the common cover before projection and includes the two translation signs P^tau. For the lifted rotation coordinate mod eight the same shear uses a C8 lift of b and fixes the vertical central element 4. This compares the specified lifts transported by that map.",
        "descent_criterion": "Any ratio natural under these isomorphisms and equal to one on all split presentations must equal one on each isomorphic presentation. The raw c N^2 ratio violates this on both alpha=1 sectors, including a=-t and p=alpha*t where the target tags vanish. This argument also applies to arbitrary fixed-point ratios with the same split normalization.",
        "domain": "Quotient equipped with total equivariant bundles, with a removable compensated C8 deck on this flat family. Keeping the chosen smooth covering atlas or independent bare horizontal labels as physical structure changes the category. Additional tensor or defect structure must itself be transported before applying the criterion to that theory.",
    }
