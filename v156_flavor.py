"""V156. Break the V155 sign with a second, approximate neutrino selection rule."""

from collections import Counter
from math import pi, sqrt

import numpy as np


# Normal ordering, NuFIT 6.0 IC19 without the Super-K atmospheric sample.
S2 = [.307,.02195,.561]  # 12,13,23
DELTA = 177*pi/180
DM = [7.49e-5,2.534e-3]
ETA = 3.e-13
U = 1.e7
# F charge, scalar normal weight, auxiliary sign exponent.
EXTRA = {"C+":(1,0,1),"C-":(-1,0,1),"Dc":(0,2,0),"J":(-2,2,0),
         "K":(2,0,0),"Z+":(1,2,0),"Z-":(-1,2,0),"O":(0,0,0)}


def charges():
    traces = Counter()
    for f,w,_ in EXTRA.values():
        r = w-1
        for name,val in (("F",f),("F3",f**3),("F2_normal",f*f*r),
                         ("normal2_F",r*r*f),("normal",r),("normal3",r**3)):
            traces[name] += val
    labels = dict(EXTRA)
    labels.update({"S+":(2,0,0),"S-":(-2,0,0),"X":(0,2,0),"A":(1,0,0),
                   "B":(-1,2,0),"P":(0,2,0),"Nwall":(0,-2,0),"eta":(0,0,1)})
    def total(names):
        f,w,b = np.sum([labels[q] for q in names.split()],axis=0)
        return [int(f),int(w),int(b%2)]
    terms = {k:total(k) for k in ("Dc C+ C-","Dc","J C+ C+","J S+","P S- S- K K",
                                  "Nwall Z+ Z-","P O O","eta C+ B","eta C- X A","eta P C- A")}
    if any(traces.values()) or any(v!=[0,2,0] for v in terms.values()):
        raise ArithmeticError("continuous anomalies or operator charges changed")
    # The product of the old flavor sign and the auxiliary sign is
    # unbroken by all listed VEVs other than the explicit spurion eta.
    return dict(traces=dict(traces),charges=EXTRA,terms=terms,
                no_eta={t:total(t) for t in ("C+ B","C- X A","P C- A")})


def pmns(sines=S2,delta=DELTA):
    a,b,c = np.sqrt(sines)
    d,e,f = np.sqrt(1-np.array(sines))
    z = np.exp(1j*delta)
    return np.array([[d*e,a*e,b/z],
                     [-a*f-d*c*b*z,d*f-a*c*b*z,c*e],
                     [a*c-d*f*b*z,-d*c-a*f*b*z,f*e]])


def dirac(data,m1=.001):
    """M rows are left-handed, columns are right-handed neutrino labels."""
    fit = data["top_stop"]
    M = fit["M_GeV"]
    vu = 174/sqrt(1+fit["tan_beta"]**-2)
    masses = np.sqrt(m1*m1+np.r_[0.,DM])
    # In a two-component superpotential it is U^T M, not U^dagger M,
    # that must become diagonal when the singlet basis is held fixed.
    y = pmns().conjugate()*masses[None,:]*1.e-9/vu
    flavor = np.array([1,-1,0])
    diff = flavor[:,None]-flavor[None,:]
    # S insertions are normalized to V_F=M. At most one is needed.
    odd = np.abs(diff)==1
    factors = np.where(odd,U/M,ETA)
    coeff = y/factors
    entries = []
    for (i,j),a in np.ndenumerate(coeff):
        charge = int(diff[i,j])
        dressing = {2:"eta S-",1:"C-",0:"eta",-1:"C+",-2:"eta S+"}[charge]
        entries.append(dict(i=i,j=j,dressing=dressing,real=a.real,imag=a.imag))
    rebuilt = coeff*factors*vu*1.e9
    lm,sv,_ = np.linalg.svd(rebuilt)
    a = lm[:,::-1].conjugate()
    s13 = abs(a[0,2])**2
    recovered = [abs(a[0,1])**2/(1-s13),s13,abs(a[1,2])**2/(1-s13)]
    invariant = (a[0,0]*a[1,1]*a[0,1].conjugate()*a[1,0].conjugate()).imag
    i,j,k = recovered
    pref = sqrt(i*(1-i)*j*k*(1-k))
    sine = invariant/(pref*(1-j))
    cosine = (abs(a[1,0])**2-i*(1-k)-(1-i)*j*k)/(2*pref)
    phase = np.degrees(np.arctan2(sine,cosine))%360
    if not np.allclose(S2,recovered,rtol=1.e-10,atol=1.e-12):
        raise ArithmeticError("failed mixing reconstruction")
    return dict(entries=entries,odd_max_coefficient=np.max(abs(coeff[odd])),
                even_max_coefficient=np.max(abs(coeff[~odd])),masses_eV=sv[::-1],
                sum_eV=sum(sv),sine_squared=recovered,delta_input_degrees=DELTA*180/pi,
                delta_recovered_degrees=phase,jarlskog=invariant,vu_GeV=vu,
                eta=ETA,breaking_GeV=U)
