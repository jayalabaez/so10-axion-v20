"""A localized rigid chiral-family sector for the enhanced hexagonal wall."""

from collections import Counter

import sympy as sp


# (name, Spin(5) dimension, SU(3) representation, k=6t, multiplicity).
# The external charge p equals k on the family and on the spinor Higgs pair.
FAMILY = (
    ("Psi_q", 4, 3, 1, 1), ("Psi_l", 4, 1, -3, 1),
    ("U", 1, -3, -4, 2), ("D", 1, -3, 2, 2),
    ("E", 1, 1, 6, 2), ("N", 1, 1, 0, 2),
)


def family_anomalies():
    totals = Counter()
    for _, spin, color, k, copies in FAMILY:
        dimension = spin * abs(color) * copies
        triality = {1: 0, 3: 1, -3: -1}[color]
        if (k-triality) % 3 or (k % 2) != int(spin == 4):
            raise ValueError("the wall representation does not descend")
        totals["SU3_cubic"] += copies*spin*triality
        totals["SU3_squared_k"] += copies*spin*k*int(abs(color) == 3)
        totals["Sp2_squared_k"] += copies*abs(color)*k*int(spin == 4)
        totals["k_linear"] += dimension*k
        totals["k_cubic"] += dimension*k**3
        totals["Sp2_fundamentals"] += copies*abs(color)*int(spin == 4)
    if totals["Sp2_fundamentals"] != 4 or any(v for k,v in totals.items() if k != "Sp2_fundamentals"):
        raise ValueError("the family fails a four-dimensional anomaly test")
    return dict(totals)


def light_family():
    charged = Counter()
    for _, spin, color, k, copies in FAMILY:
        branching = [(2,0), (1,1), (1,-1)] if spin == 4 else [(1,0)]
        for weak, w in branching:
            charged[(color,weak,3*w+k)] += copies
    for color, y in ((3,4), (3,-2), (1,-6), (1,0)):
        other = -color if color == 3 else 1
        # A neutral pair consumes two neutral chiral multiplets.
        charged[(color,1,y)] -= 1
        charged[(other,1,-y)] -= 1
    light = sorted([list(rep) for rep,n in charged.items() for _ in range(n)])
    if any(n < 0 for n in charged.values()) or sum(abs(c)*d for c,d,_ in light) != 16:
        raise ValueError("the family mass pairing changed")
    return light


def higgs_fluctuations():
    # On the holomorphic gauge slice for the six broken adjoint directions,
    # delta H commutes with H0. (T+1)^3 has zero first and second jets on
    # the selected one-dimensional eigenspace, so all adjoint cross terms vanish.
    normalized_T = sp.diag(-1, 0, 0, 1)
    projection = (normalized_T + sp.eye(4))**3
    pair = sp.zeros(9)
    pair[:4,4:8] = projection
    pair[4:8,:4] = projection
    pair[8,0] = pair[0,8] = pair[8,4] = pair[4,8] = 1
    axial = sp.Matrix([[0,0,1],[0,0,1],[1,1,0]])
    # Stabilizer equations on (W,k,p), including a pure external charge.
    vev_weights = sp.Matrix([[-1,3,3],[0,0,6]])
    if pair.rank() != 8 or axial.rank() != 2 or vev_weights * sp.Matrix([3,1,0]) != sp.zeros(2,1):
        raise ValueError("the rigid Higgs slice or connected hypercharge changed")
    return {"spinor_pair_driver_rank_out_of_9":pair.rank(), "axial_pair_driver_rank_out_of_3":axial.rank(),
            "adjoint_plus_new_holomorphic_Hessian_rank_out_of_22":4+pair.rank()+axial.rank(),
            "broken_generator_count":6+vev_weights.rank(), "surviving_six_Y_coefficients_on_W_k_p":[3,1,0]}


def connected_bordism():
    # Cohomological Sq^2 represented on H^4 generators l²,s,e, with
    # H^6 basis l³, ls, le, c3(E). The incoming spin d2 is its dual.
    incoming = sp.Matrix([[0,0,0,0],[1,1,0,0],[0,0,1,1]])
    outgoing = sp.Matrix([[1,0,0]])
    if outgoing*incoming != sp.zeros(1,4) or outgoing.rank()+incoming.rank()!=3:
        raise ValueError("an unresolved connected spin bordism class remains")
    return {
        "group":"G=(Sp(2) x U(3))/<(-1,-I)>. The family factors through the map [S,A,z] -> [S,zA] from the connected Spin-c(11) wall group since p=k. An A block in Spin(6)=SU(4) acts as diag(A,det(A)^-1). The two central relations (-1,-I,1) and (-1,I,-1) map to the identity.",
        "bundles":"Set E=A tensor det(A)^-1, V=S tensor det(A)^-1 and L=det(E). V has a nondegenerate L-valued symplectic form. Conversely a unitary E and compact similitude V with matching multiplier lift pointwise by choosing a square root of det(E)^-1, with precisely the indicated sign ambiguity. The kernel of det(E):G->U(1) is Sp(2) x SU(3).",
        "argument":"In the fibration BSp(2) x BSU(3) -> BG -> BU(1) the integral cohomology of base and fibre is even and free. The Chern classes s=c2(V), e=c2(E), c3(E) lift fibre generators through degree six. Thus l=c1(L) generates H2, l^2,s,e generate H4 and l^3,ls,le,c3(E) generate H6. The roots x,l-x,y,l-y of V give c3(V)=ls-l^3 and c1(V)=2l. The complex-bundle Sq^2 rule yields Sq^2(l)=l^2, Sq^2(l^2)=0, Sq^2(s)=ls+l^3 and Sq^2(e)=le+c3(E) modulo two. In the homological spin AHSS only (4,1) is present at total degree five. The integral incoming and mod-two outgoing d2 maps exhaust it. Thus Omega_5^Spin(BG)=0. Together with the polynomial this cancels the family's connected spin four-dimensional gauge anomaly even on nonliftable G bundles.",
        "incoming_d2":[list(map(int,row)) for row in incoming.tolist()],
        "outgoing_d2":[list(map(int,row)) for row in outgoing.tolist()], "Omega5_Spin_BG":0,
    }


