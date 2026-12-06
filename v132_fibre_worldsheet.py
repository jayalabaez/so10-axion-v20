"""Calibrate the nonabelian source sign against the six-dimensional index and fibre CFT."""

from fractions import Fraction as F
from itertools import combinations
from math import gcd


def dot(left, right):
    return left[0]*right[1]+left[1]*right[0]


def spin_traces(cartan):
    """Trace the weights of the 11 and of its exterior square, the adjoint."""
    weights = [0]+list(cartan)+[-x for x in cartan]
    adjoint = [x+y for x,y in combinations(weights,2)]
    return tuple(sum(z**k for z in rep) for rep in (weights,adjoint) for k in (2,4))


def perturbative_index(charges, counts, hvt):
    """Coefficients in lambda²,p2,lambda*p,p²,lambda*h²,p*h²,h⁴; h=2x."""
    H,V,T = hvt
    dim = 11
    moments = {k:dim*sum(q**k for q in charges)+sum(n*q**k for q,n in zip(range(0,10,2),counts,strict=True))
               for k in (2,4)}
    a = spin_traces([1,0,0,0,0])
    b = spin_traces([1,1,0,0,0])
    # The one-loop invariant quartic has two independent terms, p² and
    # sum_i x_i^4. These Cartan probes separate their coefficients.
    quartic_first = F(len(charges)*a[1]-a[3],24)
    quartic_second = F(len(charges)*b[1]-b[3],24)
    p_squared = (quartic_second-2*quartic_first)/2
    irreducible_quartic = quartic_first-p_squared
    coefficient_ch2 = F(len(charges)*a[0]-a[2],2)
    coefficients = [
        F(4*(7*(H-V)+23*T-291),5760),
        F(-4*(H-V+29*T-273),5760),
        -coefficient_ch2/12, p_squared, -F(moments[2],96),
        F(sum(q*q for q in charges),8), F(moments[4],384),
    ]
    return coefficients, irreducible_quartic


def tensor_index(a,b,c,sign):
    """Y=(a/2)lambda + sign*(b/2)p + (c/8)h²; return its half-square."""
    return [F(dot(a,a),8), F(0), F(sign*dot(a,b),4), F(dot(b,b),8),
            F(dot(a,c),16), F(sign*dot(b,c),16), F(dot(c,c),128)]


def geometric_string(Q,a,b,c):
    q2, qa, qb = dot(Q,Q), dot(Q,a), dot(Q,b)
    cL,cR = 3*q2-9*qa+2,3*q2-3*qa
    return {"Q":list(Q),"Q_squared":q2,"Q_dot_K":qa,"interacting_cL_cR":[cL,cR],
            "full_cL_cR":[cL+4,cR+6],"geometric_SO11_U1_levels":[qb,dot(Q,c)],
            "little_group_level":str(1+F(q2+qa,2))}


def d16plus_gauge_sector():
    # Eleven real SO(32) fermions furnish B5 at level one. Pair five
    # Cartans inside the 11, one unused bridge, and ten inside the other 21.
    half = [0]*6+[3,3,3,2,2,1,1,0,0,0]
    h = [2*x for x in half]
    diagonal = half.copy()
    diagonal[0] += 1
    if (sum(x*x for x in h) != 148 or sum(half)%2 != 1 or sum(diagonal)%2
            or gcd(*half) != 1):
        raise ValueError("the level or the diagonal center embedding changed")
    # The last ten Cartans belong to the SO(21) complement. The mixed
    # 11 x 21 generators transform in the B5 vector with these U1 weights.
    return {
        "external_cocharacter":h, "level":sum(x*x for x in h),
        "primitive":True, "minimal_diagonal_cocharacter_squared":sum(x*x for x in diagonal),
        "vector_charges_in_mixed_currents":sorted({0,*[abs(x) for x in h[6:]]}),
        "construction":"In the Spin(32)/Z2 D16+ chiral gauge lattice, Spin(11) rotates 11 of the 32 real fermions and the orthogonal 21-dimensional space supplies a commuting Cartan. Long roots have norm two. The embedded B5 currents are bilinears at level one, and J_h has level h.h. Integer D16+ vectors have even sum. h/2 has odd sum, while e1+h/2 has even sum. Thus the Spin(11) central sign equals the external half-turn. Since h/2 is not in D16+ and h/2 has coprime components, h is primitive. This embeds the connected Spin^c(11) in the current sector. Additional currents and their removal by compactification require separate data.",
    }


