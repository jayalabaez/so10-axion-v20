"""Flavor sign, heavy thresholds and tree matching in the trial wall action."""

from collections import Counter
from math import log,pi

import mpmath as mp
import numpy as np
from scipy.integrate import solve_ivp

from v133_chiral_family import FAMILY
from v156_flavor import pmns
from v158_spectrum import RATIO,TREE


# Integer representatives for the parity, scalar normal weight, auxiliary
# residue. D and E here are singlet drivers, not Standard Model multiplets.
TAGS = dict(A=(1,0,0),B=(-1,2,0),C=(1,0,-1),T=(0,0,-1),D=(0,2,2),
            E=(-1,2,2),X=(0,2,0),P=(0,2,0),Nwall=(0,-2,0),eta=(0,0,-1),
            rho=(0,0,-2),Y=(-1,0,1),Z=(1,2,-1),Hd=(0,0,0),Hu=(0,0,0),
            Ee=(-1,1,0),Lt=(0,1,0),Le=(1,1,0),Nc=(0,1,1),R=(0,1,0),Rb=(0,1,0))


def selection():
    def charge(word):
        p,w,z = map(sum,zip(*(TAGS[k] for k in word.split())))
        return [p%2,w,z%6]
    allow = ("X","X A A","A B","A Ee Lt Hd","D C C","D T T","D rho","E C T",
             "E C eta","Y Z","Y X C","Y P C","Lt Hu R","R Rb","Rb T Nc",
             "T Lt Hu Nc","C Le Hu Nc","eta Lt Hu Nc","X C C rho rho",
             "B C eta rho rho","X A C eta rho rho","Nwall B D C T","P A A")
    block = ("B","X A","P A Hu Hd","B Hu Hd","X C C","B C","B C eta",
             "X A C eta","Ee Lt Hd","Lt Hu Nc","Le Hu Nc")
    ok = {w:charge(w) for w in allow}
    no = {w:charge(w) for w in block}
    if any(q!=[0,2,0] for q in ok.values()) or any(q==[0,2,0] for q in no.values()):
        raise ArithmeticError("operator selection failed")
    tr = Counter()
    def add(p,r,k,count):
        for key,v in dict(F=p,F3=p**3,F2r=p*p*r,Fr2=p*r*r,F2k=p*p*k,Fk2=p*k*k,
                          Fkr=p*k*r,r=r,r3=r**3).items():
            tr[key] += count*v
    for sign in (1,-1,0):
        for name,spin,color,k,mult in FAMILY:
            p = dict(Psi_l=sign,E=-sign,N=-sign).get(name,0)
            add(p,0,k,spin*abs(color)*mult)
            if spin==4:
                tr["spin_squared_F"] += p*abs(color)*mult
            if abs(color)==3:
                tr["color_squared_F"] += p*spin*mult
        for p in (sign,-sign):  # heavy R pair
            add(p,0,0,1)
    for k in "A B C T D E Y Z".split():
        p,w,_ = TAGS[k]
        add(p,w-1,0,1)
    if any(tr.values()):
        raise ArithmeticError("perturbative lift check failed")
    # These are numerical mixed-charge probes, not an anomaly classifier.
    probe = sum(TAGS[k][2]*(TAGS[k][1]-1)**2 for k in "C T D E Y Z".split())
    return dict(tags=TAGS,allowed=ok,blocked=no,integer_traces=dict(tr),
                spurion_normal_squared=probe)


def running(v):
    # W=lambda D(C²+T²)+kappa E C T. Dimensionful terms drop out.
    def rhs(_,x):
        a,b = x
        return np.array([a*(12*a*a+2*b*b),b*(8*a*a+3*b*b)])/(16*pi**2)
    low = [float(v["lam"]),float(v["kappa"])]
    out = solve_ivp(rhs,(0,log(float(v["M_GeV"]/v["u_GeV"]))),low,
                    method="DOP853",rtol=2.e-12,atol=1.e-14)
    if not out.success or max(out.y[:,-1])>1:
        raise ValueError("large self-coupling in isolated running")
    return dict(low=low,high=out.y[:,-1],factor=out.t[-1])


