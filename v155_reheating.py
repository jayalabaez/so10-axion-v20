"""V155. Adiabatic radiation and a pressureless decaying background."""

from math import exp, log, pi, sqrt

import numpy as np
from scipy.integrate import simpson, solve_ivp
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.optimize import minimize_scalar
from scipy.special import kve

from v152_thermal_history import MPL
from v155_associated import rates


T_END = 5.
H_INITIAL = 1.e-4
INFLATON_MASS = 1.e6


class Production:
    def __init__(self,bath,points=301,order=28):
        self.bath = bath
        l = np.linspace(log(15),log(2.e6),points)
        raw = rates(bath.spec,np.exp(l),order)
        self.scatter = CubicSpline(l,raw,axis=0)

    def sources(self,t):
        """Columns are three decays then three gauge factors by three channels."""
        if np.max(t)>2.e6:
            raise ValueError("outside production table")
        l = np.log(np.maximum(t,15.))
        d = self.bath.decays(l)
        scatter = self.scatter(l).reshape(len(l),9)
        return np.maximum(np.column_stack([d,scatter]),0.)*t[:,None]**4


def prehistory(bath,tr,hi=H_INITIAL,steps=500):
    """N=ln a, u=integral Gamma dt and R=rho_rad a^4/rho_initial."""
    width = bath.hubble(tr)
    if not 0<width<hi/10:
        raise ValueError("require pressureless era before radiation domination")
    initial = 3*(MPL*hi)**2
    def matter(n,z):
        u,r = z
        return exp(-u-3*n),max(r,0.)*exp(-4*n)
    def rhs(n,z):
        p,r = matter(n,z)
        decay = width/(hi*sqrt(p+r))
        if r*initial<100:
            trace = 0.
        else:
            l = bath.inverse(log(r*initial))
            trace = 1-3*bath.pressure(l)/bath.density(l)
        return [decay,trace*z[1]+decay*p*exp(4*n)]
    def stop(n,z):
        return z[0]-40
    stop.terminal = True
    run = solve_ivp(rhs,[0,60],[0.,0.],method="DOP853",dense_output=True,events=stop,
                    rtol=2.e-10,atol=[1.e-15,1.e-17],max_step=.12)
    if not run.success or run.status!=1:
        raise ArithmeticError("incomplete reheating")
    def log_temp(n):
        return bath.inverse(np.log(initial*run.sol(n)[1])-4*n)
    peak = minimize_scalar(lambda n:-log_temp(n),bounds=(.001,2.),method="bounded")
    n = np.linspace(0,run.t[-1],steps+1)
    u,r = run.sol(n)
    temp = np.r_[0.,np.exp(log_temp(n[1:]))]
    h = hi*np.sqrt(np.exp(-u-3*n)+r*np.exp(-4*n))
    if not (np.exp(-peak.fun)>tr>temp[-1]>T_END and np.min(temp[1:])>=temp[-1]*.999):
        raise ValueError("temperature interval outside assumed history")
    return n,temp,h,exp(-peak.fun),np.exp(-u)*width/h


def history(bath,tr,instant=False,hi=H_INITIAL,steps=500):
    """Grid and entropy relative to the final comoving entropy."""
    if tr<500:
        raise ValueError("too cold to use the assumed equilibrium start")
    if instant:
        temp = np.geomspace(tr,T_END,steps+1)
        s = bath.eos(temp)[1]*temp**3
        n = np.log(s[0]/s)/3
        return n,temp,bath.hubble(temp),np.ones_like(temp),tr,0.,0,np.zeros_like(n)
    n,t,h,peak,source = prehistory(bath,tr,hi,steps)
    index = len(n)-1
    s = bath.eos(np.maximum(t,1.))[1]*t**3
    frac = s/s[-1]*np.exp(3*(n-n[-1]))
    direct = 3*(MPL*hi)**2/INFLATON_MASS*exp(-3*n[-1])/s[-1]
    temp = np.geomspace(t[-1],T_END,steps+1)[1:]
    after = n[-1]+np.log(s[-1]/(bath.eos(temp)[1]*temp**3))/3
    return (np.r_[n,after],np.r_[t,temp],np.r_[h,bath.hubble(temp)],
            np.r_[frac,np.ones_like(temp)],peak,direct,index,np.r_[source*direct,np.zeros_like(temp)])


