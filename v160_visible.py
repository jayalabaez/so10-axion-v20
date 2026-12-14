"""One-loop test of the same-action neutrino portal at the visible vacuum."""

import mpmath as mp


def real(x):
    return mp.mpf(str(x))


def trace(H):
    return mp.fsum(H[i,i].real for i in range(H.rows))


def inputs(v159,v158,v156,data):
    fit = data["top_stop"]
    s = list(map(real,fit["soft_masses_squared_TeV2"]))
    beta = real(fit["tan_beta"])
    g1,g2 = [8*mp.pi**2/real(v) for v in fit["gauge_actions"][:2]]
    d = (mp.mpf(".6")*g1+g2)*174**2*(1-beta**2)/(4*(1+beta**2))
    L = mp.diag([s[i]*10**6+d for i in (10,10,3)])
    mix = -real(fit["mu_TeV"])*1000/beta
    G = v159["heating"]["portal"]
    vac = v158["vacuum"]
    ratios = [real(vac["eta"]),real(vac["u_GeV"])/real(vac["M_GeV"])]
    parts = [mp.matrix(3),mp.matrix(3)]
    for i in range(3):
        for j in range(3):
            odd = int((i==2)!=(j==2))
            coeff = mp.mpc(real(G["real"][i][j]),real(G["imag"][i][j]))
            parts[odd][i,j] = coeff*ratios[odd]*real(v156["flavor"]["vu_GeV"])
    return L,mix,parts


def spectrum(m,L,R,mix):
    """m has left rows and right columns, in the conjugated-left convention."""
    scalar = mp.matrix(6)
    scalar[:3,:3],scalar[3:,3:] = L+m*m.H,R+m.H*m
    scalar[:3,3:],scalar[3:,:3] = mix*m,mix*m.H
    bosons = list(mp.eighe(scalar,eigvals_only=True))
    fermions = list(mp.eighe(m.H*m,eigvals_only=True))
    if min(bosons+fermions)<0:
        raise ValueError("unstable portal control")
    def supertrace(fn):
        return 2*mp.fsum(map(fn,bosons))-4*mp.fsum(map(fn,fermions))
    def coleman(Q):
        def kernel(t):
            return t*t*(mp.log(t/Q**2)-mp.mpf("1.5")) if t else 0
        return supertrace(kernel)/(64*mp.pi**2)
    return dict(masses=[mp.sqrt(t)*1.e9 for t in fermions],minimum=mp.sqrt(min(bosons)),
                st2=supertrace(lambda x:x),st4=supertrace(lambda x:x*x),
                energy=[coleman(q) for q in (5000,10000,20000)])


def compare(L,parts,right,mix):
    even,odd = parts
    R = mp.eye(3)*right**2
    zero,plus,minus = [spectrum(even+t*odd,L,R,mix) for t in (0,1,-1)]
    diff = [p-z for p,z in zip(plus["energy"],zero["energy"])]
    st4 = plus["st4"]-zero["st4"]
    prediction = 4*(trace(L*odd*odd.H)+trace(R*odd.H*odd)+mix**2*trace(odd.H*odd))
    if (abs(st4-prediction)>mp.mpf("1e-58") or abs(plus["st2"]-zero["st2"])>mp.mpf("1e-65")
            or abs(diff[2]-diff[0]+st4*mp.log(4)/(32*mp.pi**2))>mp.mpf("1e-58")
            or max(abs(p-n) for p,n in zip(plus["energy"],minus["energy"]))>mp.mpf("1e-56")):
        raise ArithmeticError("complex determinant check failed")
    return dict(right_GeV=right,mix_GeV=mix,masses_eV=plus["masses"],
                minimum_scalar_GeV=plus["minimum"],st4_difference_GeV4=st4,
                formula_GeV4=prediction,slope_GeV4=-st4/(32*mp.pi**2),thresholds_GeV4=diff)


def audit(v159,v158,v156,data):
    with mp.workdps(92):
        L,mix,pair = inputs(v159,v158,v156,data)
        norm = trace(pair[1]*pair[1].H)
        ll = [L[i,i] for i in range(3)]
        bound = 4*min(ll)*norm
        cases = [compare(L,pair,r,b) for r,b in [(0,mix),(0,0),(1000,mix)]]
        control = compare(mp.matrix(3),pair,0,0)
        if min(ll)<=0 or min(c["formula_GeV4"] for c in cases)<bound or norm<=0:
            raise ArithmeticError("portal no-go assumptions failed")
        return dict(left_squared_GeV2=ll,odd_norm2_GeV2=norm,lower_bound_GeV4=bound,
                    cases=cases,rigid=control,
                    over_Lambda=abs(cases[0]["thresholds_GeV4"][1])/real(v159["comparison"]["Lambda_reference_GeV4"]))
