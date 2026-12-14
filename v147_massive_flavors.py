"""Massive SQCD, singlet exchange and a no-scale control for V147."""

import mpmath as mp

from v146_supergravity import CHARGES, POWERS, P, D2, TUNE, X, real
from v147_wall_geometry import WallModel, evaluate, longitudinal


def quadratic(m,y,i,baryon,mixing):
    """Holomorphic quadratic coefficient and gradient in W/(f M_P).

    mixing is the supersymmetric mass coupling to a driver partner in
    units of v3. Only the SU(3) baryon pair receives that coupling.
    """
    n = i+2
    d = D2+i
    power = n-1 if baryon else 1
    insertion = m.v[1]/m.M if baryon and i==1 else 1
    source,first,second,third = m.driver(y,i)
    rho = m.rho(y,i)
    value = -mp.sqrt(n)*m.c[i]*rho**power*insertion**2/source
    grad = [mp.mpf(0)]*len(y)
    grad[d] = -value*first/source
    for p,q in enumerate(CHARGES[i]):
        grad[p] = value*power*q/n
    for p,q in POWERS[i].items():
        grad[p] = value*power*q/(n*y[p])
    if not baryon or n==2:
        # A unit traceless displacement in the canonical matrix produces
        # a second-order trace shift as well as the linear factor f'(Y).
        trace_w = mp.sqrt(n)*m.c[i]*(rho-1)
        grad = [g*first**2 for g in grad]
        grad[d] += 2*value*first*second+trace_w*third
        for p,q in enumerate(CHARGES[i]):
            grad[p] += m.c[i]*rho*q*second/mp.sqrt(n)
        for p,q in POWERS[i].items():
            grad[p] += m.c[i]*rho*q*second/(mp.sqrt(n)*y[p])
        value = value*first**2+trace_w*second
    induced = mp.mpf(0)
    if baryon and i==1:
        mu = real(mixing)*m.v[1]
        shift = -mu**2*m.planck/(m.f*m.M*y[P[0]])
        value += shift
        grad[P[0]] -= shift/y[P[0]]
        induced = (mu/(m.M*y[P[0]]))**2
    return value,grad,induced


def transverse(m,y,state,i,baryon,mixing,sign,no_scale=False):
    """One canonically normalized squared mass, real or imaginary.

    Pull the metric back along the heavy partner equation H=-mu D/(M P0).
    The term h=|mu/(M P0)|² depends on the background field P0.
    """
    mass,grad,h = quadratic(m,y,i,baryon,mixing)
    j = m.site
    z = 1+h
    u = state["logs"][j]
    a = state["a"][j]
    scale = mp.exp(state["k"])*(m.f/m.planck)**2
    # For the no-scale trial all base F terms vanish and the -3 cancels.
    if no_scale:
        return scale*(u*(mass+sign*z*a)/z)**2
    p = P[0]
    fp = state["af"][p]
    mixed = mp.fdot(state["af"],grad)+(state["contraction"]-3*state["w"])*mass
    common = -z*(2*a*state["residual"][j]+state["scalar"])
    connection = (2*sign*fp*h*mass/(z*y[p])-h*fp**2/(z*y[p]**2*u))
    coeff = common+sign*mixed+u*(mass+sign*z*a)**2/z+connection
    return scale*u*coeff/z


def spectrum(m,y,state,mixing,no_scale=False):
    blocks = {}
    for sign,label in ((1,"real"),(-1,"imag")):
        if no_scale:
            # At D_base W=0 the Hessian consists only of residual squares.
            s = state if sign==1 else evaluate(m,y,sign)
            keep = [i for i in range(TUNE) if i!=X]
            jac = mp.matrix([[s["jac"][i,j] for j in keep] for i in keep])
            e = m.frame(y)
            frame = mp.matrix([[e[i,j] for j in keep] for i in keep])
            mat = jac*frame
            mat = (mp.exp(s["k"])*(m.f/m.planck)**2*mat.T
                   *mp.diag([s["wt"][i] for i in keep])*mat)
        else:
            mat = longitudinal(m,y,state,sign)
        blocks["coupled_"+label] = (1,list(mp.eigsy(mat,eigvals_only=True)))
        for i in range(2):
            for baryon in (False,True):
                name = ("baryon" if baryon else "traceless")+str(i+2)+"_"+label
                mass2 = transverse(m,y,state,i,baryon,mixing,sign,no_scale)
                blocks[name] = (2 if baryon else (i+2)**2-1,[mass2])
    return blocks


def eigenvalues(blocks):
    return [v for count,values in blocks.values() for v in values for _ in range(count)]


def inertia(values):
    return [sum(v>0 for v in values),sum(v==0 for v in values),sum(v<0 for v in values)]


def hierarchy(m,y,s):
    """Evaluate supersymmetric decoupling and breaking scales separately."""
    rows = []
    factor = mp.exp(s["k"]/2)
    for i in range(2):
        n = i+2
        source,first,_,_ = m.driver(y,i)
        mass = abs(source)*m.planck/mp.sqrt(n)
        strength = m.v[i]*mp.sqrt(abs(m.rho(y,i)))
        confinement = (strength**2*mass)**(mp.mpf(1)/3)
        split = factor*m.f*abs(first*s["af"][D2+i])/mp.sqrt(n)
        rows.append(dict(n=n,quark_GeV=mass,strong_GeV=strength,YM_GeV=confinement,
                         quark_over_M=mass/m.M,quark_over_strong=mass/strength,
                         quark_over_YM=mass/confinement,auxiliary_over_quark_squared=split/mass**2,
                         gravitino_over_YM=factor*abs(s["w"])*m.f/(m.planck*confinement),
                         inverse_alpha_one_loop=n*mp.log(mass/strength)/mp.pi))
    return rows


class NoScaleBase(WallModel):
    """At neutral U=0, remove fX and loops. The extra no-scale factor is separate."""

    def build_terms(self):
        return [term for term in super().build_terms() if X not in term[1]]

    def loop(self,x,n):
        return mp.mpf(0)


def no_scale_base(solution):
    """Solve D_base W=0, with c setting the breaking scale only."""
    m = NoScaleBase(solution)
    y = m.start()
    y[X] = mp.mpf(0)
    keep = [i for i in range(TUNE) if i!=X]
    for _ in range(12):
        s = evaluate(m,y)
        # At U=0 use R=0, independent of the -3 term of evaluate().
        r = [s["residual"][i] if i<2 else s["af"][i]/s["wt"][i] for i in keep]
        if max(map(abs,r))<mp.mpf("1e-55"):
            return m,y,s
        mat = mp.matrix([[s["jac"][i,j] for j in keep] for i in keep])
        for i,dx in zip(keep,mp.lu_solve(mat,mp.matrix(r)),strict=True):
            y[i] -= dx
    raise ValueError("base F-flatness failed")