def build_chiral_family(alternative):
    old = alternative["rigid_higgs"]
    if old["adjoint_hessian_rank_out_of_10"] != 4 or old["bilinear_rank_out_of_5"] != 3:
        raise ValueError("the enhanced vacuum from which the family branches changed")
    return {
        "site_and_lifts":"Use the enhanced j=0 wall with Spin(5) x U(3) preimage in Spin(11) and external circle modulo the common sign. The color 4 of Spin(6) branches as 3_1+1_-3 in k units. Its exterior square contains the vector 3_-2, in agreement with the color-plane Y=-1/3. The j=0 rotation has A=omega I3, det(A)=1 and external z=omega^2 from the charge-two determinant h'=N at zero flux. Thus zA=1. A purely external charge +/-6 is invariant as well. Choose intrinsic wall scalar phases trivial and the preserved four-dimensional supersymmetry.",
        "left_chiral_representations_per_family":[list(row) for row in FAMILY],
        "external_weights":"p=k on the listed family; two singlet species per type are independent fields. New spinor and axial Higgs pairs are vectorlike. Replicate the chiral family block three times for three generations.",
        "per_family_continuous_anomalies":family_anomalies(), "connected_global_anomaly":connected_bordism(),
        "rigid_Higgs_action":"Use new wall spinors h+ and h- of (k,p)=(3,3),(-3,-3), and external-only spin singlets a+,a- of p=+6,-6. Choose units with adjoint v and spinor and axial scales nonzero. With Omega the invariant skew pairing and T=rho(H)/(iv), add m Omega(h-,(T+I)^3 h+)+S[Omega(h-,h+)-u^2]+D[a+a--b^2]. The compact adjoint chosen in the C3 vacuum gives T eigenvalues (-1,0,0,1). Take h+ in ker(T+I), h- its symplectic dual with equal norm, a+ and a- of equal norm, S=D=0. Each opposite pair cancels its moment map. The selected eigenvectors annihilate the alignment polynomial and its adjoint first variation, preserving F_H=0. Product constraints fix the two scales.",
        "rigid_Higgs_rank":higgs_fluctuations(),
        "rigid_Higgs_rank_proof":"Fix the six complex adjoint gauge-orbit directions; perturbations of H in its centralizer preserve each eigenspace. The triple root makes the alignment term's adjoint Hessian and mixed derivatives vanish on this slice. The old four-dimensional adjoint block remains invertible. The alignment masses pair the other three spinor components, and the product driver fixes the longitudinal product. The two remaining holomorphic null directions on the slice are broken abelian gauge orbits. The two moment maps fix their real gauge rescalings. The connected stabilizer has algebra su(3)+su(2)+u(1)_Y, with 6Y=3W+k. There can also be a finite gauge remnant.",
        "mirror_mass_terms":"Spinor 4=2_0+1_1+1_-1 in weak dimension and W. Couple Omega(Psi_q,h+) U1, Omega(Psi_q,h-) D1, Omega(Psi_l,h+) N1, Omega(Psi_l,h-) E1. The subscripts denote one copy of each species. These are invariant for k,p and all nonabelian factors. At nonzero spinor VEVs they pair 8+8 components per family. The other four conjugate multiplets and the two weak doublets survive. All matter has zero vacuum value, preserving the computed rigid equations.",
        "light_chiral_matter_color_weak_sixY_per_family":light_family(),
        "light_yukawa_operators":"Let Gamma(Phi) be Clifford multiplication by the SO(5) vector hyper. The surviving Y=+1/2 doublet has p=-6 and Y=-1/2 has p=+6. For up quarks or neutrinos use a+ Omega(h+,Gamma(Phi_u)Psi) U2 or N2. For down quarks or charged leptons use a- Omega(h-,Gamma(Phi_d)Psi) D2 or E2. These higher-dimensional wall superpotential operators have zero continuous charges, and the basic spinor Clifford matrix element from W=0 to W=+/-1 is nonzero. Each species can carry an independent family matrix. No numerical Yukawas or neutrino masses are predicted.",
        "scope":"A proposed localized supersymmetric effective action on the redesigned rigid vacuum. A four-dimensional connected-gauge anomaly calculation for its matter cannot determine singular six-dimensional inflow, gravitational or R/finite orbifold anomaly of the full theory, a UV regulator, or supersymmetry breaking. Nonzero flux backgrounds can force extra Higgs defects; the earlier tensor test on the parent family does not prove their full dynamics. No old gates are promoted.",
        "primary_sources":["https://arxiv.org/abs/1910.11277","https://arxiv.org/abs/2011.10102"],
    }
