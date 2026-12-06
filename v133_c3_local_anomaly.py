"""Local index of the colored hexagonal bulk projection."""

from fractions import Fraction
from itertools import combinations


def fixed_point_index(phase):
    # The untwisted term belongs to the six-dimensional index. The two
    # nonidentity terms each have determinant 3 and the group order is 3.
    return Fraction(2 if phase % 3 == 0 else -1,9)


def local_moments(twist, phases=(0,1,2)):
    # (color character, weak-plane generator, SU3 cubic probe,
    #  SU3 quadratic probe, k). Both probes are traceless in the 3.
    positive = [(0,1,0,0,0),(0,0,0,0,0)]
    positive += [(1,0,a,b,-2) for a,b in zip((1,1,-2),(1,-1,0),strict=True)]
    vector = positive+[tuple(-v for v in row) for row in positive]+[(0,)*5]
    adjoint = [tuple(a+b for a,b in zip(r,s,strict=True)) for r,s in combinations(vector,2)]
    totals = [Fraction(0)]*3
    multiplets = [(adjoint,0),(adjoint,1)]
    multiplets += [(vector,m) for phase in phases for m in (phase,-1-phase)]
    for representation,intrinsic in multiplets:
        for color,weak,cubic,quadratic,k in representation:
            coefficient = fixed_point_index(intrinsic+twist*color)
            traces = (Fraction(cubic**3,-6),Fraction(k*quadratic**2,2),8*color*weak**2)
            for index,value in enumerate(traces):
                totals[index] += coefficient*value
    return totals


def build_local_anomaly(alternative):
    if alternative["pure_fixed_charges_with_zero_flux"] != [0,0,0]:
        raise ValueError("the V133 hexagonal geometry changed")
    residues = [local_moments(k) for k in (1,2,0)]
    if residues != [[-2,2,-16],[2,-2,16],[0,0,0]]:
        raise ValueError("the localized cubic or mixed index changed")
    return {
        "color_twists_at_sites":[1,2,0],
        "moment_order":["SU3_cubic","SU3_squared_k","twice_color_times_twice_weak_squared"],
        "raw_local_moments":[[int(value) for value in row] for row in residues],
        "projector":"For each left Weyl component of total phase m, the nonidentity local heat-kernel weight is (3 delta_(m=0)-1)/9. The conjugate hyperchirals have intrinsic weights m and -1-m, and the vector and adjoint chiral superfields have intrinsic weights 0 and 1. Both fundamental cubic and quadratic SU3 indices are normalized to one.",
        "honest_matter_obstruction":"On the local Spin-c(11) centralizer both 2C and 2T_w are integral circle generators. The element exp(2 pi i 2C/3) is an SU3 central element, where C is +1 on the color triplet of the vector. On any color irreducible su(3) representation the determinant of this element is 1. Thus its dimension times its 2C charge is divisible by three. Multiplying by the integer sum of squared 2T_w weights proves divisibility by three for any honest onsite representation. The bulk mixed moments +/-16 violate it. This particular bulk moment comes entirely from the adjoint since no vector hyper weight carries both color and weak-plane charge, so retuning vector flavor characters cannot fix it.",
        "inflow_scope":"The phases give opposite pure SU3 cubic residues. Connected Spin(11) has no invariant cubic polynomial yielding an ordinary universal five-dimensional Chern-Simons counterterm. Fixed-site bundle reductions or singular curvature can change the inflow analysis and require their own quantization. The calculation is the raw fermion index before such terms.",
        "primary_source":"https://arxiv.org/abs/hep-th/0612212",
    }
