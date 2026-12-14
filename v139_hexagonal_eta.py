"""Compute the horizontal finite phase independently from projected fermions."""

from fractions import Fraction
from itertools import combinations

import sympy as sp

from v139_branched_tensor import ell, h, lam


a, H = sp.symbols("a H")


def wall_rows(packet):
    """(weight under the horizontal line, determinant charge, multiplicity)."""
    for weight in packet["X_plus_X_minus_Z_fermion_weights"]:
        yield -weight,0,1
    for weight,power,count in packet["singlets_weight_det_power_copies"]:
        yield -weight,power,count
        if power:
            yield -weight,-power,count


def tensor_reduction():
    # Both coarse sources contain -4D². H is pulled back from S²,
    # so integrating over the sphere extracts the coefficient of H.
    branch = H+a
    first = lam+2*ell-58*h*h-4*branch**2
    second = lam-ell-19*h*h-4*branch**2
    return sp.expand(first*second).coeff(H,1)


def fermion_reduction(packet):
    """Relative six-form from the four-dimensional projected chiral complex."""
    p = 2*ell+h*h

    def contribution(weight,rank,ch2):
        return weight*a*(ch2-rank*lam/12)+rank*(weight*a)**3/6

    # Both light vector hyper chirals and the eight switched singlet
    # modes have horizontal weight +1. Gauge weights occur in dual pairs.
    hypers = contribution(1,30,2*p+(11*3**2+1**2+2**2)*h*h)
    gauge = contribution(-1,56,9*p)
    # Tensorino, extra normal component of the gravitino, and 4D gravitino.
    gravity = contribution(1,2,0)+contribution(-1,3,2*lam)
    site = contribution(-packet["11_external_neutral_fermion_weight"],11,p)
    for weight,power,count in wall_rows(packet):
        site += contribution(weight,count,count*(power*h)**2/2)
    return sp.expand(hypers+gauge+gravity+3*site)


def lens_three(weight):
    # Positive-linking orientation. A unit index on the sphere multiplies
    # the relative reduced spin Dirac eta on the three-dimensional factor.
    r = weight % 3
    return Fraction(r*(r-3),6)


def sphere_lens_fermions(packet, j, mixed_degree=1):
    """One gauge plane f+m a and external determinant f on S² × L³(3)."""
    vector = [(1,mixed_degree),(-1,-mixed_degree)]+[(0,0)]*9
    adjoint = [(n+n2,m+m2) for (n,m),(n2,m2) in combinations(vector,2)]

    def relative(weights,charge,shift):
        return sum((n+charge)*(lens_three(m+shift)-lens_three(m)) for n,m in weights)

    hyper = sum(relative(vector,q,j) for q in (3,-3))
    hyper += sum(relative([(0,0)],q,j) for q in (1,-1,2,-2))
    gauge = relative(adjoint,0,-j)
    site = relative(vector,0,-packet["11_external_neutral_fermion_weight"]*j)
    for weight,power,count in wall_rows(packet):
        site += count*relative([(0,0)],power,weight*j)
    # The other gravitational, tensor and neutral spinors have zero
    # two-dimensional index. The reduced Higgs fields cancel in dual pairs.
    return (hyper+gauge+3*site) % 1


def lens_five_characters():
    # Reverse the boundary orientation of the Euler -3 disk, so a³=+1/3.
    z = sp.Symbol("z")
    cyclotomic = z*z+z+1
    values = []
    for weight in range(3):
        total = 0
        for k in (1,2):
            denominator = z**(-k%3)-z**k
            inv = sp.invert(denominator,cyclotomic,z)
            total -= sp.rem((z**(weight*k)-1)*inv**3,cyclotomic,z,domain=sp.QQ)/3
        values.append(Fraction(total))
    return values


def pure_lens_fermions(packet):
    xi = lens_five_characters()
    values = []
    for j in range(3):
        # T(L5)_C - 2 is stably 3(L+L^-1)-3. Subtract the untwisted
        # value before combining with the pointwise spin-half modes.
        def gravitino(k):
            return 3*(xi[(k+1)%3]+xi[(k-1)%3]-xi[k%3])

        bulk = 32*xi[j]+56*xi[-j]+gravitino(-j)-gravitino(0)
        site = 11*xi[(-packet["11_external_neutral_fermion_weight"]*j)%3]
        site += sum(n*xi[(r*j)%3] for r,_,n in wall_rows(packet))
        values.append((bulk+3*site)%1)
    return values


