"""All windings of the leading gauge-mediated vacuum diagram on T²/C3."""

from collections import Counter
from functools import lru_cache
from itertools import product
from math import asinh, exp, factorial, log, pi, sqrt

import mpmath as mp
from scipy.integrate import quad
from scipy.special import exp1, expn, k0

from v145_messenger_matching import messenger_data
from v146_vacuum_checks import fmt

A = 2*pi/sqrt(3)
BETA = 4*A*A


@lru_cache(None)
def shells(limit):
    radius = int(sqrt(4*limit/3))+1
    counts = Counter(i*i-i*j+j*j for i,j in product(range(-radius,radius+1),repeat=2))
    return sorted((q,n) for q,n in counts.items() if 0<q<=limit)


def shape(y):
    """F(y) = integral y^4 u/(1+y²u)² dx, u=x(1-x)."""
    r = y*y
    if y<.1:
        return sum((-1)**j*(j+1)*r**(j+2)*factorial(j+1)**2/factorial(2*j+3)
                   for j in range(7))
    return 4*y*(r+2)*asinh(y/2)/(r+4)**1.5-2*r/(r+4)


def split_weight(order,x):
    """Symmetrized split-scalar log coefficients in 3C1-4C1/2+C0."""
    if order<1 or not 0<=x<=1:
        raise ValueError("invalid series order or Feynman parameter")
    return ((1-2*x)**(2*order)+3*(1-2*x)**2
            -4*(x**(2*order+1)+(1-x)**(2*order+1)))


@lru_cache(None)
def moments(time):
    return [sum(n*expn(j+1,q/(4*time)) for q,n in shells(32)) for j in range(16)]


def kernel(x,time=.07):
    """Poisson-resummed wall propagator with zero winding subtracted."""
    if x<=0:
        raise ValueError("Euclidean momentum must be positive")
    c = sqrt(3)/(4*pi)
    if x>1.5:
        # Direct winding representation. Keep x sqrt(Q) through at least 44.
        limit = max(1,int((44/x)**2))
        return c*x*x*sum(n*k0(x*sqrt(q)) for q,n in shells(limit))
    # Proper-time split. The short-time sum uses the winding lattice,
    # the long-time sum uses the original momentum lattice.
    w = x*x*time
    short = sum((-w)**j*v/factorial(j) for j,v in enumerate(moments(time)))
    direct = sum(n*exp(-BETA*q*time)/(x*x+BETA*q) for q,n in shells(32))
    return exp(-w)*(1+x*x*direct)+c*x*x*(short-exp1(w))/2


def integral(t,lower=0,time=.07):
    """Independent numerical integration in log(p L), used only as a check."""
    if not 0<t<1 or lower<0:
        raise ValueError("invalid mass or cutoff")
    lo = log(max(t*exp(-15),lower))
    hi = log(60)
    if lo>=hi:
        return 0.
    breaks = [z for z in (log(t),log(1.5)) if lo<z<hi]
    return quad(lambda v:kernel(exp(v),time)*shape(exp(v)/t),lo,hi,points=breaks,
                epsabs=1.e-10,epsrel=1.e-12,limit=120)[0]


def running_control(fit,length,t):
    """Log-linear interpolation of the fitted actions, a normalization probe."""
    low = log(t)
    mid = log(length*fit["M_GeV"])
    high = log(length*fit["wall_GeV"])
    indices = messenger_data(fit["counts"])[0]
    components = []
    for i,dim in enumerate((1,3,8)):
        def integrand(v):
            if v<mid:
                z = max(0,(v-low)/(mid-low))
                action = (1-z)*fit["S_messenger"][i]+z*fit["S_M_light"][i]
            else:
                z = min(1,(v-mid)/(high-mid))
                action = ((1-z)*(fit["spin_action"]+fit["local_M_difference"][i])
                          +z*fit["wall_common_S"])
            return kernel(exp(v))*shape(exp(v)/t)*fit["spin_action"]/action
        area = quad(integrand,low-15,log(60),points=sorted([low,mid,high,log(1.5)]),
                    epsrel=1.e-11,epsabs=1.e-10)[0]
        components.append(dim*indices[i]*area)
    return float(sum(components)/sum(d*n for d,n in zip((1,3,8),indices,strict=True)))