def neutrinos(v,v156):
    """Integrate out R and Rbar. Correct the N kinetic term analytically."""
    target = v156["flavor"]
    norm = np.array(target["masses_eV"])*1.e-9/target["vu_GeV"]
    U = pmns()
    scale = float(v["M_GeV"])
    c,t = [float(v["central"]["vevs_GeV"][key]) for key in ("C","T")]
    odd = np.not_equal.outer([1,1,0],[1,1,0])
    factors = np.where(odd,c,t)/scale
    # The exact right normalization correction is O(10^-25). Keep the
    # analytic expression and report its magnitude without subtraction.
    q = norm**2
    inverse = 1/np.sqrt(1-q)
    g = -U.conj()*(norm*inverse)[None,:]/factors
    mixing = g*factors
    norm2 = mixing.conj().T@mixing
    if np.max(abs(norm2-np.diag(q/(1-q))))>1.e-38:
        raise ArithmeticError("wrong singlet normalization")
    full = -mixing*np.sqrt(1-q)[None,:]*target["vu_GeV"]*1.e9
    left,masses,_ = np.linalg.svd(full)
    matrix = left[:,::-1].conj()
    err = np.max(abs(abs(matrix)-abs(U)))
    j = (matrix[0,0]*matrix[1,1]*matrix[0,1].conj()*matrix[1,0].conj()).imag
    if err>1.e-12 or abs(j-target["jarlskog"])>1.e-11:
        raise ArithmeticError("neutrino reconstruction changed")
    return dict(magnitudes=[np.max(abs(g[~odd])),np.max(abs(g[odd]))],
                real=g.real,imag=g.imag,kinetic_change=np.max(abs(norm2)),
                masses_eV=masses[::-1],mixing_error=err,jarlskog=j,
                minimum_C_for_unit_coeff_GeV=abs(c)*np.max(abs(g[odd])))


def heavy(v,v157):
    """The same coupling which changes d_C shifts the local vacuum matching."""
    with mp.workdps(92):
        M,f = v["M_GeV"],v["f_GeV2"]
        light_limit = max(row["second_pair_ceiling_GeV"] for row in v157["wall"]["placements"])
        pair_mass = 2*mp.sqrt(f)
        rows = []
        for ratio in (mp.mpf(str(RATIO)),mp.mpf(1)):
            H = ratio*M
            lam = ratio*mp.mpf(str(TREE))
            q = (lam*v["X_GeV"]/H)**2
            def block(q):
                mass = H**2*(1+q)
                light = lam*f/mp.sqrt(1+q)
                heavy = light*mp.sqrt(q)
                # R and I have the same three eigenvalues. Only the two
                # heavy ones enter matching. Light fields have their own loop.
                ev = mp.eigsy(mp.matrix([[mass,heavy,light],[heavy,mass,0],[light,0,0]]),
                              eigvals_only=True)
                def term(t):
                    return t*t*(mp.log(t/H**2)-mp.mpf("1.5"))
                return (term(ev[1])+term(ev[2])-2*term(mass))/(32*mp.pi**2)
            raw,shifted = block(0),block(q)
            c = lam**2/(16*mp.pi**2)
            retained = c*f**2*(mp.log1p(q)+q/(1+q))
            # Independent checks of the leading F² matching coefficients.
            if abs(raw/(-c*f**2)-1)>mp.mpf("1e-19") or abs((shifted-raw)/retained-1)>mp.mpf("1e-18"):
                raise ArithmeticError("heavy-mode expansion failed")
            rows.append(dict(mass_GeV=H,lambda_Y=lam,delta_d_C=(lam/ratio)**2,
                expansion=lam*f/H**2,q=q,raw_GeV4=raw,Z_correction=c,
                higher_F_at_zero_GeV4=raw+c*f**2,retained_GeV4=retained,
                exact_difference_GeV4=shifted-raw,retained_over_bath=retained/v["radiation_GeV4"]))
        return dict(v155_max_vev_GeV=light_limit,pair_mass_GeV=pair_mass,
                    old_max_h_if_unit=2*light_limit/pair_mass,
                    old_product_for_h=mp.mpf(".3")*pair_mass/light_limit,rows=rows)