def slepton(bath,path,annihilation="both",cascade=0.):
    """Chemical equilibrium among the three right sleptons and antiparticles."""
    n,t,h,frac = path[:4]
    spec = bath.spec
    masses = spec.sfermion[[4,9,9]]
    bino = spec.gaugino[0]
    gy4 = (.6*spec.g2[0])**2
    # Opposite signs of the same species annihilate into two gauge bosons.
    # Same signs have bino exchange, with identical-state interference.
    gauge = np.diag(gy4/(8*pi*masses**2))
    a,b = masses[:,None],masses[None,:]
    same = gy4*bino**2*(a+b)**2/(8*pi*a*b*(bino*bino+a*b)**2)*(1+np.eye(3))
    if annihilation=="gauge":
        same *= 0
    elif annihilation!="both":
        raise ValueError("unknown slepton control")
    cross = (gauge+same)/2
    first = np.flatnonzero(t>=masses[0]/12)[-1]
    ns,ts = n[first:],t[first:]
    if len(ts)<8 or min(frac[first:])<=0 or not np.all(np.diff(ts)<0):
        raise ValueError("invalid freeze-out path")
    z = masses[None,:]/ts[:,None]
    dens = z*z*kve(2,z)*np.exp(-z)/pi**2
    weights = dens/dens.sum(axis=1)[:,None]
    ann = np.einsum("ij,jk,ik->i",weights,cross,weights)
    ent = bath.eos(ts)[1]
    eq = dens.sum(axis=1)/ent
    width = (weights*kve(1,z)/kve(2,z))@(masses**5/(16*pi*spec.f**2))
    # Solve for ln(n_slepton a^3/S_final) to include entropy injection.
    coeff = CubicSpline(ns,np.log(np.array([eq*frac[first:],
                        ann*ent*ts**3/(h[first:]*frac[first:]),width/h[first:]]).T))
    inject = PchipInterpolator(ns,path[7][first:]*cascade)
    def rhs(w,q):
        e,k,r = coeff(w)
        return [exp(k+q[0])*np.expm1(2*(e-q[0]))-exp(r)+inject(w)*exp(-q[0])]
    sol = solve_ivp(rhs,[ns[0],ns[-1]],[coeff(ns[0])[0]],t_eval=ns,method="Radau",
                    rtol=5.e-9,atol=1.e-10,max_step=.035)
    if not sol.success:
        raise ArithmeticError("slepton integration failed")
    y = np.exp(sol.y[0])
    # The equilibrium decays are already present in the production sum.
    addition = y[-1]+simpson((y-eq*frac[first:])*width/h[first:],x=ns)
    departure = np.flatnonzero(y>2*eq*frac[first:])[0]
    return dict(freeze_T_GeV=ts[departure],late_yield=addition,
                chemical_over_H_start=eq[0]*ent[0]*ts[0]**3*ann[0]/h[first],
                lifetime_s=6.582119569e-25*16*pi*spec.f**2/masses[0]**5,
                cross_at_departure_GeV_m2=ann[departure])


def yields(production,tr,instant=False,hi=H_INITIAL,steps=500):
    bath = production.bath
    path = history(bath,tr,instant,hi,steps)
    n,t,h,frac,peak,direct,index,_ = path
    gamma = production.sources(t)
    # Avoid 0/0 at the initial time by dividing by the final comoving entropy.
    end_s = bath.eos(t[-1])[1]*t[-1]**3
    scaled = gamma*(np.exp(3*(n-n[-1]))/(h*end_s))[:,None]
    after = simpson(scaled[index:],x=n[index:],axis=0)
    before = np.zeros(12) if instant else simpson(scaled[:index+1],x=n[:index+1],axis=0)
    values = before+after
    extra = slepton(bath,path)
    scatter = values[3:].reshape(3,3)
    return dict(TR_GeV=tr,instant=instant,peak_T_GeV=peak,
                join_T_GeV=t[index],inflaton_number_per_entropy=direct,
                decays=values[:3],scatter_by_group=scatter.sum(axis=1),
                scatter_by_channel=scatter.sum(axis=0),decay_total=sum(values[:3]),
                scatter_total=scatter.sum(),before_join=sum(before),after_join=sum(after),
                nlsp=extra,total=sum(values)+extra["late_yield"])
