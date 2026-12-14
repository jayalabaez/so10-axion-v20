"""V150. Third-family running, gauge mediation and electroweak matching.

Mass parameters in this module are in TeV. Scale arguments are in GeV.
"""

from functools import lru_cache
from math import log, pi, sqrt

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, root

import v144_visible_running as rg
import v145_messenger_matching as gauge


PIVOT = gauge.PIVOT
GM = gauge.GM
COUNTS = (7,5,3)
ACTIVE = (7,5,2)
VEV = .174
LOOP = 16*pi*pi
YGAUGE = np.array([[13/15,3,16/3],[7/15,3,16/3],[9/5,3,0]])
YY = np.array([[6,1,0],[1,6,1],[0,3,4]])
CY = np.array([[26/5,14/5,18/5],[6,6,2],[4,4,0]])
MATRIX = np.array(rg.reference.EXPECTED_MSSM_B_MATRIX,float)
CAS = np.vstack([gauge.CASIMIRS,gauge.CASIMIRS[[3,3]],gauge.CASIMIRS])
# Ordering Q3 U3 D3 L3 E3 Hu Hd Q12 U12 D12 L12 E12.
S_VECTOR = np.array([1,-2,1,-1,1,1,-1,2,-4,2,-2,2])
INDICES,DELTA,_ = gauge.messenger_data(COUNTS)


@lru_cache(None)
def low_inputs():
    # V144 top and gauge conventions below the matching scale.
    state = rg.run_segment(np.r_[rg.initial(rg.DEFAULT),.97],
                           log(PIVOT/rg.reference.MZ),False,"two_with_top")
    state[:3] -= np.array([0.,2.,3.])/6
    return state


def initial(tan_beta,yt_scale=1.):
    # Illustrative SM bottom and tau Yukawas at 10 TeV, without finite
    # SUSY threshold corrections. The lighter Yukawas are set to zero.
    low = low_inputs()
    return np.r_[low[:3],low[3]*yt_scale*np.hypot(1,1/tan_beta),
                 .014*np.hypot(1,tan_beta),.010*np.hypot(1,tan_beta)]


def beta(x,above=False):
    """Two-loop S_i and one-loop third-family Yukawas."""
    g2 = 8*pi*pi/x[:3]
    y = x[3:6]
    b = gauge.BM+INDICES if above else gauge.BM
    mat = MATRIX+DELTA if above else MATRIX
    ds = -b-(mat@g2-CY@(y*y))/LOOP
    return np.concatenate((ds,y*(YY@(y*y)-YGAUGE@g2)/LOOP))


def mediate(x,active):
    """S=0 boundary. A_t,b,tau and B=b/mu start at zero."""
    n = gauge.messenger_data(active)[0]
    unit = (GM/1000)/(2*x[:3])
    m2 = 2*CAS@(n*unit**2)
    return np.concatenate((x,m2,np.zeros(4)))


def rhs(x,active):
    g2 = 8*pi*pi/x[:3]
    gaugino = gauge.messenger_data(active)[0]*(GM/1000)/(2*x[:3])
    y2 = x[3:6]**2
    q,u,d,l,e,hu,hd = x[6:13]
    a = x[18:21]
    yt,yb,yl = y2*a
    xt,xb,xl = 2*y2*(a*a+np.array([q+u+hu,q+d+hd,l+e+hd]))
    dm = -8*CAS@(g2*gaugino**2)
    dm[:7] += [xt+xb,2*xt,2*xb,xl,2*xl,3*xt,3*xb+xl]
    da = 2*(YY@(y2*a)+YGAUGE@(g2*gaugino))
    db = 6*yt+6*yb+2*yl+6*g2[1]*gaugino[1]+1.2*g2[0]*gaugino[0]
    return np.concatenate((beta(x),dm/LOOP,da/LOOP,[db/LOOP]))


def integrate(fn,start,span,dense=False):
    run = solve_ivp(lambda _,x:fn(x),[0,span],start,method="DOP853",rtol=2.e-10,
                    atol=2.e-11,dense_output=dense)
    if not run.success or min(run.y[:3,-1])<=0:
        raise ValueError("invalid running interval")
    return run.sol if dense else run.y[:,-1]


def top_tadpoles(x,t,mu):
    """Gaugeless one-loop top and stop tadpoles dV/(2 v_i d v_i)."""
    yt,at = x[3],x[18]
    down = VEV/sqrt(1+t*t)
    up = t*down
    z = (yt*up)**2
    mix = at*up-mu*down
    r = sqrt(((x[6]-x[7])/2)**2+(yt*mix)**2)
    mid = (x[6]+x[7])/2+z
    def kernel(s):
        return s*(log(s/(PIVOT/1000)**2)-1)
    a,b = kernel(mid+r),kernel(mid-r)
    common = 3*yt**2/LOOP
    return np.array([a+b-2*kernel(z)+(a-b)*mix*at/(2*r*up),
                     -(a-b)*mix*mu/(2*r*down)])*common


