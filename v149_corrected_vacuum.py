"""Static response to the finite two-loop gauge-mediated KK diagram."""

import mpmath as mp

from v145_messenger_matching import messenger_data
from v146_supergravity import N, SIZE, TUNE, X, real
from v147_wall_geometry import evaluate as old_evaluate
from v147_massive_flavors import transverse
from v148_fixed_vacuum import (Model, freeze, log_derivatives, longitudinal, response)
from v149_hexagonal_sum import winding


class Corrected(Model):
    def __init__(self,inputs,strength=1,wall=None,kinetic=0):
        # Use p=1 to find the zero of the continuous wall coefficient,
        # p=0 in a specified momentum eigenstate. Bulk momentum is zero
        # unless the continuous two-volume comparison explicitly sets it.
        super().__init__(inputs,p=1 if wall is None else 0,
                         extra=() if wall is None else [(1,wall)])
        n = messenger_data(inputs["fit"]["counts"])[0]
        self.index = sum(real(v)*d for v,d in zip(n,(1,3,8),strict=True))
        self.length = 4*mp.pi/(mp.sqrt(3)*30*self.M)
        self.prefactor = -real(strength)*self.index*self.k**2/(16*mp.pi**2)
        self.kinetic = real(kinetic)

    def parts(self,y,logs):
        r,b = logs
        n = y[N[0]]
        mass = abs(self.bare+self.k*n*y[X])
        action = 48+mp.re(y[0]-2*y[1])+self.kinetic
        if action<=0 or mass**2<=self.k*abs(n):
            raise ValueError("invalid gauge coupling or messenger branch")
        return self.prefactor*r**3*abs(n)**2/(b*action),r*self.length*mp.sqrt(self.f)*mass

    def physical(self,y,lam=0):
        logs,k = self.logs(y)
        coeff,t = self.parts(y,logs)
        return super().physical(y,lam)+mp.exp(k)*coeff*winding(t)


def evaluate(m,y,sign=1):
    """Add D=A J(t) to exp(-k)V/f² with independent CP derivatives."""
    s = old_evaluate(m,y,sign)
    a,t = m.parts(y,s["logs"])
    j,dj,d2j = [winding(t,d) for d in range(3)]
    x,n = y[X],y[N[0]]
    r,b = s["logs"]
    dr,db,dn,dm,ds = [mp.matrix(SIZE,1) for _ in range(5)]
    d2m,d2n = mp.matrix(SIZE),mp.matrix(SIZE)
    if sign==1:
        dr[0],db[1] = 2/m.lengths[0],2/m.lengths[1]
        for p in range(2,TUNE):
            dr[p] = -2*m.weights[p]*y[p]
        dn[N[0]] = 2/n
        ds[0],ds[1] = 1,-2
    d2n[N[0],N[0]] = -2*sign/n**2
    fac = m.k/(m.bare+m.k*x*n)
    dm[X],dm[N[0]] = n*fac,x*fac
    d2m[X,N[0]] = d2m[N[0],X] = fac
    d2m = sign*(d2m-dm*dm.T)
    if sign<0:
        dm *= 0
    action = 48+y[0]-2*y[1]+m.kinetic
    dr,db,ds = dr/r,db/b,ds/action
    d2r = -2*mp.diag(m.weights)/r-dr*dr.T
    da = 3*dr-db+dn-ds
    d2a = 3*d2r+db*db.T+d2n+ds*ds.T
    dt,d2t = dr+dm,d2r+d2m
    s["u"] += a*j
    s["du"] += a*(j*da+dj*dt)
    s["curv"] += a*(j*(d2a+da*da.T)+dj*(d2t+da*dt.T+dt*da.T)+d2j*dt*dt.T)
    # Only r changes with a zero-background transverse fluctuation.
    # V147 multiplies its derivative by the full partner pullback metric.
    s["scalar"] += a*(3*j+dj)/r
    s["winding"] = a*j
    return s


def solve(m,dual=False,initial=None,digits=48):
    """Fixed c, with optional continuous equal-volume constraints."""
    if dual and (m.p!=1 or m.extra):
        raise ValueError("dual solve requires an unfixed wall")
    y = m.initial() if initial is None else list(initial)
    if y[TUNE]!=m.fixed:
        raise ValueError("cannot retune the superpotential")
    h = mp.mpf(0)
    for _ in range(22):
        s = evaluate(m,y)
        if dual:
            g,d2 = log_derivatives(m,y,s,1)
            mat = mp.matrix(TUNE+1)
            mat[:TUNE,:TUNE] = s["curv"][:TUNE,:TUNE]+h*d2
            mat[:TUNE,TUNE],mat[TUNE,:TUNE] = g,g.T
            rhs = mp.matrix(TUNE+1,1)
            rhs[:TUNE,0] = s["du"][:TUNE,0]+h*g
            rhs[TUNE] = s["k"]
        else:
            data = response(m,y,s)
            mat,rhs = data["hessian"]/data["volume"],data["grad"]
        if max(map(abs,rhs))<mp.power(10,-digits):
            if dual:
                model,w,b = freeze(m,s,h)
                return model,y,s,response(model,y,s),w,b
            wall = -data["value"] if m.p==1 else m.extra[0][1]
            return m,y,s,data,wall,mp.mpf(0)
        step = mp.lu_solve(mat,rhs)
        for i in range(TUNE):
            y[i] -= step[i]
        if dual:
            h -= step[TUNE]
    raise ValueError("corrected solve failed")


def spectrum(m,y,s,data):
    blocks = {}
    for sign,label in ((1,"real"),(-1,"imag")):
        cp = data if sign==1 else response(m,y,evaluate(m,y,sign),sign)
        matrix = longitudinal(m,y,cp)
        blocks["coupled_"+label] = (1,list(mp.eigsy(matrix,eigvals_only=True)))
        for i in range(2):
            for baryon in (False,True):
                name = ("baryon" if baryon else "traceless")+str(i+2)+"_"+label
                msq = transverse(m,y,s,i,baryon,1,sign)+cp["transverse_shift"]
                blocks[name] = (2 if baryon else (i+2)**2-1,[msq])
    return blocks
