"""V152. Conditional homogeneous drift and a cold O(3) action bound."""

from math import expm1, log, pi, sqrt

import mpmath as mp
import numpy as np
from scipy.special import kv

from v151_action_bounds import monotonicity
from v152_thermal_history import hubble


def drift(plasma,steps=40):
    """Mesh estimate for a comparison on 0<=x<=200 and .70<=T/sqrt(f)<=.80."""
    m = plasma.m
    low,high = .70,.80
    x = np.linspace(0,200,steps*10+1)
    smallest = []
    for t in np.linspace(low,high,steps+1):
        c = plasma.response(t)["leading"]
        force = -m.potential(x,t,True,log_coeff=c)
        j = np.argmin(force)
        smallest.append((force[j],t,x[j]))
    floor,t,r = min(smallest)
    if floor<=0:
        raise ValueError("downhill comparison fails")
    duration = (low**-2-high**-2)/(2*hubble(m,1))
    # Canonical Re X has a factor sqrt(2). Allow a 10% numerical margin.
    a = .9*floor/2
    rows = []
    for gamma in (.1,1.,10.):
        d = 3*hubble(m,high)+gamma*high
        dist = a*(duration+expm1(-d*duration)/d)/d
        rows.append(dict(gamma=gamma,comparison_distance=dist,exit_if_floor_holds=bool(dist>200)))
    return dict(t_interval=[low,high],steps=steps,mesh_minimum=floor,
                slowest_t=t,slowest_x=r,assumed_acceleration=a,
                time_in_inverse_sqrt_f=duration,friction=rows)


def action(distance,depth,t):
    """O(3) comparison for a canonical excursion in sqrt(f) units."""
    if min(distance,depth,t)<=0:
        raise ValueError("positive distance, depth and temperature required")
    return (4*pi/3)*(sqrt(3)/pi)**1.5*distance**3/(sqrt(depth)*t)


def gas_bounds(y):
    """Upper bounds on the absolute gas value, first and second derivatives."""
    factor = 1/(1-mp.exp(-y))
    return (factor*y*y*mp.besselk(2,y)/(2*mp.pi**2),
            factor*y*mp.besselk(1,y)/(4*mp.pi**2),
            factor*mp.besselk(0,y)/(8*mp.pi**2))


def cold_window(m,ratio="1.08"):
    """Unscreened equilibrium gas or any constant weight between zero and one."""
    with mp.workdps(55):
        e = m.original
        signs = monotonicity(e)
        t = mp.mpf(".08")
        c = mp.mpf(".2")
        edge = mp.mpf(200)
        smallest = e.b-e.k*edge
        # The positive messenger CW slope bounds the negative-log variation
        # even if the winding slope is discarded. The gas increases with p.
        slope = e.n*e.k**2/(16*mp.pi**2)-c*t**4
        y2 = e.m**2-e.h-e.m*e.h
        _,d1,d2 = gas_bounds(mp.sqrt(y2)/t)
        frob = 4*e.h**4+2*e.h**2*e.m**2
        curvature_or = 4*(2*e.h**2*t*t*d1+frob*d2)
        v,q1,q2 = gas_bounds(smallest/t)
        curvature_mess = 4*e.n*(2*e.k**2*t*t*q1+4*(e.b*e.k)**2*q2)
        curvature_log = c*t**4*(e.k/smallest)**2
        curvature = (signs["OR_curvature_floor"]-signs["other_curvature_bound"]
                     -curvature_or-curvature_mess-curvature_log)
        origin_slope = mp.diff(e.origin,0,direction=1)
        slope_error = c*t**4*e.k/smallest+4*e.n*2*e.b*e.k*t*t*q1
        left = origin_slope+slope_error
        right = origin_slope-slope_error+curvature
        # Monotone endpoints bracket the entire annulus. The thermal drop
        # compares to the cold false point evaluated at the same temperature.
        step = mp.mpf(ratio)
        if not 1<step<=mp.mpf("1.2"):
            raise ValueError("invalid geometric step")
        a = mp.mpf(1)
        lows = []
        while a<edge:
            b = min(edge,a*step)
            lows.append(1+e.or_energy(a)+e.gauge_energy(e.b-e.k*b)-e.vf-mp.mpf("1e-12"))
            a = b
        gas_drop = (mp.pi**2/12+4*e.n*v)*t**4
        log_drop = c*t**4*abs(mp.log(smallest/e.b))
        excess = min(lows)-gas_drop-log_drop
        if not (slope>0 and left<0<right and curvature>0 and excess>0 and edge<e.valid):
            raise ValueError("cold comparison fails")
        return dict(t_max=t,T_max_GeV=t*m.scale,abs_log_max=c,edge=edge,
                    min_messenger_over_T=smallest/t,intervals=len(lows),
                    min_log_mass_slope=slope,or_curvature_cost=curvature_or,
                    curvature_floor=curvature,slope_at_0_upper=left,slope_at_1_lower=right,
                    annulus_cold_floor=min(lows),gas_drop_upper=gas_drop,
                    log_drop_upper=log_drop,annulus_margin=excess,
                    action_bounds=[dict(depth=depth,S3_over_T=action(sqrt(2)*float(edge-1),depth,float(t)))
                                   for depth in (10,1000)])
