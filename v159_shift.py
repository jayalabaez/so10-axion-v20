"""V159. A flavor constraint invisible to the tree Kähler current on its real solution."""

import mpmath as mp

from v146_supergravity import TUNE, X, derivatives
from v158_vacuum import DIM, Model
from v158_spectrum import transverse
from v157_currents import Extended


ZERO = (0,0,0,0)


def point():
    """Use V158's background engine with its four flavons absent at the origin."""
    model = Model()
    model.u = model.t = mp.mpf(0)
    m = model.m
    old = model.y+[m.fixed]
    y = model.y+[mp.mpf(0)]*6
    base = model.energy(y,ZERO,probe=True)
    r,b = m.logs(old)[0]
    a = m.lengths[0]*derivatives(m.terms,old)[1][0]
    units = m.f/m.planck
    return model,y,dict(r=r,b=b,A=units*a,R=-units**2*base.g[DIM+1+TUNE],
                        S=units*base.g[DIM]/2,baseline_GeV4=base.v*m.f**2)


def base_modes(model,y):
    """Keep the old 17 coordinates and the two A,B fields only."""
    modes = transverse(model,y,ZERO)
    ids = list(range(TUNE))+[DIM-2,DIM-1]
    def select(matrix):
        return mp.matrix([[matrix[i,j] for j in ids] for i in ids])
    frame = mp.inverse(mp.cholesky(select(model.metric(y,ZERO))))
    for axis in (1,mp.j):
        g,h = model.energy(y,ZERO,axis).blocks(DIM)
        if max(map(abs,g))>mp.mpf("1e-48"):
            raise ArithmeticError("background moved")
        physical = frame*select(h)*frame.T*(model.m.f/model.m.planck)**2/2
        modes.extend(mp.eigsy(physical,eigvals_only=True))
    if len(modes)!=68 or min(modes)<=0:
        raise ArithmeticError("unstable old background")
    return dict(positive=len(modes),minimum_GeV=mp.sqrt(min(modes)))


def block(p,u,lam,kappa):
    """Quadratic expansion in (C-u,T,D,E). D and E are the two drivers."""
    r,b,A,R,S = (p[k] for k in ("r","b","A","R","S"))
    mat = mp.matrix(4)
    mat[0,2] = mat[2,0] = 2*lam*u
    mat[1,3] = mat[3,1] = kappa*u
    L = mp.diag([1,0,0,0])
    I = mp.eye(4)
    h = mat-A*L
    fermion = r/b*h*h
    scalar = []
    for sign in (1,-1):
        N = h+sign*A*I
        scalar.append(r*(R*(I-sign*L)+sign*S*mat+N*N/b))
    return mat,fermion,scalar


def threshold(p,u,lam,kappa,scale):
    mat,fermi,bosons = block(p,u,lam,kappa)
    f = list(mp.eigsy(fermi,eigvals_only=True))
    s = [z for h in bosons for z in mp.eigsy(h,eigvals_only=True)]
    if min(s+f)<=0:
        raise ValueError("nonpositive light squared mass")
    def trace(func):
        return mp.fsum(map(func,s))-2*mp.fsum(map(func,f))
    st2 = trace(lambda x:x)
    st4 = trace(lambda x:x*x)
    # Independent trace without subtracting two large lists of eigenvalues.
    r,b,A,R,S = (p[k] for k in ("r","b","A","R","S"))
    L = mp.diag([1,0,0,0])
    d = r*(R+A*A/b)
    split = r*((S+2*A/b)*mat-(R+2*A*A/b)*L)
    analytic = 4*d*mp.fsum(fermi[i,i] for i in range(4))+8*d*d+2*mp.fdot(split,split)
    if abs(analytic-st4)>mp.mpf("1e-50") or abs(8*d-st2)>mp.mpf("1e-54"):
        raise ArithmeticError("supertrace mismatch")
    values = []
    for q in [scale/2,scale,2*scale]:
        value = trace(lambda x:x*x*(mp.log(x/q**2)-mp.mpf("1.5")))/(64*mp.pi**2)
        values.append(dict(Q_GeV=q,shift_GeV4=value))
    slope = -st4/(32*mp.pi**2)
    if abs(values[2]["shift_GeV4"]-values[0]["shift_GeV4"]-slope*mp.log(4))>mp.mpf("1e-52"):
        raise ArithmeticError("scale slope mismatch")
    return dict(boson_GeV=sorted(mp.sqrt(x) for x in s),fermion_GeV=sorted(mp.sqrt(x) for x in f),
                supertrace2_GeV2=st2,supertrace4_GeV4=st4,common_GeV2=d,
                slope_GeV4=slope,values=values,positive=len(s))


