"""Break Spin-c(14) at the old Higgs site and retain a hidden SU(2)."""

from itertools import combinations

import sympy as sp


def orbit_data():
    j = sp.Matrix([[0,-1],[1,0]])
    h = sp.diag(j,j,2*j,2*j,2*j,3*j,3*j)
    entries = list(combinations(range(14),2))
    columns = []
    for a,b in entries:
        x = sp.zeros(14)
        x[a,b],x[b,a] = 1,-1
        y = x*h-h*x
        columns.append(sp.Matrix([y[r,c] for r,c in entries]))
    tangent = sp.Matrix.hstack(*columns)
    mass = h-sp.I*sp.eye(14)
    weak = sp.diag(sp.eye(4),sp.zeros(10))
    if (h*h.H != h.H*h or tangent.rank() != 74 or mass.rank() != 12
            or any(weak*v != v for v in mass.nullspace())):
        raise ValueError("the enlarged orbit or Higgs kernel changed")
    # On U2 x U3 x U2_H take determinant coordinates w,c,r. A character z
    # of the double cover obeys z² = w c r h, with h the external determinant.
    # Dividing z by r and retaining w,c gives old data with h_old=h/r.
    # a different choice z_old=z gives h_old=h*r, used below.
    weights = sp.Matrix([[-1,3,3,0],[0,0,6,0],[0,0,0,1]])
    if weights.rank() != 3 or weights*sp.Matrix([3,1,0,0]) != sp.zeros(3,1):
        raise ValueError("an unwanted abelian generator survives")
    return {
        "orbit_dimension":tangent.rank(),"mass_rank_of_14":mass.rank(),
        "remaining_gauge_dimension":91+1+8-tangent.rank()-weights.rank(),
        "surviving_6Y_on_W_k_p_hidden": [3,1,0,0],
        "construction":"At the Higgs site take the complex adjoint orbit of v diag(J,J,2J,2J,2J,3J,3J), with J the real plane rotation generator. The centralizer has unitary blocks of sizes 2,3,2. The compact representative commutes with its adjoint. The orbit has 74 tangent directions, all on broken complex gauge orbits. The V134 bilinear with H−iv now has rank 12 of 14. Both kernel components are in the first block. The two original line pairs and a new determinant pair for the last U(2) have nonzero fixed products, equal magnitudes within each pair and three independent abelian charges. Their product drivers and the extra line pair have the same dual-partner construction as V138. The last U(2) leaves a hidden SU(2).",
        "descent":"In the unitary centralizer let w,c,r be the three determinant characters and h the external determinant line. Taking the spin lift of the three real unitary blocks together with the external plane gives a root z with z²=w c r h. Project to the V134 group by keeping the first two matrices and z, replacing h_old by h r. Pull back the family and mirror couplings along this map. A bulk Higgs of external charge ±6 uses h^(±3) rather than (h r)^(±3), so dress it by the corresponding power of the new determinant breaking line when it occurs in a pulled-back Yukawa. The new breaking lines have scalar normal weight zero. At r=1 the reduced group is the old group times SU(2) with no further identification. This preserves the three light families and one weak Higgs pair at the projected level.",
    }


def hidden_matter():
    # For a doublet and its dual a mass via evaluation is nondegenerate.
    # At the hidden SU(2) use two of each so all quarks have massive mirrors.
    multiplets = []
    for colors,flavors in ((2,2),(3,3)):
        components = 2*colors*flavors
        invariants = flavors**2+2
        # The SU(2) four doublets have six mesons, including the two
        # contractions that in Q, Qtilde notation are baryons.
        if colors == 2 and (2*flavors)%2:
            raise ValueError("odd number of doublets")
        multiplets.append({
            "colors":colors,"flavors":flavors,"quark_components":components,
            "invariants_and_drivers":invariants,"quark_mirror_components":components,
            "driver_mirror_components":invariants,"holomorphic_beta":3*colors-flavors,
            "mass_dressed_by_Xminus":flavors,
        })
    return {
        "blocks":multiplets,
        "action":"Add both hidden sectors at the Higgs site. For U(2) use two fundamental and two dual chirals. For the separate SU(3) use three flavors of triplets and antitriplets. All these light quarks have scalar normal weight zero. Give every chiral a partner in the dual representation with the opposite fermion weight. Only the partners receive the symmetric evaluation mass dressed by X−. For each independent composite coordinate introduce a gauge singlet driver of scalar weight two and its opposite-fermion-weight partner with an X+ mass. Operators fixing a hidden U(2) baryon to zero use the opposite determinant breaking field to make the operator neutral. All driver terms then have weight two. The SU(3) baryon terms require inverse powers of a mass scale. The trial sets other superpotential terms to zero.",
        "anomalies":"Each added chiral and partner has opposite full wall index. The two hidden SU(2) descriptions have even doublet count before and after removing partners. Both gauge groups are vectorlike in the light theory. The original family cancellation pulls back with the group map. These are checks of the effective wall fields at the orbit and the usual doublet parity, without an all-background bordism proof.",
    }


def threshold_charges():
    # Restrict the vector weights to the Cartan acting on the last two planes.
    vec = [(sign*a,sign*x) for a,x in zip((1,1,2,2,2,3,3),(0,0,0,0,0,1,-1),strict=True)
           for sign in (-1,1)]
    adj = [(a+b,x+y) for (a,x),(b,y) in combinations(vec,2)]
    total = sum(x*x for _,x in adj)//2
    broken = sum(x*x for a,x in adj if a)//2
    index = sum(x*x for _,x in vec)//2
    higgs = [a-1 for a in (-3,3)]
    if (total,broken,index) != (24,20,2) or 0 in higgs:
        raise ValueError("incorrect hidden index")
    # Orbit and dual cancel. The extra matched light blocks each have
    # net zero index. Compare weights of the unintegrated measure with
    # insertions needed to absorb the massive modes, as in V142.
    uv2 = -total+2*index-3*2*index
    uv3 = -6-3*2*5
    minus2 = broken//2+3*2+2
    plus2 = index
    minus3 = 3*5+3
    if (uv2+2*(minus2-plus2) or uv3+2*minus3 or (uv2+8)%3 or (uv3-24)%3):
        raise ValueError("mass insertion phase mismatch")
    return {
        "Spin14_indices_total_broken_hidden":[total,broken,total-broken],
        "Higgs_mass_entries_on_hidden_planes":higgs,
        "horizontal_UV":[uv2,uv3],"horizontal_IR":[0,0],
        "mass_powers_Xminus_Xplus":[[minus2,plus2],[minus3,0]],
        "proof":"For the last SU(2) the 14 has two doublets, so the embedding has unit index. The 24 gaugino modes leave four. The dual orbit consumes ten X− factors, the six spectator 14s six, the hidden quark mirrors two and the bulk Higgs block two X+ factors. For the separate SU(3) the three spectator pairs and the quark mirrors require 15+3 X− factors. The UV weights −32 and −36 agree modulo three with −8 and +24 from integrating the two tensor couplings over the sphere. The mass insertions restore zero horizontal weight in both low-energy blocks. Each has 2N gaugino and 2N matter modes, consistent with a quantum constraint. These powers test phases and do not normalize the strong scales.",
    }
