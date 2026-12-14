"""Independent neutral matter metrics in the V159 first-log current."""

import mpmath as mp

from v146_supergravity import N,TUNE,X,derivatives
from v157_currents import Extended
from v159_shift import point,base_modes


def background():
    model,y,p = point()
    m = model.m
    old = list(y[:TUNE])+[m.fixed]
    _,grad,_,_ = derivatives(m.terms,old)
    F,f,n = m.planck,m.f,y[N[0]]
    x = y[X]*mp.sqrt(f)
    U = f+p["A"]*x
    W = F*f*grad[N[0]]/m.M+p["A"]*n*m.M
    ratio = p["r"]/p["b"]
    p.update(F=F,f=f,x=x,n=n,U=U,W=W,M=m.M,L=(n*U+x*W/m.M)/F,
             d0=p["r"]*p["R"]+ratio*p["A"]**2,rho=ratio*(U/F)**2)
    return model,y,p


def coefficients(p):
    k = p["d0"]/p["rho"]
    shared = p["A"]-k*p["x"]*p["U"]/p["F"]**2
    first = shared/p["L"]
    second = (shared+p["b"]*p["S"])/p["L"]
    return k,first,second


def blocks(p,ell,k,u=10000):
    """Canonical complex fermion mass squared H, even/odd H + D +/- B."""
    r,b = p["r"],p["b"]
    a = mp.diag([p["A"]-l*p["L"]-q*p["x"]*p["U"]/p["F"]**2 for l,q in zip(ell,k,strict=True)])
    d = mp.diag([p["d0"]-q*p["rho"] for q in k])
    mat = mp.matrix(4)
    mat[0,2] = mat[2,0] = mp.mpf(".6")*u
    mat[1,3] = mat[3,1] = mp.mpf(".4")*u
    proj = mp.diag([1,0,0,0])
    h = mat-a*proj
    H = (r/b)*h*h
    B = r*(p["S"]*mat+(a*mat+mat*a)/b)-proj*(d+(r/b)*a*a)
    return H,d,B,a


def series(p,ell,k):
    H,d,B,a = blocks(p,ell,k)
    scalar = [z for sign in (-1,1) for z in mp.eigsy(H+d+sign*B,eigvals_only=True)]
    fermi = list(mp.eigsy(H,eigvals_only=True))
    if min(scalar+fermi)<=0:
        raise ArithmeticError("a light scalar or fermion is not massive")
    def trace(fun):
        return mp.fsum(map(fun,scalar))-2*mp.fsum(map(fun,fermi))
    t2,t4 = trace(lambda x:x),trace(lambda x:x*x)
    exact = 4*mp.fdot(H,d)+2*mp.fdot(d,d)+2*mp.fdot(B,B)
    if abs(exact-t4)>mp.mpf("1e-68"):
        raise ArithmeticError("trace identities disagree")
    shifts = [trace(lambda x:x*x*(mp.log(x/Q**2)-mp.mpf("1.5")))/(64*mp.pi**2)
              for Q in (5000,10000,20000)]
    return dict(A_GeV=[a[i,i] for i in range(4)],d_GeV2=[d[i,i] for i in range(4)],
                B_CD_GeV2=B[0,2],B_TE_GeV2=B[1,3],B_CC_GeV2=B[0,0],
                block_defect_GeV2=max(mp.norm(d+B),mp.norm(d-B)),
                minimum_scalar_GeV=mp.sqrt(min(scalar)),supertrace2_GeV2=t2,
                supertrace4_GeV4=t4,thresholds_GeV4=shifts)


def direct(model,y,p,ell,k,fields,u=10000):
    """Direct off-shell check. Keep both X and the N wall field in the inverse."""
    m,F,x,n = model.m,p["F"],p["x"],p["n"]
    old = list(y[:TUNE])+[m.fixed]
    c,t,d,e = fields
    a,g = model.lam,model.kappa
    W = a*d*(c*c-u*u)+g*e*c*t
    dw = [2*a*d*c+g*e*t,g*e*c,a*(c*c-u*u),g*c*t]
    currents = [2*mp.im(c)**2,abs(t)**2,abs(d)**2,abs(e)**2]
    jp = [mp.conj(c)-c,mp.conj(t),mp.conj(d),mp.conj(e)]
    ext = Extended(m,[sum(currents)/F**2,0])
    r,log = ext.logs(old)
    w,grad,_,_ = derivatives(m.terms,old)
    al,be = [m.lengths[i]*grad[i] for i in (0,1)]
    def bulk(q):
        return abs(r[0]*al-q)**2+abs(r[1]*be-q)**2-3*abs(q)**2
    change = (ext.physical(old)-m.physical(old)+mp.exp(log)*(bulk(w+W/(F*m.f))-bulk(w)))*m.f**2
    G = mp.eye(6)
    rhs = mp.matrix([p["U"],p["W"]]+[w+p["A"]*z for w,z in zip(dw,jp)])
    for i,(l,q) in enumerate(zip(ell,k,strict=True)):
        v = mp.matrix([l*n/F+q*x/F**2,l*x/(F*m.M)])
        for j in range(2):
            rhs[j] += p["A"]*v[j]*currents[i]
            G[j,i+2] = v[j]*mp.conj(jp[i])
            G[i+2,j] = v[j]*jp[i]
            for h in range(2):
                G[j,h] += currents[i]*(v[j]*v[h]+(q/F**2 if h==j==0 else 0))
    matter = mp.re(mp.fdot(rhs,mp.lu_solve(G,rhs),conjugate=True))-p["U"]**2-p["W"]**2
    return change+matter/r[1]


def audit():
    with mp.workdps(104):
        model,y,p = background()
        old = base_modes(model,y)
        k,a,b = coefficients(p)
        ell = [a,a,b,b]
        rows = {}
        for label,slopes,curvature in (
            ("minimal",[0]*4,[0]*4),
            ("weights_half",[mp.mpf(".5")]*2+[-1]*2,[k]*4),
            ("ratio",[a,a,-2*a,-2*a],[k]*4),
            ("matched",ell,[k]*4),
            ("deform_slope",[a,a,b+mp.mpf("1e-6"),b],[k]*4),
            ("deform_metric",ell,[k-mp.mpf("1e-6"),k,k,k])):
            rows[label] = series(p,slopes,curvature)
        if rows["matched"]["block_defect_GeV2"]>mp.mpf("1e-86"):
            raise ArithmeticError("the aligned solution failed")
        # Retain the precision needed to reproduce the special point.
        return dict(background=p,metric=dict(k=mp.nstr(k,90),ell_C_T=mp.nstr(a,90),
                    ell_D_E=mp.nstr(b,90),ratio_break=b+2*a),
                    cases=rows,positive=old["positive"]+8,minimum_GeV=old["minimum_GeV"])