def endpoint(x,tan_beta,active,sign=-1,loop=False):
    """Fix |mu| from v and calculate the bilinear still required."""
    q,u,d,l,e,hu,hd = x[6:13]
    gy2,g2,_ = 8*pi*pi/x[:3]*[.6,1,1]
    z2 = (gy2+g2)*VEV**2/2
    t = tan_beta
    mu2 = (hd-t*t*hu)/(t*t-1)-z2/2
    if loop:
        def error(m):
            su,sd = top_tadpoles(x,t,sign*m)
            return m*m-mu2-(sd-t*t*su)/(t*t-1)
        value = brentq(error,.01,30)
        su,sd = top_tadpoles(x,t,sign*value)
        hu,hd,mu2 = hu+su,hd+sd,value**2
    a2 = hu+hd+2*mu2
    if min(mu2,a2,*x[6:11],*x[13:18])<=0 or t<=1:
        raise ValueError("no physical electroweak matching point")
    mu = sign*sqrt(mu2)
    gaugino = gauge.messenger_data(active)[0]*(GM/1000)/(2*x[:3])
    return dict(mu=mu,mA2=a2,b=a2*t/(1+t*t),generated_b=x[21]*mu,
                gaugino=gaugino,tan_beta=t,mZ2=z2)


def threshold(x,ew):
    """Unbroken-group logarithms at the pivot, separated by representation."""
    pivot = PIVOT/1000
    sq = np.log(np.sqrt(x[6:11])/pivot)+2*np.log(np.sqrt(x[13:18])/pivot)
    return (gauge.GAUGINO_B*np.log(ew["gaugino"]/pivot)+gauge.SCALAR_B.T@sq/3
            +np.array([.1,1/6,0])*log(sqrt(ew["mA2"])/pivot)
            +np.array([.4,2/3,0])*log(abs(ew["mu"])/pivot))


def calculate(params,active=ACTIVE,yt_scale=1.,dense=False,loop=False):
    """Unknowns log M, log messenger, log wall/M, tan beta, three logs."""
    m,mess,ratio = np.exp(params[:3])
    t = params[3]
    sv = initial(t,yt_scale)
    sv[:3] += params[4:]
    span = log(mess/PIVOT)
    high = integrate(beta,sv,span)
    up = integrate(lambda x:beta(x,True),high,log(m/mess))
    run = integrate(lambda x:rhs(x,active),mediate(high,active),-span,dense)
    x = run(-span) if dense else run
    ew = endpoint(x,t,active,loop=loop)
    gauge_err = up[:3]+gauge.LOG_C[:3]-48-(gauge.DIFFERENCE+INDICES)*log(ratio)
    err = np.r_[gauge_err,(ew["b"]-ew["generated_b"])/10,
                params[4:]-threshold(x,ew)]
    return dict(x=x,ew=ew,high=high,up=up,run=run,span=span,err=err,
                M=m,messenger=mess,ratio=ratio,params=params,active=active,loop=loop)


def fit(parent,active=ACTIVE,yt_scale=1.,guess=None,loop=False):
    if guess is None:
        t = 11 if active==ACTIVE else 19
        guess = np.r_[np.log([parent["M_GeV"],parent["messenger_GeV"],parent["wall_over_M"]]),
                      t,0,0,0]
    sol = root(lambda v:calculate(v,active,yt_scale,loop=loop)["err"],guess,tol=3.e-11)
    row = calculate(sol.x,active,yt_scale,True,loop=loop)
    if (max(abs(row["err"]))>1.e-7 or not PIVOT<row["messenger"]<row["M"]
            or not 6<row["ratio"]<30 or abs(S_VECTOR@row["x"][6:18])>1.e-7):
        raise ValueError("visible joint fit outside the assumed window")
    return row


def higgsino_boundary(row):
    """Evolve the imposed supersymmetric mass back to the messenger scale."""
    def rate(v):
        x = row["run"](v)
        g2 = 8*pi*pi/x[:3]
        return (np.dot([3,3,1],x[3:6]**2)-3*g2[1]-.6*g2[0])/LOOP
    integral = quad(rate,-row["span"],0,epsabs=1.e-11)[0]
    return row["ew"]["mu"]*np.exp(integral)
