"""Local N=1 completion of V145. All quantities are dimensionless unless labeled."""

from itertools import permutations
from math import factorial

import mpmath as mp

from v145_wall_breaking import cw


# Re Z controls the two instanton actions. D2,D3 are canonical singlet
# traces in Planck units. Wall fields are in units of their reference VEV.
Z1,Z2,D2,D3,X = range(5)
P,N,Y,S = [tuple(range(i,i+3)) for i in (5,8,11,14)]
TUNE = 17
SIZE = 18
CHARGES = ((-1,2),(-1,-2))
POWERS = ({P[0]:2,N[0]:14,N[1]:2,N[2]:2},{N[0]:8,N[1]:5,N[2]:5})


def real(value):
    return mp.mpf(str(value))


class Model:
    """Construct within an mp.workdps context. Use the same precision to solve."""

    def __init__(self,solution,alpha=0,mediator_ratio=20):
        self.alpha = real(alpha)
        self.planck = real("2.435e18")
        fit = solution["fit"]
        self.M = real(fit["M_GeV"])
        self.wall = self.M/self.planck
        self.f = real(solution["breaking"]["f_GeV2"])
        self.a = mp.sqrt(self.f)/self.planck
        self.v = (self.M*mp.exp(-12),self.M*mp.exp(-mp.mpf(40)/3))
        self.mediator = self.M if mediator_ratio is None else self.v[1]*real(mediator_ratio)
        if not self.v[1] < self.mediator <= self.M:
            raise ValueError("mediator outside the projected interval")
        b,h = mp.mpf(48),80+2*mp.log(self.mediator/self.M)
        self.zref = ((h+b)/2,(h-b)/4)
        self.c = [v*v/self.f for v in self.v]
        self.nmess = fit["messenger_chiral_components"]
        params = solution["breaking"]
        self.k = real(params["kappa"])
        self.h = real(params["h"])
        self.m = real(params["m_over_sqrt_f"])
        self.bare = real(params["bare_mass_GeV"])/mp.sqrt(self.f)
        self.xref = real(params["X_GeV"])/mp.sqrt(self.f)
        self.cw0 = self.loop(self.xref,mp.mpf(1))
        self.terms = self.build_terms()

    def start(self):
        # Origin in the modulus offsets, normalized P=N=1.
        return [mp.mpf(0)]*4+[self.xref]+[mp.mpf(1)]*6+[mp.mpf(0)]*6+[1/mp.sqrt(3)]

    def build_terms(self):
        # W/(f M_P) on the Sl(N)-symmetric locus. The constant is a
        # weight-two tadpole for P0. Its derivative is retained throughout.
        terms = [(self.a,{X:1},{}),(1,{TUNE:1,P[0]:1},{})]
        for i,driver in enumerate((D2,D3)):
            n = i+2
            coeff = mp.sqrt(n)*self.c[i]
            powers = {j:mp.mpf(v)/n for j,v in POWERS[i].items()}
            expo = {j:mp.mpf(q)/n for j,q in enumerate(CHARGES[i])}
            terms.extend([(coeff,{driver:1,**powers},expo),(-coeff,{driver:1},{})])
        scale = self.wall**3/self.a**2
        for i in range(3):
            p,r,y,s = P[i],N[i],Y[i],S[i]
            terms.extend([(scale,{y:1,p:1,r:1},{}),(-scale,{y:1},{}),
                          (scale/2,{p:1,s:2},{}),(scale,{s:1,p:1},{}),
                          (-scale,{s:1,p:2,P[(i+1)%3]:2},{})])
        return terms

    def rho(self,y,i):
        n = i+2
        return mp.exp((sum(q*y[j] for j,q in enumerate(CHARGES[i]))
                       +sum(p*mp.log(y[j]) for j,p in POWERS[i].items()))/n)

    def loop(self,x,n):
        # Frozen heavy-field loop with the instantaneous messenger mass.
        # Keep the leading split from F_X. Corrections from F_N and
        # supergravity shifts of the particles inside loops are omitted.
        return cw(mp.re(x),mp.im(x),self.bare,self.nmess,self.h,self.m,self.k) if n==1 else (
            cw(mp.re(x),mp.im(x),self.bare,0,self.h,self.m,self.k)
            +self.messenger_loop(x,n))

    def messenger_loop(self,x,n):
        def term(a):
            return a*a*(mp.log(a/self.m**2)-mp.mpf(3)/2)
        r = abs(self.bare+self.k*n*x)**2
        delta = self.k*abs(n)
        if r<=delta:
            raise ValueError("left the messenger chart")
        return self.nmess*(term(r+delta)+term(r-delta)-2*term(r))/(64*mp.pi**2)

    def geometry(self,y):
        # k=K/M_P², k_i, k^{i bar i}. The last entry is a parameter.
        g = [mp.mpf(0)]*2+[mp.mpf(1)]*2+[self.a**2]+[self.wall**2]*12+[mp.mpf(0)]
        k = sum(g[j]*abs(y[j])**2 for j in range(2,TUNE))-6*self.wall**2
        deriv = [g[j]*mp.conj(y[j]) for j in range(SIZE)]
        for i,base in enumerate(self.zref):
            u = mp.re(y[i])
            if base+u<=0:
                raise ValueError("nonpositive log coordinate")
            k += -mp.log1p(u/base)+self.alpha*u/base
            deriv[i] = -1/(2*(base+u))+self.alpha/(2*base)
            g[i] = 1/(4*(base+u)**2)
        return k,deriv,g,[1/t if t else mp.mpf(0) for t in g]

    def energy(self,y):
        """Direct complex-field evaluator, independent of the CP Hessian code."""
        k,dk,_,inv = self.geometry(y)
        w = y[TUNE]*y[P[0]]+self.a*y[X]
        grad = [mp.mpc(0)]*SIZE
        grad[X] = self.a
        grad[P[0]] = y[TUNE]
        for i,driver in enumerate((D2,D3)):
            n = i+2
            coeff = self.c[i]*mp.sqrt(n)
            rho = self.rho(y,i)
            w += coeff*y[driver]*(rho-1)
            grad[driver] = coeff*(rho-1)
            for j,q in enumerate(CHARGES[i]):
                grad[j] += coeff*y[driver]*rho*q/n
            for j,p in POWERS[i].items():
                grad[j] += coeff*y[driver]*rho*p/(n*y[j])
        scale = self.wall**3/self.a**2
        for i in range(3):
            p,r,s,t,z = P[i],N[i],S[i],P[(i+1)%3],Y[i]
            w += scale*(y[z]*(y[p]*y[r]-1)+y[p]*y[s]**2/2+y[s]*y[p]*(1-y[p]*y[t]**2))
            grad[z] += scale*(y[p]*y[r]-1)
            grad[r] += scale*y[z]*y[p]
            grad[p] += scale*(y[z]*y[r]+y[s]**2/2+y[s]*(1-2*y[p]*y[t]**2))
            grad[s] += scale*y[p]*(y[s]+1-y[p]*y[t]**2)
            grad[t] -= 2*scale*y[s]*y[p]**2*y[t]
        f2 = sum(inv[j]*abs(grad[j]+dk[j]*w)**2 for j in range(TUNE))
        return mp.exp(k)*(f2-3*abs(w)**2+self.loop(y[X],y[N[0]])-self.cw0)


