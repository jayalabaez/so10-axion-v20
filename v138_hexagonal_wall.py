"""A linear wall matter realization for the redesigned C3 projected index."""

import sympy as sp

from v138_hexagonal_index import PAIR_POWERS, NEUTRAL_SWITCHES, ell, fixed_polynomial, h, lam, s


# (normal fermion weight, absolute determinant power, number of copies).
# A nonzero determinant power denotes a conjugate pair with equal normal weight.
SINGLET_ROWS = ((-9,1,1), (-1,0,1), (3,0,1), (3,1,7), (5,0,1), (5,4,2))
HIGGS_FERMIONS = (1,-3,1)  # X+, X-, Z with scalar weights 2,-2,2


def line_index(weight):
    return weight**3/6-weight*lam/12


def wall_polynomial():
    # One 11 of fermion weight +1. Its weights are zero and five
    # conjugate pairs, and its ch2 is p1(V) = 2 ell + h².
    result = 11*line_index(s)+s*(2*ell+h*h)
    result += sum(line_index(r*s) for r in HIGGS_FERMIONS)
    for r,q,copies in SINGLET_ROWS:
        result += copies*line_index(r*s+q*h)
        if q:
            result += copies*line_index(r*s-q*h)
    return sp.expand(result)


def mass_checks():
    # Superpotential weight 2 because the preserved superspace coordinate
    # has weight +1. A bilinear of two fermion weights r needs -2r more.
    rows = []
    for r,q,copies in (*SINGLET_ROWS,(1,0,1)):
        power_plus,power_minus = max(0,-r),max(0,r)
        if 2*(r+1)+2*power_plus-2*power_minus != 2:
            raise ValueError("a wall mass breaks normal rotations")
        rows.append({"fermion_weight":r,"det_power":q,"copies":copies,
                     "X_plus_power":power_plus,"X_minus_power":power_minus})
    # Rigid holomorphic Hessian at X+=X-=v=1, coupling=1, Z=0.
    plus,minus,driver = sp.symbols("plus minus driver")
    w = driver*(plus*minus-1)
    fields = [plus,minus,driver]
    point = {plus:1,minus:1,driver:0}
    if any(sp.diff(w,f).subs(point) != 0 for f in fields):
        raise ValueError("the product driver is off shell")
    mass = sp.hessian(w,fields).subs(point)
    if mass.rank() != 2 or mass*sp.Matrix([1,-1,0]) != sp.zeros(3,1):
        raise ValueError("the wall product flat direction changed")
    spectators = 11+sum(copies*(2 if q else 1) for _,q,copies in SINGLET_ROWS)
    return {
        "bilinears_last_row_is_11":rows,
        "massive_spectator_components_per_site":spectators,
        "normal_product_hessian_rank_out_of_three":mass.rank(),
        "extra_rigid_flat_chiral_directions_on_three_sites":3*(3-mass.rank()),
        "retuned_bulk_zero_mode_components":NEUTRAL_SWITCHES+2*len(PAIR_POWERS),
        "construction":"Write the invariant driver term Z(X+ X- − v²). At nonzero v set the two X values to v and the driver and spectator fields to zero. The relative X rescaling is flat in the rigid truncation. The background normal connection is external here, with no independent four-dimensional vector assumed to eat this mode. Give each spectator a nonzero holomorphic mass using the displayed dimensionless powers of X± divided by a mass scale. The 11 and neutral singletons have symmetric self-masses. All determinant pairs have invariant off-diagonal masses.",
        "bulk_masses":"The four retuned neutral hyper zero modes and conjugate singlet pairs of external charges ±2 and ±4 have scalar normal weight zero. They admit full-rank bilinears multiplied by X+ at one wall, assuming nonzero overlaps in the rigid truncation. The same factor dresses the V134 pair of elevens coupled to the orbit field. Multiplication by a nonzero scalar preserves the rank-nine matrix. No Kaluza-Klein mass gap is inferred from the projected Hessian.",
    }


def higgs_site():
    # At the V134 reduction, the orbit tangent has an invariant symmetric
    # pairing from the Killing form on the complement of the centralizer.
    # The two old driver line pairs are each dual to themselves as sums.
    a = sp.symbols("a")
    terms = []
    for r,dimension in ((-1,42),(-1,4),(1,2)):
        terms.append(dimension*(line_index(a+r*s)+line_index(-a-r*s)))
    if sp.expand(sum(terms)) != 0:
        raise ValueError("the dual wall fields did not cancel the reduced-sector anomaly")
    return {
        "added_dual_components":42+4+2,
        "definition":"At the single V134 Higgs site use scalar normal weight zero for the adjoint orbit and two pairs of breaking lines, weight two for their product drivers, and weight one for every family scalar. The family fermions have normal weight zero. The V134 mirror-mass and light Yukawa operators then have total scalar weight two. All original breaking-sector fermions, including the tangent of the nonlinear orbit, are accompanied by new chirals in dual stabilizer representations of opposite fermion normal weight. The corresponding holomorphic associated bundles exist by the same complex-orbit construction as V134. Each old/new pair has opposite index, including its reduced gauge and normal terms.",
        "masses":"The complex orbit tangent has a nondegenerate invariant symmetric form from the adjoint trace pairing. Each pair of opposite Higgs lines has the symmetric evaluation form. The 42+4 new components can thus have quadratic masses multiplied by X-. The two neutral driver partners use X+. All these new fields have zero expectation values. Their quadratic terms vanish along with first derivatives at the old solution. The three copies of the V134 family block keep their separately vanishing connected gauge anomaly.",
    }


def wall_certificate(bulk, v134):
    polynomial = wall_polynomial()
    total = sp.expand(polynomial+fixed_polynomial(bulk))
    if total != 0:
        raise ValueError("the total local six-form did not cancel")
    if (v134["wall_higgs"]["wall_bilinear_rank_out_of_11"] != 9
            or v134["wall_higgs"]["orbit_dimension"] != 42
            or v134["chiral_wall_sector"]["families"] != 3):
        raise ValueError("the V134 Higgs background changed")
    return {
        "per_site_representations":{
            "11_external_neutral_fermion_weight":1,
            "X_plus_X_minus_Z_fermion_weights":list(HIGGS_FERMIONS),
            "singlets_weight_det_power_copies":[list(row) for row in SINGLET_ROWS],
        },
        "normal_action":"Use the flat R holonomy that compensates the order-three rotation. The four-dimensional superspace coordinate has continuous spin-normal weight +1, so a Weyl fermion of weight r has scalar partner of weight r+1. For an intrinsic wall scalar choose the finite character inverse to its total geometric and external stabilizer phase. Concretely the spin root has phase −1 and the external charge-one line has phase −1 modulo three. An intrinsic scalar of normal weight w and external charge p needs flavor character w+p modulo three. The preserved superspace coordinate is invariant. A superpotential of normal weight two and zero external charge has exactly the compensating finite character. Bulk hyper scalars used on the wall are the invariant projections.",
        "site_wall_polynomial":str(polynomial),
        "sum_at_each_of_three_sites":str(total),
        "wall_masses":mass_checks(),
        "Higgs_site_only":higgs_site(),
    }
