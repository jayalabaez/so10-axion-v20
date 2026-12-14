"""V148. Fixed-superpotential extrema in a specified volume frame."""

from copy import copy

import mpmath as mp

from v146_supergravity import N, TUNE, X, derivatives, real
from v147_wall_geometry import WallModel, QuarkThreshold, evaluate
from v147_massive_flavors import transverse


class Model(QuarkThreshold):
    """Keep the full frozen V145 Coleman-Weinberg term by default."""

    def __init__(self,solution,c="0.5",p="1",extra=(),log_scale=0,subtract=False):
        self.fixed = real(c)
        self.p = real(p)
        self.extra = [(real(q),real(d)) for q,d in extra]
        self.log_scale = real(log_scale)
        super().__init__(solution)
        if not subtract:
            self.cw0 = mp.mpf(0)
        self.solution = solution

    def loop(self,x,n):
        # Exact variation of log Q at fixed couplings for the retained split
        # spectra. This is a scheme sensitivity, not a physical RG evolution.
        slope = -(self.h**2+self.nmess*self.k**2*abs(n)**2)/(16*mp.pi**2)
        return super().loop(x,n)+self.log_scale*slope

    def initial(self):
        """Heavy F relaxation at fixed c, before the local quark coordinate map."""
        bare = WallModel(self.solution)
        y = bare.start()
        y[TUNE] = self.fixed
        keep = [i for i in range(TUNE) if i!=X]
        for _ in range(5):
            w,d,h,_ = derivatives(bare.terms,y)
            _,dk,g,_ = bare.geometry(y)
            rhs = mp.matrix([d[i]+dk[i]*w for i in keep])
            jac = mp.matrix([[h[i,j]+dk[i]*d[j]+(g[i]*w*(2 if i<2 else 1) if i==j else 0)
                              for j in keep] for i in keep])
            for i,step in zip(keep,mp.lu_solve(jac,rhs),strict=True):
                y[i] -= step
        return self.from_tree(y)

    def physical(self,y,lam=0):
        """Complex potential including the volume counterterm, divided by f²."""
        _,k = self.logs(y)
        return (self.energy(y)+lam*mp.exp(self.p*k)
                +sum(d*mp.exp(q*k) for q,d in self.extra))


def log_derivatives(m,y,s,sign):
    """First and second real-coordinate derivatives of k at a CP-real point."""
    if sign not in (-1,1):
        raise ValueError("use a real or imaginary block")
    g = mp.matrix(TUNE,1)
    h = mp.matrix(TUNE)
    for i,r in enumerate(s["logs"]):
        v = mp.matrix(TUNE,1)
        if sign==1:
            v[i] = 2/m.lengths[i]
            if i==m.site:
                for a in range(2,TUNE):
                    v[a] = -2*m.weights[a]*y[a]
        g -= v/r
        h += v*v.T/r**2
        if i==m.site:
            h += 2*mp.diag(m.weights[:TUNE])/r
    return g,h


def response(m,y,s,sign=1):
    """Return H=V/(f² B), its gradient and B times its Hessian.

    At H'=0 and lam=-H the latter is the physical local Hessian at fixed
    lam. The parameter c is never differentiated as a dynamical field.
    """
    g,h = log_derivatives(m,y,s,sign)
    k,u = s["k"],s["u"]
    du = s["du"][:TUNE,:] if sign==1 else mp.matrix(TUNE,1)
    a = 1-m.p
    z = mp.exp(a*k)
    value = z*u
    curv = z*(s["curv"][:TUNE,:TUNE]+a*(g*du.T+du*g.T))
    # The last two terms are derivatives with respect to k alone.
    first,second = a*value,a*a*value
    for q,d in m.extra:
        term = d*mp.exp((q-m.p)*k)
        value += term
        first += (q-m.p)*term
        second += (q-m.p)**2*term
    volume = mp.exp(m.p*k)
    curv += first*h+second*g*g.T
    return dict(value=value,grad=z*du+first*g,hessian=volume*curv,
                volume=volume,transverse_shift=volume*first*(m.f/m.planck)**2)


def solve(m,initial=None,digits=46):
    """Never impose U=0 or move c. Solve only the 17 field equations."""
    y = m.initial() if initial is None else list(initial)
    if y[TUNE]!=m.fixed:
        raise ValueError("the stationary solve cannot refit c")
    for iteration in range(22):
        s = evaluate(m,y)
        data = response(m,y,s)
        error = max(map(abs,data["grad"]))
        if error<mp.power(10,-digits):
            return y,s,data,iteration,error
        delta = mp.lu_solve(data["hessian"],data["grad"]*data["volume"])
        for i in range(TUNE):
            y[i] -= delta[i]
    raise ValueError("fixed-c stationary solve did not converge")


def dual_solve(m,ratio=1,digits=46):
    """Two independent volume terms. The normalized flux ratio fixes A0/A.

    h denotes the derivative of the extra potential divided by the wall
    weight, with respect to k. It is an unknown in the bordered system.
    """
    if m.p!=1 or m.extra or real(ratio)<=0:
        raise ValueError("use a bare wall model and a positive volume ratio")
    target = 2*mp.log(real(ratio))
    y = m.initial()
    h = mp.mpf(0)
    for iteration in range(22):
        s = evaluate(m,y)
        g,d2 = log_derivatives(m,y,s,1)
        mat = mp.matrix(TUNE+1)
        mat[:TUNE,:TUNE] = s["curv"][:TUNE,:TUNE]+h*d2
        mat[:TUNE,TUNE] = g
        mat[TUNE,:TUNE] = g.T
        rhs = mp.matrix(TUNE+1,1)
        rhs[:TUNE,0] = s["du"][:TUNE,0]+h*g
        rhs[TUNE] = s["k"]-target
        error = max(map(abs,rhs))
        if error<mp.power(10,-digits):
            return y,s,h,iteration,error
        step = mp.lu_solve(mat,rhs)
        for i in range(TUNE):
            y[i] -= step[i]
        h -= step[TUNE]
    raise ValueError("failed the volume-constrained field solve")


def freeze(m,s,h,amplitude=0,power=2):
    """Hold both global coefficients fixed for the local wave spectrum."""
    if m.p!=1 or m.extra:
        raise ValueError("volume terms must be included exactly once")
    z = mp.exp(s["k"])
    d,q = real(amplitude),real(power)
    v = d*z**(q-1)
    bulk = 2*((q-1)*v-h)*mp.sqrt(z)
    wall = -s["u"]+2*h-(2*q-1)*v
    frozen = copy(m)
    frozen.extra = [(mp.mpf(".5"),bulk),(q,d)]
    return frozen,wall,bulk


def longitudinal(m,y,data):
    frame = m.frame(y)
    return (m.f/m.planck)**2/2*frame.T*data["hessian"]*frame


def spectrum(m,y,s,data,mixing=1):
    blocks = {}
    for sign,label in ((1,"real"),(-1,"imag")):
        block = data if sign==1 else response(m,y,evaluate(m,y,sign),sign)
        mat = longitudinal(m,y,block)
        blocks["coupled_"+label] = (1,list(mp.eigsy(mat,eigvals_only=True)))
        for i in range(2):
            for baryon in (False,True):
                name = ("baryon" if baryon else "traceless")+str(i+2)+"_"+label
                # The previous function differentiates U, including the partner
                # metric. Canonical normalization cancels k_tt / (2 g_tt).
                msq = transverse(m,y,s,i,baryon,mixing,sign)+block["transverse_shift"]
                blocks[name] = (2 if baryon else (i+2)**2-1,[msq])
    return blocks
