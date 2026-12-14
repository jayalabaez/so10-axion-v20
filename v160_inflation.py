"""Inflationary scales, a parity-preserving coupling, and spherical wall dynamics."""

from math import asinh,exp,log,sqrt,tanh

import numpy as np
from scipy.integrate import quad,solve_ivp

import v156_inflation as inf


def sphere(x0,stop):
    """Isolated thin wall in exact de Sitter. x=HR, velocity inward, N=Ht."""
    if not 0<stop<x0<2:
        raise ValueError("bad spherical initial data")
    def rhs(_,y):
        x,w = y
        v = tanh(w)
        return x-v,2/x-3*v
    def small(_,y):
        return y[0]-stop
    def large(_,y):
        return y[0]-2.
    small.terminal = large.terminal = True
    sol = solve_ivp(rhs,(0.,20.),[x0,0.],method="DOP853",events=(small,large),
                    rtol=1.e-11,atol=1.e-14,max_step=.025)
    if sol.status!=1:
        raise ArithmeticError("wall evolution did not resolve")
    x,w = sol.y
    integral = x*x*(np.cosh(w)-x*np.sinh(w))
    drift = np.max(abs(integral/x0**2-1))
    return dict(initial_HR=x0,collapse=len(sol.t_events[0])>0,efolds=sol.t[-1],
                invariant_drift=drift)


def crossing(phi0,mu,g):
    """Broken minimum ends at |phi-v|=mu/g on either side of v."""
    return g*abs(inf.V-phi0)<mu


def response(model,phi,mu,u):
    """Adiabatic broken valley for g²(phi-v)² |C|². Reference slope held fixed."""
    w,d,h = model.shape(phi/inf.V)
    slope = 2*inf.V0*w*d/inf.V
    curvature = 2*inf.V0*(d*d+w*h)/inf.V**2
    dist = inf.V-phi
    crit = mu/dist
    # y=(g/crit)^2, relative slope shift = K y(1-y), 0<=y<=1.
    K = 2*crit**2*dist*u*u/abs(slope)
    B = 2*crit**2*u*u/abs(curvature)
    eps = .01
    small = 2*eps/K/(1+sqrt(1-4*eps/K))
    if B*small>=eps or B*(1-small)*(2-3*small)<=eps:
        raise ArithmeticError("recheck joint slope and curvature bound")
    gmax = crit*sqrt(small)
    return dict(slope_GeV3=slope,curvature_GeV2=curvature,g_critical=crit,
                slope_prefactor=K,curvature_prefactor=B,one_percent_g=gmax,
                high_edge_y_width=small,curvature_at_high_edge=B*(1-small)*(2-3*small),
                broken_at_reference_start=crossing(-9.,mu,gmax))


def audit(v156,v159,v158):
    p = v156["inflation"]
    model = inf.Shelf(p["alpha_GeV"],p["beta_inverse_GeV"])
    nstar = p["matching"]["pivot_efolds"]
    phi,speed,end,_,total,sol,pre = model.pivot(nstar)
    H = model.background(phi,speed)[2]
    mu = v159["cold"]["mu_GeV"]
    u = v158["vacuum"]["u_GeV"]
    k_radius = .05*299792.458/67.4
    radius = mu/H*k_radius*exp(-pre)
    eta = v159["cold"]["barrier_GeV4"]
    enthalpy = (H*speed)**2
    # Constant-w controls only. No assumption of an equilibrated bath.
    redshifts = []
    for label,w in (("radiation",1/3),("matter",0.),("walls",-2/3)):
        ratio = (1+w)*eta/enthalpy
        redshifts.append(dict(kind=label,w=w,N_to_equal=log(ratio)/(3*(1+w)),
                              pivot_ratio=ratio*exp(-3*(1+w)*pre)))
    limit = 10*H/mu
    threshold = sqrt(2/(3*sqrt(3)))
    walls = [sphere(x,limit) for x in (1000*H/mu,.1,.61,.63,.8)]
    if any(row["collapse"]!=(row["initial_HR"]<threshold) or row["invariant_drift"]>2.e-7
           for row in walls):
        raise ArithmeticError("de Sitter spherical wall test failed")
    coupling = response(model,phi,mu,u)
    g = 2*coupling["g_critical"]
    trigger = inf.V-mu/g
    # Time from the symmetric side. Evaluate the integral directly because
    # the last fraction of an e-fold is tiny.
    if not phi<trigger<end:
        raise ArithmeticError("late example left inflation")
    remaining = quad(lambda x:exp(-sol.sol(asinh(x))[1]),trigger,end,
                     epsabs=1.e-20,epsrel=1.e-10)[0]
    return dict(total=total,pivot_to_end=nstar,pre_pivot=pre,mu_over_H=mu/H,
                H_GeV=H,pivot_GeV=phi,radius_at_start=radius,k_radius=k_radius,
                pivot_enthalpy_GeV4=enthalpy,spectator=redshifts,wall_limit=limit,
                critical_HR=threshold,spheres=walls,coupling=coupling,
                late_g=g,late_crossing_GeV=trigger,late_efolds_left=remaining)
