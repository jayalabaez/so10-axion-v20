"""V154. Normal weights, Higgs projection, rigid decay widths and matching."""

from math import pi, sqrt

import numpy as np
import sympy as sp

from v138_hexagonal_wall import HIGGS_FERMIONS
from v143_hidden_reduction import orbit_data
from v145_wall_breaking import normal_weights


def source_identity():
    """Row-span witnesses work even for finite additive charge groups."""
    # X, A, B, P, HuHd, portal spurion, superpotential charge.
    labels = ["fX","XAA","mAB","P_HuHd","lambda_P_A_HuHd"]
    matrix = sp.Matrix([[1,0,0,0,0,0,-1],[1,2,0,0,0,0,-1],
                        [0,1,1,0,0,0,-1],[0,0,0,1,1,0,-1],
                        [0,1,0,1,1,1,-1]])
    coeff = sp.Matrix([[1,-1,1,-1,1],[1,0,0,-1,1]])
    expected = sp.Matrix([[0,0,1,0,0,1,-1],[1,1,0,0,0,1,-1]])
    if coeff*matrix!=expected:
        raise ValueError("charge witness failed")
    return dict(inputs=labels,targets=["lambda_B","lambda_XA"],
                witnesses=[[int(x) for x in row] for row in coeff.tolist()])


def selection():
    _,fermions = normal_weights()
    w = dict(zip(("X","A","B","T"),[q+1 for q in fermions]))
    w.update(P=HIGGS_FERMIONS[0]+1,N=HIGGS_FERMIONS[1]+1,Hu=0,Hd=0,psi=1)
    # The two opposite external charges cancel. The wall character
    # compensates the geometric and external C3 phases as in V138.
    external = dict(Hu=6,Hd=-6)
    terms = {}
    for word in ("B","X A","P A","B A A","A psi psi","A Hu Hd","B Hu Hd",
                 "P A Hu Hd","X A Hu Hd"):
        names = word.split()
        weight = sum(w[k] for k in names)
        charge = sum(external.get(k,0) for k in names)
        terms[word] = dict(weight=weight,external=charge,character=(weight+charge)%3,
                           allowed=weight==2 and charge==0)
    j = sp.Matrix([[0,-1],[1,0]])
    h = sp.diag(j,j,2*j,2*j,2*j,3*j,3*j)
    mass = h-sp.I*sp.eye(14)
    left = sp.Matrix.hstack(*mass.T.nullspace())
    right = sp.Matrix.hstack(*mass.nullspace())
    overlap = left.T*right/2  # Each displayed eigenvector has norm sqrt(2).
    if (mass.rank()!=orbit_data()["mass_rank_of_14"] or overlap!=sp.eye(2)
            or left.T*mass*right!=sp.zeros(2) or w["A"]!=0 or w["B"]!=2):
        raise ValueError("unexpected projected Higgs pair or wall weights")
    return dict(scalar_weights=w,terms=terms,additive_witness=source_identity(),old_rank=mass.rank(),
                identity_overlap_rank=overlap.rank(),old_overlap_rank=(left.T*mass*right).rank())


def matrices(m,x):
    """Signed Re X/sqrt(f). Return the fermion matrix and split direction."""
    return np.array([[m.h*x,m.m],[m.m,0.]]),np.diag([m.h,0.])


def widths(m,mu,coupling):
    """Frozen cold masses. mu is in GeV. Neglect final masses."""
    if coupling<=0:
        raise ValueError("positive coupling required")
    x = -m.landmarks["false_r"]
    fermion,split = matrices(m,x)
    rows = []
    for sign,label in ((1,"even"),(-1,"odd")):
        values,u = np.linalg.eigh(fermion@fermion+sign*split)
        for mass,(a,b) in zip(m.scale*np.sqrt(values),u.T):
            k = coupling**2/(8*pi*mass)
            hol = m.scale*(m.h*x*a+m.m*b)
            hh = k*(hol**2+(4*mu**2*a*a if sign==1 else 0.))
            higgsinos = k*mass**2*a*a
            rows.append(dict(mode=label,mass_GeV=mass,A_probability=a*a,
                             HH_GeV=hh,higgsinos_GeV=higgsinos,width_GeV=hh+higgsinos))
    values,u = np.linalg.eigh(fermion)
    for mass,a in zip(abs(values)*m.scale,u[0]):
        rows.append(dict(mode="Weyl",mass_GeV=mass,A_probability=a*a,
                         width_GeV=coupling**2*a*a*mass/(4*pi)))
    return sorted(rows,key=lambda r:r["mass_GeV"])


def threshold(m,coupling,q=2.,x=None):
    """Leading finite Higgs soft mass from the split pair, in GeV².

    q and x are in sqrt(f) units. Both Higgs masses receive the same shift.
    Set mu and visible soft masses to zero only in this threshold.
    """
    if x is None:
        x = -m.landmarks["false_r"]
    mat,split = matrices(m,x)
    def term(s):
        e,u = np.linalg.eigh(mat@mat+s*split)
        if min(e)<=0:
            raise ValueError("tachyonic singlet")
        a = u[0]
        v = mat[0]@u
        return np.dot(e*a*a+v*v,np.log(e/q**2)-1)
    return coupling**2*m.f*(term(1)+term(-1)-2*term(0))/(32*pi**2)


def b_channel(m,fit,coupling):
    """D-flat competitor for the alternative B Hu.Hd, with X frozen."""
    # A=i a, B=i b, Hu0=r, Hd0=i r. The soft b term vanishes.
    a = sqrt(2/m.h)
    x = -m.landmarks["false_r"]
    b = -m.h*x*a/m.m
    r2 = m.m*a/coupling
    soft = sum(fit["soft_masses_squared_TeV2"][5:7])*1.e6/m.f
    mu = fit["mu_TeV"]*1000/m.scale
    cost = r2*(soft+2*mu**2+2*(coupling*b)**2)
    return dict(A_imag_GeV=a*m.scale,B_imag_GeV=b*m.scale,H_GeV=sqrt(r2)*m.scale,
                cost_over_f2=cost,relative_to_origin_over_f2=cost-1)


def thermal_source(m,mu,coupling,t=.85):
    """One-loop Higgs trace at fixed X in the relativistic limit."""
    # Four chiral components each give T² |mu+lambda A|²/8.
    temp = t*m.scale
    source = .5*temp**2*mu*coupling
    return dict(t=t,source_GeV3=source,thermal_mass_squared_GeV2=.5*(temp*coupling)**2,
                real_shift_bound_GeV=abs(source)/((m.m**2-m.h)*m.f))


def matching_stress(m,fit,coupling):
    """A separate allowed superpotential source t_B B and flat-mode overlap."""
    wall = fit["M_GeV"]
    length = 4*pi/(sqrt(3)*30*wall)
    volume = sqrt(3)*length**2/6
    # Two canonically normalized bulk fields in a local P A H+ H- operator.
    cutoff = 30*wall
    coefficient = coupling*volume*cutoff**3/wall
    shift = coupling*wall**2/(m.m*m.scale)
    return dict(flat_overlap_coefficient_at_30M=coefficient,
                B_linear_test_GeV2=coupling*wall**2,
                A_translation_GeV=shift,induced_mu_shift_abs_GeV=coupling*shift,
                induced_XA_abs_GeV=m.h*shift,induced_f_shift_over_f=m.h*shift**2/(2*m.f))
