"""V155. A possible wall U(1) and an exact sign after Higgsing.

The charge assignments are a redesign. They are not inherited gauge symmetries.
"""

from collections import Counter
from math import pi

import numpy as np
import sympy as sp

from v133_chiral_family import FAMILY
from v154_higgs_portal import matrices
from v154_relic_transfer import disappearance


# Chiral scalar weights except for the gaugino, whose entry is a fermion weight.
WALL = {"A":(1,0),"B":(-1,2),"S+":(2,0),"S-":(-2,0),"D":(0,2),
        "gaugino":(0,1),"R+":(2,2),"R-":(-2,2),"U":(0,0),"V":(0,0)}


def ledger(spectators=True):
    """New perturbative coefficients, before restriction to the V143 orbit."""
    totals = Counter()
    def add(n,f,r,k=0):
        for label,term in (("F",f),("F3",f**3),("F2_normal",f*f*r),
                           ("normal2_F",r*r*f),("normal",r),("normal3",r**3),
                           ("F2_k",f*f*k),("k2_F",k*k*f),("F_normal_k",f*r*k)):
            totals[label] += n*term
    for sign in (1,-1,0):
        for name,spin,color,k,count in FAMILY:
            f = {"Psi_l":sign,"E":-sign,"N":-sign}.get(name,0)
            # Family fermions have normal weight zero. p=k on this block.
            add(spin*abs(color)*count,f,0,k)
            if spin==4:
                totals["Sp2_squared_F"] += abs(color)*count*f
            if abs(color)==3:
                totals["color_squared_F"] += spin*count*f
    for name,(f,w) in WALL.items():
        if not spectators and name in ("R+","R-","U","V"):
            continue
        add(1,f,w if name=="gaugino" else w-1)
    return dict(totals)


def wall():
    tags = dict(WALL,X=(0,2),P=(0,2),N=(0,-2),Hu=(0,0),Hd=(0,0),
                Ee=(-1,1),Lt=(0,1),Le=(1,1),Et=(0,1))
    allowed = ["S- X A A","A B","P Hu Hd","A Ee Lt Hd","Le Ee Hd","Lt Et Hd",
               "D S+ S-","D","N R+ R-","P U V"]
    forbidden = ["B","X A","B Hu Hd","P A Hu Hd","Ee Lt Hd","Et Le Hd"]
    def charges(word):
        pairs = [tags[name] for name in word.split()]
        return [sum(row) for row in zip(*pairs)]
    checks = {w:charges(w) for w in allowed+forbidden}
    if (any(checks[w]!=[0,2] for w in allowed) or
            any(checks[w][0]%2==0 for w in forbidden) or any(ledger().values())):
        raise ValueError("invalid wall charges")
    # Unit VEV and coefficients. The gauge vector removes the single null
    # direction of the holomorphic Hessian and supplies a real D curvature.
    a,b,d,r,s,u,v = fields = sp.symbols("a b d r s u v")
    superpotential = d*(a*b-1)+r*s+u*v
    point = dict(zip(fields,[1,1,0,0,0,0,0]))
    h = sp.hessian(superpotential,fields).subs(point)
    gauge = sp.Matrix([2,-2,0,0,0,0,0])
    if h.rank()!=6 or h*gauge!=sp.zeros(7,1):
        raise ArithmeticError("unexpected residual wall modulus")
    # Under the V133 group, re-use the charged-lepton tensor with family
    # labels tau and e. A is neutral under its original gauge factors.
    old = {name:k for name,_,_,k,_ in FAMILY}
    k = old["Psi_l"]-3+old["E"]
    p = k+6-6  # external Higgs charge and the a-minus dressing
    if (k,p)!=(0,0):
        raise ValueError("charged lepton tensor is not neutral")
    return dict(charges=tags,invariants=checks,old_k_p=[k,p],without_spectators=ledger(False),
                local_traces=ledger(),hessian_rank=h.rank(),chiral_fields=7,
                real_curvature_rank=(h.T*h+gauge*gauge.T).rank(),
                family_signs=[-1,-1,1])


def widths(m,scale):
    """Massless three-body direct widths from W=A E_e L_tau H_d / scale."""
    mat,split = matrices(m,-m.landmarks["false_r"])
    rows = []
    for sign,label in ((1,"even"),(-1,"odd")):
        e,v = np.linalg.eigh(mat@mat+sign*split)
        for mass,(a,b) in zip(m.scale*np.sqrt(e),v.T):
            d = m.scale*(mat[0]@[a,b])
            k = mass/(256*pi**3*scale**2)
            rows.append(dict(mode=label,mass_GeV=mass,two_fermions_GeV=k*mass**2*a*a,
                             three_scalars_GeV=k*d*d,width_GeV=k*(mass**2*a*a+d*d)))
    e,u = np.linalg.eigh(mat)
    for mass,a in zip(abs(e)*m.scale,u[0]):
        rows.append(dict(mode="Weyl",mass_GeV=mass,width_GeV=mass**3*a*a/(128*pi**3*scale**2)))
    return sorted(rows,key=lambda r:r["mass_GeV"])


def alternative(m,v153,data):
    result = wall()
    scale = data["top_stop"]["M_GeV"]
    result["benchmarks"] = []
    for c in (1.,5.):
        rows = widths(m,scale/c)
        late = disappearance(m,v153,rows)
        result["benchmarks"].append(dict(c=c,scale_GeV=scale/c,widths=rows,late=late))
    return result