def build_eta_comparison(parent):
    packet = parent["wall_sector"]["per_site_representations"]
    if (parent["fixed_index"]["pair_counts_q1_through_q4"] != [1,1,0,0]
            or parent["fixed_index"]["neutral_hypers_with_nontrivial_character"] != 4):
        raise ValueError("the projected singlet characters changed")
    matter = fermion_reduction(packet)
    tensor = tensor_reduction()
    difference = sp.Poly(2*(matter-tensor),ell,h,lam,a,domain=sp.ZZ)
    if any(coeff%3 or powers[-1] == 0 for powers,coeff in difference.terms()):
        raise ValueError("horizontal phase does not match on the spin product family")
    mixed = [sphere_lens_fermions(packet,j) for j in range(3)]
    pure = pure_lens_fermions(packet)
    # On L5(3), lambda=0 since 2lambda=3a². Positive linking gives
    # integral a³=1/3. On the mixed family only the ell term survives.
    cubic = int(tensor.coeff(a,3))
    linear = int(tensor.coeff(a,1).coeff(ell))
    if (mixed != [Fraction(linear*j,3)%1 for j in range(3)]
            or pure != [Fraction(cubic*j**3,3)%1 for j in range(3)]):
        raise ValueError("independent lens spectra disagree with the tensor phase")
    return {
        "tensor_relative_six_form":str(tensor),
        "fermion_relative_six_form":str(matter),
        "twice_fermion_minus_tensor":str(difference.as_expr()),
        "mixed_lens_fermion_turns":list(map(str,mixed)),
        "pure_lens_fermion_turns":list(map(str,pure)),
        "L5_unit_relative_characters":list(map(str,lens_five_characters())),
        "domain":"The quotient has underlying space S² × B⁵, where B is spin. Take the three fixed points constant and the branch line D=H+a, with H the sphere generator and a an order-three flat line on B. All pre-twist gauge data are pulled back from B. Use the split product metric locally, with horizontal monodromy by the prescribed rotation, and the V138 free kinetic operators. Evaluate relative to a=0. The real transgression forms have identical local densities for the three flat choices.",
        "horizontal_weights":"In the product presentation the normal bundle has only the vertical twist. Since E=D+t, the horizontal part of t is −a, and s+t on a wall has horizontal weight −1. A wall fermion of weight r therefore sees −r a. Bulk chirals invariant under the vertical rotation have internal character opposite to their geometric character. Both vector hyper chirals and the eight singlet modes see +a. The gauginos and the four-dimensional gravitino see −a. The tensorino and extra spinor from the normal gravitino components see +a. In the latter case, the normal vector character cancels the noninvariant R component. The four-dimensional gravitino uses the ghost-subtracted rank-three stable twist. Nonzero vertical Dirac modes pair at the same holonomy since the vertical operator commutes with the rotation and interchanges chiralities. Opposite tensors have the same geometric transport. The normal-neutral families do not vary with a, and dual Higgs-sector contributions cancel.",
        "comparison":"Use ch2(V)=p1(V)=2ell+h². For a packet with zero first Chern character, rank n and horizontal charge k the relative spin index is ka(ch2−n lambda/12)+n(ka)³/6. Twice the difference of the summed polynomial and the integrated tensor product is integral with a factor of 3a in every term. The V138 degree-five spin bordism calculation allows the gauge bundle and a as an ordinary line to extend together. Differential APS then kills twice the relative mismatch. The normalized flat mismatch is three-primary by reduced BC3 bordism, hence zero. This comparison is made before adding mass profiles or turning on extra independent finite twists.",
        "pure_lens_method":"For L⁵(3;1,1,1) the finite spherical sum gives the spinor eta differences directly. The stable tangent identity T_C−2=3(L+L⁻¹)−3 gives the relative gravitino sum, since the connection transgression cancels for a flat rank-zero variation. The result tests the pure cubic term independently of the mixed sphere-flux probe.",
    }
