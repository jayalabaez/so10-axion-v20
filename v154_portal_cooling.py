"""Insert the portal decay currents into both V153 benchmark trajectories."""

from math import exp, log, pi

import numpy as np
from scipy.integrate import solve_ivp

from v152_thermal_history import hubble
from v153_kinetics import spectrum, equilibrium, decays, slope
from v153_plasma import Response
from v153_scalar_pairs import PairTable
from v154_relic_transfer import ENTROPY


def portal_rates(m,mass,prob,mu,lam):
    """Widths/sqrt(f) in V153 ordering. The B eigenvector equation fixes F_A."""
    rates = mass*prob*2
    rates[:4] = mass[:4]*(prob[:4]+(mass[:4]/m.m)**2*(1-prob[:4]))
    rates[:2] += 4*(mu/m.scale)**2*prob[:2]/mass[:2]
    return lam**2*rates/(8*pi)


def trajectory(response,pairs,mu,lam,order,method="Radau"):
    """Fixed radiation background and vacuum vertices, including inverse decays."""
    m = response.m
    start = .85
    initial = equilibrium(spectrum(m,.1)[0],start)[0]
    def rhs(n,state):
        x = min(200.,max(.002,state[0]))
        t = start*exp(-n)
        h = hubble(m,t)
        v,y = state[1],state[2:]
        mass,dm,prob = spectrum(m,x)
        eq,inv = equilibrium(mass,t)
        dy = decays(m,mass,prob,eq,inv,y,t)
        dy[:4] -= t*pairs(x,t)*(y[:4]**2-eq[:4]**2)
        dy -= portal_rates(m,mass,prob,mu,lam)*inv*(y-eq)
        grad = slope(m,x,t,response.at(t)[order],dm,inv,y)
        return np.r_[v,-grad/2-(3*h+t)*v,dy]/h
    def jac(n,state):
        sizes = np.r_[1.e-5*max(1.,state[0]),1.e-6,np.full(6,1.e-5)]
        return np.stack([(rhs(n,state+v)-rhs(n,state-v))/(2*d)
                         for d,v in zip(sizes,np.diag(sizes))],axis=1)
    def event(n,state):
        return min(state[0]-.002,200-state[0])
    event.terminal = True
    event.direction = -1
    end = log(start/.08)
    sol = solve_ivp(rhs,(0.,end),np.r_[.1,0.,initial],method=method,jac=jac,events=event,
                    rtol=1.e-6,atol=np.r_[1.e-9,1.e-15,np.full(6,1.e-12)],max_step=.012)
    if not sol.success or np.min(sol.y[2:])< -1.e-10:
        raise ArithmeticError("portal kinetic integration failed")
    x = sol.y[0,-1]
    return dict(outcome=("inside" if not sol.status else
                         "upper_exit" if x>100 else "lower_exit"),
                t=start*exp(-sol.t[-1]),x=x,peak_x=float(format(max(sol.y[0]),".4g")),
                Y=sum(np.maximum(0.,sol.y[2:,-1]))/ENTROPY)


def histories(m,data,parent,lam):
    response = Response(m,data)
    pairs = PairTable(m)
    mu = 1000*data["top_stop"]["mu_TeV"]
    result = {}
    for order in ("hard","screened"):
        ref = parent["cooling"]["tracks"][order+"_pairs"]
        row = trajectory(response,pairs,mu,lam,order)
        if ref["outcome"]!=row["outcome"]:
            raise ValueError("hot trajectory changed branch")
        row["V153_end"] = ref["final"]
        result[order] = row
    return result
