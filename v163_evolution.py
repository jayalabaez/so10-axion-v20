"""Evolve the two-field action using its constraints rather than a fitted H(t)."""

from math import exp

import numpy as np
from scipy.integrate import solve_ivp

from v163_action import principal

LAMBDA = .5
B = 3.


def state(values,n):
    # All velocities use tau=h*t, potential U/(M h)^2=3 w^2/2.
    w,y,q,e = values
    l = LAMBDA
    c = exp(l*(w+.5))
    u = (B*(1+q)/c-l*y)/3
    if u<=0:
        raise ValueError("outside expanding patch")
    # Raychaudhuri, chi equation, derivative of the clock current constraint.
    A = [[2,0,-c],[0,1,l*c],[3,l,-B*q/c]]
    R = [-n*e/3-B*q-y*y-l*c*y,-3*u*y-3*w-3*c*l*u,
         -3*u*B*q/c-B*(1+q)*l*y/c]
    du,dy,ds = np.linalg.solve(A,R)
    coeff = principal(c/u,l,y/u,B/u**2,-du/u**2,n*e/(3*u**2))
    if abs(coeff["clock_charge"]-q)>1.e-10:
        raise ArithmeticError("current reconstruction")
    slope = np.array([y,dy,q*(ds-3*u),-n*e*u,ds])/u
    shifted = (3*u*u-e-B*q-.5*y*y-1.5*w*w)/B
    return dict(u=u,shifted=shifted,slope=slope,**coeff)


def forced(e,n,charge=0.):
    # Particular solution in the absence of homogeneous oscillations.
    l = LAMBDA
    alpha = 1-2*l*l/3
    dw = -l*n*e/(3*(3+alpha*n*(n-3)))
    return [-.5+dw,-n*dw,charge,e]


def integrate(initial,n,duration):
    q0 = state(initial,n)
    def rhs(N,Y):
        return state(Y[:4],n)["slope"]
    sol = solve_ivp(rhs,(0,duration),[*initial,q0["shifted"]],rtol=2.e-12,atol=1.e-14,
                    method="DOP853",max_step=.025,dense_output=True)
    if not sol.success:
        raise ArithmeticError(sol.message)
    rows = []
    for N in np.linspace(0,duration,41):
        x = sol.sol(N)
        q = state(x[:4],n)
        if abs(q["shifted"]-x[4])>1.e-10:
            raise ArithmeticError("Friedmann constraint drift")
        charge = initial[2]*exp(x[4]-q0["shifted"]-3*N)
        if abs(x[2]-charge)>1.e-10:
            raise ArithmeticError("shift charge drift")
        rows.append(dict(N=N,u=q["u"],response=(q["u"]**2-1)*3/x[3] if x[3] else 0,
                         kinetic=q["kinetic"],gradient=q["gradient"],speed_squared=q["speed_squared"]))
    return rows


def audit():
    response = []
    for n in (3,4):
        for e in (.01,.001,.0001):
            track = integrate(forced(e,n),n,.5)
            response.append(dict(n=n,e=e,start=track[0]["response"],end=track[-1]["response"],
                minimum_K=min(t["kinetic"] for t in track),minimum_F=min(t["gradient"] for t in track)))
    # An independent amount of conserved charge can imitate the dust slope locally.
    mimic = integrate(forced(.001,3,.001/6),3,.5)
    decay = integrate([-.49,0.,.001,0.],3,4.)
    if (abs(response[2]["end"])>.001 or abs(response[5]["end"]+2/19)>.001
            or abs(mimic[-1]["response"]-1)>.01 or abs(decay[-1]["u"]-1)>1.e-4
            or min(min(t["kinetic"],t["gradient"]) for t in decay+mimic)<=0):
        raise ArithmeticError("linear response or vacuum decay failure")
    return dict(response=response,charge_control=mimic[-1],vacuum=decay)
