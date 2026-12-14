"""V147. Two logarithms with a localized matter current in one of them."""

import mpmath as mp

from v146_supergravity import Model, N, X, TUNE, SIZE, D2, derivatives, real
from v146_minkowski import seed


class WallModel(Model):
    """Use the two hidden scales without the V145 extra triplet thresholds."""

    def __init__(self,solution,alpha=0,site=0):
        if site not in (0,1):
            raise ValueError("choose a logarithm for the wall current")
        slopes = alpha if isinstance(alpha,(list,tuple)) else (alpha,alpha)
        if len(slopes)!=2:
            raise ValueError("two slopes required")
        super().__init__(solution,slopes[0],mediator_ratio=None)
        self.slopes = list(map(real,slopes))
        self.site = site
        self.lengths = [2*b for b in self.zref]
        self.weights = [mp.mpf(0)]*2+[mp.mpf(1)]*2+[self.a**2]+[self.wall**2]*12
        self.weights.append(mp.mpf(0))  # last entry is the adjustable coefficient

    def logs(self,y,extra=0):
        r = [1+2*mp.re(y[i])/b for i,b in enumerate(self.lengths)]
        r[self.site] -= (sum(self.weights[i]*abs(y[i])**2 for i in range(2,TUNE))
                         +abs(extra)**2-6*self.wall**2)
        if min(r)<=0:
            raise ValueError("outside the positive logarithmic cone")
        k = -mp.log(r[0]*r[1])+sum(2*self.slopes[i]*mp.re(y[i])/b for i,b in enumerate(self.lengths))
        return r,k

    def frame(self,y):
        """Inverse vielbein on the real branch. E.T g E = I."""
        r,_ = self.logs(y)
        j = self.site
        e = mp.matrix(TUNE)
        for i in range(2):
            e[i,i] = self.lengths[i]*r[i]
        for i in range(2,TUNE):
            e[i,i] = mp.sqrt(r[j]/self.weights[i])
            e[j,i] = self.lengths[j]*self.weights[i]*y[i]*e[i,i]
        return e

    def driver(self,y,i):
        """Return the holomorphic quark source and its first three derivatives."""
        return y[D2+i],mp.mpf(1),mp.mpf(0),mp.mpf(0)

    def energy(self,y,extra=0,correction=None):
        """Complex-field potential / f², optionally with one transverse driver."""
        r,k = self.logs(y,extra)
        w,d,_,_ = derivatives(self.terms,y)
        dt = 0
        if correction is not None:
            delta,dd,dt = correction(self,y,extra)
            w += delta
            for i,value in dd.items():
                d[i] += value
        a = [b*d[i]+self.slopes[i]*w for i,b in enumerate(self.lengths)]
        total = sum(abs(a[i]*r[i]-w)**2 for i in range(2))-3*abs(w)**2
        j = self.site
        matter = abs(dt+mp.conj(extra)*a[j])**2
        for i in range(2,TUNE):
            g = self.weights[i]
            matter += abs(d[i]+g*mp.conj(y[i])*a[j])**2/g
        return mp.exp(k)*(total+r[j]*(matter+self.loop(y[X],y[N[0]])-self.cw0))


class QuarkThreshold(WallModel):
    """Local completion of the one-loop quark logarithm around diagonal D.

    Inverse of Y = |D|_signed (|D|_signed / L)^(-a)/(1-a) with
    |D|_signed = sign_at_background * D holomorphic on this chart.
    The chosen higher powers of a are not a two-loop prediction.
    """

    def build_terms(self):
        self.exponents = []
        self.prefactors = []
        terms = super().build_terms()
        for i,orientation in enumerate((1,-1)):
            n = i+2
            a = n/(16*mp.pi**2)
            length = mp.sqrt(n)*self.wall
            exponent = 1/(1-a)
            coeff = orientation*length*((1-a)/length)**exponent
            self.exponents.append(exponent)
            self.prefactors.append(coeff)
            terms = [(v*coeff,{**p,D2+i:exponent},e) if D2+i in p else (v,p,e)
                     for v,p,e in terms]
        return terms

    def driver(self,y,i):
        x = y[D2+i]
        p = self.exponents[i]
        v = self.prefactors[i]*x**p
        return v,p*v/x,p*(p-1)*v/x**2,p*(p-1)*(p-2)*v/x**3

    def from_tree(self,y):
        guess = list(y)
        for i in range(2):
            ratio = y[D2+i]/self.prefactors[i]
            if ratio<=0:
                raise ValueError("wrong local quark branch")
            guess[D2+i] = ratio**(1/self.exponents[i])
        return guess