@lru_cache(None)
def coefficients():
    """Residues at u=0,-1 of the completed Epstein Mellin transform.

    Coefficients are independent of the physical scales. Only the first
    three moments of the exponentially converging theta tail are needed.
    """
    # S(u)=sum integral_1^infty exp(-a Q t)(t^u+t^(-1-u)) dt.
    def moment(j):
        def integrand(t):
            theta = sum(n*exp(-A*q*t) for q,n in shells(16))
            return theta*(1+(-1)**j/t)*log(t)**j/factorial(j)
        return quad(integrand,1,float("inf"),epsabs=2.e-16,epsrel=3.e-14)[0]
    with mp.workdps(48):
        tail = [mp.mpf(format(moment(j),".14g")) for j in range(3)]
        def smooth(x,j):
            s = mp.polyval(tail[::-1],x if j==0 else -x)
            common = mp.gamma(1+x)**4/mp.gamma(1+2*x)
            if j==0:
                return common*mp.gamma(2-x)*(1/(1+x)+x*s)
            return (common*mp.gamma(3-x)*2*(2*x-1)/(1-x)**2
                    *(-1/(1-x)+x*s))
        return tuple(tuple(mp.taylor(lambda z:smooth(z,j),0,2+j)) for j in (0,1))


def winding(t,derivative=0):
    """J and its first two derivatives in log t, through both small-t poles."""
    if not 0<t<mp.mpf(".001") or derivative not in (0,1,2):
        raise ValueError("outside the small messenger mass chart")
    ell = mp.log(8*mp.pi/(mp.sqrt(3)*t**2))
    total = mp.mpf(0)
    for j,row in enumerate(coefficients()):
        # row[k] multiplies ell^(degree-k)/(degree-k)! times exp(-j ell).
        for _ in range(derivative):
            row = [2*(j*z-(row[k-1] if k else 0)) for k,z in enumerate(row)]
        total += mp.exp(-j*ell)*sum(c*ell**p/factorial(p) for p,c in enumerate(reversed(row)))
    return total


def check_integral(inp):
    fit = inp["fit"]
    length = 4*pi/(sqrt(3)*30*fit["M_GeV"])
    t = length*fit["messenger_GeV"]
    cut = fit["wall_over_M"]*fit["M_GeV"]*length
    with mp.workdps(55):
        approx = float(winding(mp.mpf(t)))
        values = [integral(t,time=time) for time in (.06,.08)]
        split = mp.mpf(fit["gm_GeV"])/fit["messenger_GeV"]
        if max(abs(x-approx) for x in values)>1.e-8:
            raise ValueError("the two independent winding sums disagree")
        return dict(messenger_times_side=fmt(mp.mpf(t)),J=fmt(mp.mpf(approx)),
                    nominal_fractional_split=fmt(split),
                    split_tail_relative_bound=fmt(10*split**2/(1-split**2)),
                    direct_J=[fmt(mp.mpf(x)) for x in values],
                    gauge_interpolation_ratio=fmt(mp.mpf(running_control(fit,length,t)/approx)),
                    d_log_mass=[fmt(winding(mp.mpf(t),j)) for j in (1,2)],
                    absolute_crosscheck_tolerance=1.e-8,
                    above_wall_fraction=fmt(mp.mpf(integral(t,cut)/approx)),
                    above_first_KK_fraction=fmt(mp.mpf(integral(t,sqrt(BETA))/approx)),
                    assumed_wall_times_side=fmt(mp.mpf(cut)))
