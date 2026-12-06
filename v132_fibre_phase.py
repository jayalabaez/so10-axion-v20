"""Null-string polarization on the effective vertical quarter-turn family."""

from fractions import Fraction
from itertools import combinations

import sympy as sp

import v131_lifted_orbifold_source as lifted


f, u, x, d = sp.symbols("f u x d")
PRODUCTS = ((f*u,8),(f*x,4),(u*x,4),(x**2,4),(f*d,2),(u*d,2),(x*d,2),(d**2,2))


def reduce_four(expression):
    poly = sp.Poly(expression,f,u,x,d)
    if any(sum(powers) != 2 or not coeff.is_Integer for powers,coeff in poly.terms() if coeff):
        raise ValueError("expected an integral degree-four polynomial")
    return sp.Add(*(int(poly.coeff_monomial(term)) % modulus * term for term,modulus in PRODUCTS))


def coefficients(expression):
    poly = sp.Poly(reduce_four(expression),f,u,x,d)
    return [int(poly.coeff_monomial(term)) for term,_ in PRODUCTS]


def source(a, aligned, root_sign=0):
    """Work on X_4. Separately taking two nonintegral Pontryagin halves is unnecessary."""
    n = 2*u+x
    plane = x-2*a*u
    e = [f+plane,plane,plane+d,plane+d,plane+d]
    h = f+(2+2*a)*u+d
    roots = [n,*e,h]
    half = f+3*x+(2-4*a)*u+2*d
    if sp.expand(sum(roots)-2*half) != 0:
        raise ValueError("the combined real bundle has lost its spin lift")
    half += root_sign*d
    combined_lambda = 2*half**2-sum(left*right for left,right in combinations(roots,2))
    p_vector = sum(q**2 for q in e)
    return reduce_four(combined_lambda-19*h**2-(p_vector if aligned else 0))


def local_characters(order, sign_weight, aligned):
    """One fibre of the real vector representation as five polarized complex lines."""
    plane = [1,1]+[(1+sign_weight) % order]*3
    n, h = 1,sign_weight
    combined = [n,*plane,h]
    if sum(combined) % 2:
        raise ValueError("the combined stabilized normal and gauge lift must be spin")
    # Integer weights in a spin maximal torus, before reducing the result.
    half = sum(combined)//2
    c2 = sum(a*b for a,b in combinations(combined,2))
    q1 = 2*half**2-c2
    y2 = q1-19*h**2-(sum(q*q for q in plane) if aligned else 0)
    # A finite rank-zero relative Dirac packet. Positive means positive index.
    pole_plus = [*plane,6*h,h] if aligned else [6*h,h]+[0]*4
    pole_minus = [n]+[0]*6 if aligned else [n,*plane]
    if len(pole_plus) != len(pole_minus):
        raise ValueError("the finite comparison acquired a gravitational rank")
    return {
        "order":order, "translation_sign_weight":sign_weight, "combined_root_weights":combined,
        "Y2":y2 % order, "fibre_Q_dot_Y":-y2 % order,
        "relative_lens_turns":str(Fraction(-y2,order) % 1),
        "spin_double_relative_lens_turns":str(Fraction(-4*y2,2*order) % 1),
        "opposite_chirality_weights": [pole_plus,pole_minus],
    }