def evaluate(m,y,sign=1):
    """Derivatives of exp(-k) V/f². sign = +1 real, -1 imaginary.

    An imaginary first derivative of a complex residual is stored divided
    by i. Second derivatives are actual real-coordinate derivatives.
    """
    if sign not in (1,-1):
        raise ValueError("invalid CP block")
    w,d,h,third = derivatives(m.terms,y)
    r,k = m.logs(y)
    j = m.site
    u = r[j]
    g = m.weights
    b = m.lengths
    indices = range(SIZE)
    fields = range(2,TUNE)
    # a_i = b_i w_i + alpha w. dr are real derivatives of log arguments.
    a = [b[i]*d[i]+m.slopes[i]*w for i in range(2)]
    da = [b[i]*h[i,:].T+m.slopes[i]*mp.matrix(d) for i in range(2)]
    dr = [mp.matrix(SIZE,1),mp.matrix(SIZE,1)]
    if sign==1:
        for i in range(2):
            dr[i][i] = 2/b[i]
        for p in fields:
            dr[j][p] = -2*g[p]*y[p]
    ddu = -2*mp.diag(g)
    z = [r[i]*a[i]-w for i in range(2)]
    matter = mp.matrix(SIZE,1)
    jac = h.copy()
    for i in range(2):
        jac[i,:] = (r[i]*da[i]+a[i]*dr[i]-mp.matrix(d)).T
    for p in fields:
        matter[p] = d[p]+g[p]*y[p]*a[j]
        jac[p,:] += g[p]*y[p]*da[j].T
        jac[p,p] += sign*g[p]*a[j]

    # Sum of squared residuals with the matter factor u kept outside.
    wt = [mp.mpf(1)]*2+[u/g[p] for p in fields]+[mp.mpf(0)]
    weighted = mp.matrix([z[0],z[1]]+[wt[p]*matter[p] for p in fields]+[0])
    scalar = sum(matter[p]**2/g[p] for p in fields)+m.loop(y[X],y[N[0]])-m.cw0
    value = sum(v*v for v in z)-3*w*w+u*scalar
    loop_grad = mp.matrix(SIZE,1)
    loop_hess = mp.matrix(SIZE)
    unit = 1 if sign==1 else mp.j
    loop = lambda x,n:m.loop(y[X]+unit*x,y[N[0]]+unit*n)
    for p,axis in ((X,lambda t:loop(t,0)),(N[0],lambda t:loop(0,t))):
        if sign==1:
            loop_grad[p] = mp.diff(axis,0)
        loop_hess[p,p] = mp.diff(axis,0,2)
    loop_hess[X,N[0]] = loop_hess[N[0],X] = mp.diff(loop,(0,0),(1,1))
    dw = mp.matrix(d)
    grad = 2*jac.T*weighted-6*w*dw+scalar*dr[j]+u*loop_grad
    curv = 2*jac.T*mp.diag(wt)*jac-6*dw*dw.T+u*loop_hess
    # Contractions of the superpotential Hessian and third derivatives.
    coeff = [r[i]*z[i] for i in range(2)]
    coeff[j] += sum(weighted[p]*g[p]*y[p] for p in fields)
    af = list(weighted)
    for i in range(2):
        af[i] = b[i]*coeff[i]
    contraction = mp.fdot(m.slopes,coeff)-sum(z)
    curv += 2*sign*(contraction-3*w)*h
    for i,l,t,d3 in third:
        curv[l,t] += 2*sign*af[i]*d3
    curv += (2*z[j]*a[j]+scalar)*ddu
    cross = sum((2*z[i]*dr[i]*da[i].T for i in range(2)),mp.matrix(SIZE))
    cross += 2*mp.matrix([matter[p]*u for p in indices])*da[j].T
    if sign==1:
        mg = mp.matrix([weighted[p] if p in fields else 0 for p in indices])
        cross += dr[j]*(2*jac.T*mg/u+loop_grad).T
    curv += cross+cross.T
    return dict(u=value,k=k,logs=r,af=af,w=w,du=grad,curv=curv,
                residual=z,scalar=scalar,a=a,jac=jac,wt=wt,
                contraction=contraction)


def solve(m,digits=55,initial=None):
    # Use the diagonal V146 metric only for the initial guess.
    y = seed(m) if initial is None else list(initial)
    for iteration in range(20):
        state = evaluate(m,y)
        lhs,rhs = state["curv"].copy(),state["du"].copy()
        lhs[TUNE,:] = rhs.T
        rhs[TUNE] = state["u"]
        residual = max(map(abs,rhs))
        if residual < mp.power(10,-digits):
            return y,state,iteration,residual
        step = mp.lu_solve(lhs,rhs)
        y = [v-step[i] for i,v in enumerate(y)]
    raise ValueError("stationarity and energy did not converge together")


def longitudinal(m,y,state,sign):
    """Minkowski stationary point only. The factor 1/2 is for real scalars."""
    e = m.frame(y)
    s = state if sign==1 else evaluate(m,y,sign)
    return mp.exp(s["k"])*(m.f/m.planck)**2/2*e.T*s["curv"][:TUNE,:TUNE]*e
