"""V153. Integrated kinetic equations in a cooling radiation bath."""

from math import exp, log, pi

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import kve

from v152_thermal_history import hubble


DOF = np.array([1,1,1,1,2,2])
SCALARS = np.repeat(np.arange(4),2)
FERMIONS = np.tile([4,5],4)


def spectrum(m,x):
    """Mass, mass derivative and A probability for +H,+L,-H,-L,FH,FL."""
    masses,derivatives,probs = [],[],[]
    for shift,(_,hi,lo,slope) in zip((m.h,-m.h,0),m.spectra(x,0)):
        a = (m.h*x)**2+shift
        frac = a/np.sqrt(a*a+4*(m.m*m.h*x)**2)
        probs.extend(((1+frac)/2,(1-frac)/2))
        masses.extend((hi,lo))
        derivatives.extend((slope/2,-slope/2))
    mass = np.sqrt(masses)
    return mass,mass*derivatives,np.array(probs)


def equilibrium(mass,t):
    z = mass/t
    k2 = kve(2,z)
    return DOF*z*z*np.exp(-z)*k2/(2*pi*pi),kve(1,z)/k2


def decays(m,mass,probs,eq,dilation,yields,t):
    """Integrated decay and inverse decay current, in sqrt(f) units.

    A massless goldstino has unit fugacity. Include both helicities and
    all kinematically open links, with each heavy mode counted once.
    """
    scalar = mass[SCALARS]>mass[FERMIONS]
    parent = np.where(scalar,SCALARS,FERMIONS)
    daughter = np.where(scalar,FERMIONS,SCALARS)
    v = mass[parent]
    coupling = .5*m.h**2*probs[parent]*probs[daughter]
    width = coupling*v*(1-(mass[daughter]/v)**2)**2/(8*pi*DOF[parent])
    if min(eq)>1.e-240:
        ratio = eq[parent]/eq[daughter]
    else:
        logeq = np.log(DOF*mass**2*kve(2,mass/t))-mass/t
        ratio = np.exp(logeq[parent]-logeq[daughter])
    current = width*dilation[parent]*(yields[parent]-ratio*yields[daughter])
    return np.bincount(daughter,current,minlength=6)-np.bincount(parent,current,minlength=6)


def slope(m,x,t,c,dm,dilation,yields):
    # The gradient of each particle energy at fixed physical momentum is
    # (mass/E) dm/dx. Use kinetic equilibrium for the shape only.
    return m.baseline(x,True)-c*t**4/(m.zero-x)+t**3*np.dot(dm*dilation,yields)


def mb_slope(m,x,t,c):
    mass,dm,_ = spectrum(m,x)
    eq,dilation = equilibrium(mass,t)
    return slope(m,x,t,c,dm,dilation,eq)


def evolve(response,pairs,order="hard",x0=10.,fraction=1.,gamma=1.,
           mode="pairs",tol=1.e-6,method="Radau",pair_scale=1.,start=.80,end=.55):
    """Evolve in N=log(T_start/T) until the requested endpoint or chart exit."""
    if (mode not in ("pairs","decays","equilibrium") or gamma<=0 or
            order not in ("hard","screened") or not .002<x0<200 or not .08<=end<start<=.86 or
            not 0<fraction<=1 or (mode=="equilibrium" and fraction!=1)
            or pair_scale<=0 or (mode!="pairs" and pair_scale!=1)):
        raise ValueError("invalid radiation scenario")
    m = response.m
    initial = equilibrium(spectrum(m,x0)[0],start)[0]*fraction
    span = log(start/end)
    def rhs(n,state):
        x,v = state[:2]
        # Clamp only implicit trial stages beyond terminal events.
        r = min(200.,max(.002,x))
        t = start*exp(-n)
        h = hubble(m,t)
        c = response.at(t)[order]
        mass,dm,probs = spectrum(m,r)
        eq,dilation = equilibrium(mass,t)
        y = eq if mode=="equilibrium" else state[2:]
        dy = np.zeros(6) if mode=="equilibrium" else decays(m,mass,probs,eq,dilation,y,t)
        if mode=="pairs":
            dy[:4] -= pair_scale*t*pairs(r,t)*(y[:4]**2-eq[:4]**2)
        grad = slope(m,r,t,c,dm,dilation,y)
        return np.r_[v,-.5*grad-(3*h+gamma*t)*v,dy]/h

    def edge(n,state):
        return min(state[0]-.002,200-state[0])
    def jacobian(n,state):
        # The heavy yields can be 60 orders smaller than the light ones.
        # Fixed perturbations avoid numerical step growth on empty columns.
        delta = np.r_[max(1.,state[0])*1.e-5,1.e-6,np.full(6,1.e-5)]
        mat = np.empty((8,8))
        for i,d in enumerate(delta):
            step = np.zeros(8)
            step[i] = d
            mat[:,i] = (rhs(n,state+step)-rhs(n,state-step))/(2*d)
        return mat
    edge.terminal = True
    edge.direction = -1
    sol = solve_ivp(rhs,(0,span),np.r_[x0,0.,initial],method=method,events=edge,
                    dense_output=True,atol=tol*np.r_[1.e-3,1.e-9,np.full(6,1.e-6)],
                    rtol=tol,max_step=.012,jac=jacobian)
    if not sol.success or np.min(sol.y[2:])<-1.e-10:
        raise ArithmeticError(sol.message+" or negative populations")
    last = sol.t[-1]
    def sample(n):
        state = sol.sol(n)
        x,v = state[:2]
        t = start*exp(-n)
        eq,_ = equilibrium(spectrum(m,x)[0],t)
        y = eq if mode=="equilibrium" else state[2:]
        if min(y)<-1.e-10:
            raise ArithmeticError("negative interpolated yield")
        # Do not report negative numerical tails as physical particles.
        y = np.maximum(y,0.)
        return dict(t=t,x=x,velocity=v,total=sum(y),eq=sum(eq),yields=y,
                    heavy=sum(y[::2]),relative_population=sum(y)/sum(eq))
    final = sample(last)
    if sol.status==1:
        final["x"] = 200. if final["x"]>100 else .002
    outcome = ("upper_exit" if final["x"]==200 else "lower_exit") if sol.status==1 else "inside"
    return dict(order=order,x0=x0,fraction=fraction,gamma=gamma,mode=mode,pair_scale=pair_scale,
                start=start,end=end,initial=sum(initial),outcome=outcome,final=final,
                peak_x=max(sol.y[0]),samples=[sample(n) for n in
                    (log(start/t) for t in (.84,.83,.82,.8,.79,.75,.7,.65,.6,.55,.4,.25,.15,.1))
                    if 0<n<last])