def derivatives(terms,y):
    """Nonzero holomorphic derivatives of W through order three."""
    coeffs = {}
    for coeff,powers,expo in terms:
        entries = [((),mp.mpf(coeff))]
        for j in sorted(set(powers)|set(expo)):
            if j in powers:
                p = powers[j]
                # Binomial coefficients, also valid at zero for integers.
                series = []
                factor = mp.mpf(1)
                for n in range(4):
                    if not factor:
                        break
                    series.append(factor*y[j]**(p-n))
                    factor *= mp.mpf(p-n)/(n+1)
            else:
                a = expo[j]
                series = [mp.exp(a*y[j])*a**n/factorial(n) for n in range(4)]
            entries = [(key+(j,)*n,value*factor) for key,value in entries
                       for n,factor in enumerate(series[:4-len(key)]) if factor]
        for key,value in entries:
            coeffs[key] = coeffs.get(key,0)+value
    d1 = [mp.mpf(0)]*SIZE
    d2 = mp.matrix(SIZE)
    d3 = []
    for key,value in coeffs.items():
        if not key or not value:
            continue
        value *= mp.fprod(factorial(key.count(j)) for j in set(key))
        if len(key)==1:
            d1[key[0]] = value
        elif len(key)==2:
            i,j = key
            d2[i,j] = d2[j,i] = value
        else:
            d3.extend((i,j,k,value) for i,j,k in set(permutations(key)))
    return coeffs[()],d1,d2,d3