def smooth_heterotic_bundles(spectrum):
    """Both statements concern smooth, perturbative K3 bundles with adjoint zero modes."""
    charges = spectrum["bulk_vector_charge_magnitudes"]
    multiplicity = charges.count(6)
    singlets = spectrum["singlet_counts_by_q0_q2_q4_q6_q8"][3]
    if multiplicity != 2 or singlets != 11 or 0 in charges or set(charges) != {4,6}:
        raise ValueError("the charged vector or singlet spectrum changed")
    # Rank 21 = s + 2 sum_q r_q. An unpaired real line on K3 is
    # trivial, supplying an extra massless gauge vector in the 11.
    ranks = [(s,r) for s in range(3,22,2) for r in range(1,(21-s)//2+1)]
    minimum = min(s*(2*r+multiplicity) for s,r in ranks)
    # One B5 adjoint sits in the E8 currents. Every other grade-one
    # multiplet is affine-primary for the index-one subalgebra. The
    # highest-root inequality lambda_1+lambda_2 <= 1 allows 1,11,32.
    decompositions = []
    for spinors in range(6):
        vectors = 30-9-4*spinors
        if vectors < 0:
            continue
        neutral = 248-55-11*vectors-32*spinors
        if neutral >= 0:
            decompositions.append([vectors,spinors,neutral])
    allowed = [row for row in decompositions if row[2] <= 21]
    if minimum <= singlets or allowed != [[5,4,10]]:
        raise ValueError("the smooth K3 bounds have changed")
    return {
        "assumptions":"Supersymmetric large-volume smooth K3 bundle, perturbative massless matter from the ten-dimensional adjoint cohomology, unbroken gauge algebra exactly B5 plus U1 (massive Abelian vectors need not survive), the usual level-one gauge sector and the frozen six-dimensional vector and hyper content. The Spin(32)/Z2 argument assumes vector structure. Singular compactifications, extra nonperturbative sectors, and a nonperturbatively realized gauge algebra require separate tests.",
        "spin32":{
            "neutral_real_rank_lower_bound":3,"required_vector_charge6_full_hypers":multiplicity,
            "charge6_singlet_lower_bound":minimum,"available_charge6_singlets":singlets,
            "proof":"At index one the 32 real fermions contain one defining B5 vector and 21 singlets. A second vector has index at least two, the 32-spinor has index four relative to the vector, and all other nontrivial irreps are too large. The real rank-21 complement splits by the unbroken external circle into a neutral real H of odd rank s and conjugate pairs of complex E_q of rank r_q. Rank one would yield a parallel real neutral line on simply connected K3, hence additional neutral gauge vectors in the 11. Therefore s>=3. Exact gauge algebra rules out parallel sections of H_C and E6 or its dual; the supersymmetric holonomy gives polystable slope zero bundles and Serre duality supplies the same vanishing in H2. Absence of neutral vector hypers gives h1(H_C)=0, and two full charge-six vector hypers give h1(E6)=2. These charged representations are complex, so no half-hyper factor occurs. K3 Riemann-Roch is chi=2 rank+integral ch2. Thus integral ch2(H_C)=-2s, integral ch2(E6)=-2r-2 and c1(H_C)=0. The adjoint includes the gauge singlet H_C tensor E6 of charge six, whose Euler index is -s(2r+2). Its h1 is at least s(2r+2)>=12, already exceeding the frozen 11. The bound is independent of the chosen integral external cocharacter.",
        },
        "E8_times_E8":{
            "multiplicities_11_32_1_before_rank_constraint":decompositions,
            "multiplicities_11_32_1_after_rank_constraint":allowed,
            "unbroken_extra_neutral_vector_multiplicity_at_least":1,
            "proof":"The two embedding indices add, so an index-one B5 acts in just one E8. Besides its own adjoint, the orthogonal grade-one complement consists of B5 level-one primaries: positive current mode one maps to the vacuum by the inner product, zero on that complement, and higher modes annihilate grade one. The dominant-weight bound for highest root e1+e2 permits only 1,11,32. In units of the 11 trace index, the B5 adjoint has index 9, the spinor 4, and the E8 adjoint restricted at index one has index 30. For m vectors and n spinors, m+4n=21 and t=193-11m-32n counts the centralizer dimension. Of the two nonnegative solutions only (m,n,t)=(5,4,10) has t<=21, since the centralizer has rank at most three. The multiplicity space of the real 11 is real of dimension five. External U1 eigencharges of magnitudes four and six require two real charged planes and leave a neutral real line. Holonomy preserving the unbroken B5 and U1 must preserve this real line, which is flat and trivial on K3. Thus the adjoint supplies an additional unbroken (11,0) gauge generator. A U1 component in the second E8 acts trivially on these first-E8 adjoint modes.",
        },
        "explicit_embedding_charge12_crosscheck":"For the exhibited cocharacter the charge-six complex subbundle has rank three. With two vector hypers ch2(E6) integrates to -8. The charged singlet in its exterior square has charge 12 and chi=6-8+c1(E6)^2/2 <= -2 since c1 is primitive with respect to the Kahler class (slope zero). This independently forces forbidden charge-12 modes for that example.",
    }


def build_fibre_worldsheet(v91,v119,v131):
    spectrum = v91["quantized_scout"]
    lattice = v119["tensor_lattice_and_tadpole_constraints"]["fixed_continuous_factorization"]["embeddings"]["even_U"]
    a,b,c = lattice["a"],lattice["b"],lattice["c"]
    if (v131["conditional_fibre_candidate"]["candidate_charge_in_effective_orientation"] != [-1,0]
            or v91["tensor_cone"]["F4_lattice_map"]["a_maps_to_K"] != [-2,-6]
            or c != list(map(int,spectrum["c"])) or c != [-472,-148]
            or a != [2,2] or b != [2,-1]):
        raise ValueError("the F4 map or frozen anomaly coefficients changed")
    index,quartic = perturbative_index(spectrum["bulk_vector_charge_magnitudes"],
                                        spectrum["singlet_counts_by_q0_q2_q4_q6_q8"],spectrum["H_V_T"])
    branches = {}
    for label,sign in (("minus_b",-1),("plus_b",1)):
        tau = lattice["source_signs"][label]["h_square_coefficient"]
        if [F(z,8)+sign*F(y,2) for z,y in zip(c,b,strict=True)] != tau:
            raise ValueError("the ambient Spin-c and Cartan normalizations disagree")
        branches[label] = tensor_index(a,b,c,sign)
    difference = [x-y for x,y in zip(branches["plus_b"],branches["minus_b"],strict=True)]
    if (quartic != 0 or index != branches["plus_b"]
            or difference != [0,0,1,0,0,22,0]):
        raise ValueError("the bulk index and signed source comparison failed")
    fibre = geometric_string([-1,0],a,b,c)
    other = geometric_string([-3,-1],a,b,c)
    embedding = d16plus_gauge_sector()
    so_c = F(55,10)
    right_budget = fibre["interacting_cL_cR"][1]
    if right_budget != 6 or embedding["level"] != fibre["geometric_SO11_U1_levels"][1]:
        raise ValueError("the fibre anomaly budget or charge normalization changed")
    return {
        "perturbative_calibration":{
            "coefficient_order":["lambda²","p2(T)","lambda*p","p²","lambda*h²","p*h²","h⁴"],
            "hyper_minus_vector_index_and_gravity":[str(v) for v in index],
            "irreducible_SO11_quartic_coefficient":str(quartic),
            "half_tensor_square_by_sign":{k:[str(v) for v in row] for k,row in branches.items()},
            "delta_half_square": "p (lambda+22 h²)",
            "matching_sign":"plus_b",
            "normalizations":"On the honest Spin(11) x U1 Cartan, p=p1(V)=sum x_i² and h=2x for external charge-one x. The Spin-c half-class is (p-h²)/2 and lambda=p1(T)/2. In the index orientation chosen by the hyper Weyl, the spin-1/2 index is A-hat ch. The two-form self-duality and gravitino contributions give the gravitational p1² coefficient [7(H-V)+23T-291]/5760 and p2 coefficient -4[H-V+29T-273]/5760. Pure nonabelian p² fixes the relative overall index and GS orientation on its own.",
            "mixed_derivation":"The squared-weight traces of 11 and adjoint are 2p and 18p. Their net ch2 is -6p, giving +lambda*p/2. The three vector charges 6,4,6 give +11h²p. Since the adjoint is the exterior square of the vector, the quartic residual of three vectors minus adjoint is -p²/2. Thus the signed mixed mismatch of the inherited minus_b branch already occurs on smooth continuous gauge backgrounds. Adjusting a flat equivariant phase cannot alter these local coefficients. This is a calculation for the stated bulk chiral spectrum and ordinary classes.",
            "change_of_source":"Y_plus - Y_minus = b p1(V), since tau_plus-tau_minus=b. A purely b-charged Bianchi correction shifts W_b by -p1(V), leaving the transverse test chi(Y) fixed.",
        },
        "fibre":fibre,
        "chirality_and_unitarity":{
            "calibration":"For a convention in which a left-moving complex Weyl has anomaly q²x²/2-p1(T2)/24, the whole fibre has cL-cR=12 and gravitational term -p1(T2)/2. This equals the tangent restriction of Q.Y on Q=-e1; a uniform reversal changes gauge and gravity together. The neutral center-of-mass sector supports no bulk gauge currents. The inherited minus_b branch gives net (left minus right) levels (-1,148). The plus_b branch gives (1,148).",
            "frozen_minimum_right_SO11_level":1,
            "frozen_minimum_right_SO11_plus_R_Sugawara":str(so_c+1),
            "available_interacting_right_c":right_budget,
            "frozen_deficit":str(so_c+1-right_budget),
            "plus_b_left_gauge_Sugawara":str(so_c+1),
            "plus_b_left_interacting_remainder":str(fibre["interacting_cL_cR"][0]-so_c-1),
            "proof":"The geometric fibre has a small (0,4) right R algebra SU(2) at level cR/6=1. Bulk gauge symmetry acts as flavor and commutes with R. The right B5 Sugawara cost at level one is 55/(1+9)=11/2 and is monotone for larger levels. The commuting SU(2) costs 1. Positivity of the coset requires their sum at most 6. The bound excludes the frozen signed fibre even if additional left B5 currents are allowed. The scope is the conventional nondegenerate compact unitary string with the geometric R symmetry and neutral center of mass.",
        },
        "positive_current_sector":embedding,
        "smooth_heterotic_bundle_tests":smooth_heterotic_bundles(spectrum),
        "larger_curve_check":{**other,"curve":"S+5F","scope":"For this genus-zero class the same right Sugawara test alone cannot exclude opposite chirality. This curve does not replace the required ruling fibre of a genuine F4 realization."},
        "limitations":"This constructs a chiral current algebra for the sign selected by the local six-dimensional index. It neither specifies its K3 gauge bundle nor obtains the equivariant string sector, the Higgs vacuum, the mixed fixed-point coefficient, or a full compact anomaly cancellation.",
        "primary_sources":["https://arxiv.org/html/1905.08261","https://arxiv.org/abs/1905.13213",
                           "https://doi.org/10.1103/PhysRevLett.54.502","https://arxiv.org/abs/hep-th/0612030"],
    }