def dressed(p,xi):
    """Pull the universal current Z(X) through the full matter metric."""
    F,f,x = p["F"],p["f"],p["x"]
    z = 1-xi*(x/F)**2
    zx = -xi*x/F**2
    aux = f+x*p["A"]
    if z<=0:
        raise ValueError("wrong sign matter current")
    return dict(p,Z=z,A=p["A"]-zx*aux/z,
                R=p["R"]+(2*p["A"]*zx*aux+xi*(aux/F)**2)/(p["b"]*z))


def direct(model,y,xi,values,u):
    """Fixed old fields, exact tree change for arbitrary complex C,T,D,E.

    Evaluate the old terms at shifted r, then add the new superpotential
    and invert the full five-by-five matter metric for X and the singlets.
    """
    m = model.m
    F,f = m.planck,m.f
    x = y[X]*mp.sqrt(f)
    c,t,d,e = values
    a,b = model.lam,model.kappa
    W = a*d*(c*c-u*u)+b*e*c*t
    DW = [2*a*d*c+b*e*t,b*e*c,a*(c*c-u*u),b*c*t]
    J = 2*mp.im(c)**2+sum(abs(q)**2 for q in (t,d,e))
    Jp = [mp.conj(c)-c,mp.conj(t),mp.conj(d),mp.conj(e)]
    z = 1-xi*x*x/F**2
    dz = -xi*x/F**2
    old = list(y[:TUNE])+[m.fixed]
    ext = Extended(m,[z*J/F**2,0])
    r,k = ext.logs(old)
    w,grad,_,_ = derivatives(m.terms,old)
    alpha,beta = [m.lengths[i]*grad[i] for i in (0,1)]
    def bulk(q):
        return abs(r[0]*alpha-q)**2+abs(r[1]*beta-q)**2-3*abs(q)**2
    change = (ext.physical(old)-m.physical(old)+mp.exp(k)*(bulk(w+W/(f*F))-bulk(w)))*f*f
    metric = mp.diag([1-xi*J/F**2]+[z]*4)
    for i,j in enumerate(Jp,1):
        metric[i,0] = dz*j
        metric[0,i] = dz*mp.conj(j)
    A = alpha*f/F
    rhs = mp.matrix([f+A*(x+dz*J)]+[q+A*z*j for q,j in zip(DW,Jp)])
    matter = mp.re(mp.fdot(rhs,mp.lu_solve(metric,rhs),conjugate=True))-(f+A*x)**2
    return change+matter/r[1]


def calculate():
    with mp.workdps(92):
        model,y,p = point()
        old = base_modes(model,y)
        u = mp.mpf(10000)
        m = model.m
        p.update(x=m.a*m.planck*y[X],F=m.planck,f=m.f)
        def evaluate(xi):
            q = dressed(p,xi)
            v = threshold(q,u/q["Z"],model.lam,model.kappa,u)
            # Check C=0 away from the broken branch. E=D=0, vary T.
            ray = [dict(T_GeV=t,delta_GeV4=direct(model,y,xi,[0,t,0,0],u))
                   for t in (0,10**8,2*10**8)]
            return dict(xi=xi,A_GeV=q["A"],R_GeV2=q["R"],Z=q["Z"],ray=ray,**v)
        bare,trial = evaluate(0),evaluate(1)
        def common(xi):
            q = dressed(p,xi)
            return q["r"]*(q["R"]+q["A"]**2/q["b"])
        root = mp.findroot(common,(0,1))
        at_zero = evaluate(root)
        flat = threshold(dict(p,A=0,S=0,R=0),u,model.lam,model.kappa,u)
        energy = model.energy(y,ZERO,probe=True)
        derivative = m.f*u**2*(m.a*energy.g[DIM+1+X]+model.y[X]*m.a*energy.g[DIM])
        return dict(background=p,base_modes=old,bare=bare,trial=trial,zero_common=at_zero,
                    rigid=flat,total_positive=old["positive"]+trial["positive"],
                    dV_d_XC2_GeV4=derivative,
                    change_for_loop=abs(trial["values"][1]["shift_GeV4"]/derivative))