def build_fibre_phase(v131):
    q = v131["conditional_fibre_candidate"]["candidate_charge_in_effective_orientation"]
    if q != [-1,0] or v131["lifted_orbifold"]["Y2"] != [6,2,4,4,1,0,0,1]:
        raise ValueError("the inherited fibre or V131 source changed")
    tag_rows = {}
    for a in range(4):
        hist, physical = source(a,False), source(a,True)
        if source(a,True,root_sign=1) != physical:
            raise ValueError("a flat sign on the combined spin root changed the half class")
        known = lifted.tensor_classes([2,-1],[-60,-18],horizontal_tag=a)[1]
        pull = {x:2*lifted.v,u:lifted.u,f:lifted.f,d:lifted.d}
        if lifted.reduce_four(hist.subs(pull,simultaneous=True)-known) != 0:
            raise ValueError("the canonical effective class fails the V131 restriction")
        # N=E0+E1-E2; E1-E0=d-N and d=2E1-E2. All three are supported.
        n = 2*u+x
        supported = f*(d-n)+(2*(1+a)*u+2*x)*n+x*d
        if reduce_four(physical-supported) != 0:
            raise ValueError("a bulk term survived the effective fixed-section decomposition")
        tag_rows[str(a)] = {"historical_minus_b_Y2":coefficients(hist),
                            "aligned_plus_b_Y2":coefficients(physical)}
    sites = (("z00",4,0),("z11",4,2),("z10_z01",2,1))
    return {
        "charge":q, "self_Euler_coefficient":0, "linear_polarization":"-Y2",
        "scope": "Effective vertical C4 Borel torus, with the fixed horizontal primitive lens cover, its tangent spin structure and marked gauge data. All stabilizer lens evaluations are rank-normalized finite relative responses on positive-linking test lenses.",
        "degree_four_monomials":[str(term) for term,_ in PRODUCTS],
        "coefficient_moduli":[modulus for _,modulus in PRODUCTS],
        "effective_source_by_horizontal_tag":tag_rows,
        "combined_spin": "T plus the real Spin(11) vector plus the underlying real charge-two determinant plane has a spin lift: after removing the base spin tangent and the trivial vector direction, its complex plane roots are N, the five roots of E, and h'. Their sum is twice f+3x+(2-4a)u+2d as an integral class. The ineffective central sign cancels in stable Spin. On the physical spin double the class lambda of the combined bundle minus 19h'^2 restricts to the inherited minus-b Y2. Subtracting p1(V) gives the aligned plus-b Y2. A choice of compatible combined spin connection gives the differential refinement. Changes of the square root by a flat sign leave its integral half-Pontryagin class unchanged.",
        "aligned_supported_current": "W_b=Y2_plus=f(E11-E00)+[2(1+a)u+2x]N+x d. Both N=E00+E11-E2 and d=2E11-E2 are integral equivariant sums of the fixed orbit Thom classes. Pulling to the spin double sends x to 2v, giving f(E11-E00)+2(1+a)u N. This removes the V131 regular-point bulk term on the aligned branch. chi(Y) is unchanged, so the extra magnetic current remains essential.",
        "geometric_magnetic_source_test":{
            "ordinary_quarter_turn_pullback_image_in_Z8":sorted({4*i % 8 for i in range(4)}),
            "required_transverse_current_at_z00":2,
            "normal_root_kernel_phase":-1,
            "argument":"Suppose a bosonic source is a signed sum of ordinary equivariant Thom classes of invariant embedded worldvolumes with constant integral lattice charges. The ineffective central C2 in C8 acts identically on ambient points, so it acts identically on each embedded worldvolume and its geometric normal. These data and the oriented Thom class factor through effective C4. Their restriction at z00 pulls back from H4(BC4;Z) into the subgroup {0,4} of H4(BC8;Z). Applying the integral charge functional chi preserves this subgroup and cannot give the required 2. Equivalently an equivariant bosonic section of the root line M^3 on a fixed stratum must vanish everywhere: its central stabilizer acts by -1 on every value over a fixed base point. A transverse zero construction of the coefficient 3w on this stratum therefore fails.",
            "scope":"The obstruction concerns ordinary embedded-source Thom currents, including introducing extra charge species with that same type of current. Generalized flux, center-sensitive quantum charge, projective sources or a different allowed background category require separate analysis.",
        },
        "fixed_points": {
            name: {site:local_characters(order,sw,aligned) for site,order,sw in sites}
            for name,aligned in (("historical_minus_b",False),("aligned_plus_b",True))
        },
        "aligned_finite_fermion_witness": "Positive-chirality E plus L'^6 plus L' and opposite-chirality N plus six neutral lines have equal complex rank seven. At a fixed site their relative index is (p1(V)+37h'^2-N²)/2. Removing the common spin-base gravitational response leaves exactly the aligned fibre polarization. This realizes the ordinary finite tests on the reduced gauge group. The five charged planes give the vector Cartan form; the two external fields carry charge-one-normalized weights 12 and 2, hence level 148. The packet is an anomaly witness, not a complete critical string spectrum.",
        "known_limits": "Ordinary descent of this particular null-string polarization does not imply ordinary descent of its magnetic charge class, a full orbifold anomaly functor, or a globally calibrated string. The responses on three test lenses specify cyclic restrictions and do not furnish a full partition function or junction law.",
        "primary_sources":["https://arxiv.org/abs/1608.05894","https://arxiv.org/abs/1905.02093","https://arxiv.org/abs/1808.01334"],
    }
