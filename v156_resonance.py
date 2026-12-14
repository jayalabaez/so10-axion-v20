"""Linear self-resonance diagnostic through three minimum crossings."""

from math import asinh, exp, pi, sqrt

import numpy as np
from scipy.integrate import simpson, solve_ivp

from v156_inflation import H0, MASS, MPL, P, V, V0


def crossing_test(model,nstar,bins=257,start=.05,rtol=3.e-11,gravity=True):
    """Use s=m*t, u=phi/v. Normalize a=1 at the start of the subhorizon test."""
    *_,sol,_ = model.pivot(nstar)
    vel = exp(sol.sol(asinh(start*V))[1])
    h = model.background(start*V,vel)[2]/MASS

    def homogeneous(_,state):
        u,w,n,loss = state
        f,df,_ = model.shape(u)
        hub = H0/MASS*sqrt((P*w)**2+f*f)
        return w,-3*hub*w-f*df/P**2,hub,6*hub*(P*w)**2

    def minimum(_,state):
        return state[0]-1.
    minimum.terminal = 3
    initial = [start,vel*h/V,0.,0.]
    bg = solve_ivp(homogeneous,[0,1.e5],initial,events=minimum,method="DOP853",
                   dense_output=True,rtol=2.e-13,atol=[1.e-15,1.e-20,1.e-19,1.e-22])
    if bg.status!=1 or len(bg.t_events[0])!=3:
        raise ArithmeticError("incomplete real-field trajectory")
    # y=sqrt(2 k) times the canonical flat-slice field fluctuation.
    q = np.linspace(.002,.012,bins)
    def rhs(s,state):
        u,w,n,_ = bg.sol(s)
        f,d,d2 = model.shape(u)
        hub = H0/MASS*sqrt((P*w)**2+f*f)
        e = .5*(V*w/(MPL*hub))**2
        acc = -3*hub*w-f*d/P**2
        curvature = (d*d+f*d2)/P**2
        if gravity:
            curvature -= (V/MPL)**2*((3+e)*w*w+2*w*acc/hub)
        y,v = state.reshape(2,bins)
        return np.concatenate((v,-3*hub*v-(q*q*exp(-2*n)+curvature)*y))
    initial_modes = np.r_[np.ones(bins),-1j*q-h]
    waves = solve_ivp(rhs,[0,bg.t[-1]],initial_modes,t_eval=bg.t_events[0],
                      method="DOP853",rtol=rtol,atol=rtol*1.e-5)
    if not waves.success:
        raise ArithmeticError("mode evolution failed")
    f,d,d2 = model.shape(start)
    initial_energy = f*f+(P*initial[1])**2
    rows = []
    for s,state,mode in zip(waves.t,bg.y_events[0],waves.y.T,strict=True):
        u,w,n,loss = state
        y,dy = mode.reshape(2,bins)
        omega = np.hypot(q*exp(-n),model.shape(u)[1]/P)
        # Positive local scalar stress at the minimum. Subtract the
        # instantaneous adiabatic vacuum of this finite band only.
        spectral = q*(abs(dy)**2+omega**2*abs(y)**2-2*q*omega*exp(-3*n))
        bg_energy = (P*w)**2
        ratio = simpson(spectral,x=q)*MASS**4/(8*pi*pi*V0*bg_energy)
        if abs(initial_energy-bg_energy-loss)>1.e-11:
            raise ArithmeticError("background energy drift")
        rows.append(dict(time_in_m_inverse=s,expansion_efolds=n,loss_over_V0=loss,
                         linear_energy_ratio=ratio,peak_amplification=max(abs(y))))
    delta = rows[-1]["time_in_m_inverse"]-rows[0]["time_in_m_inverse"]
    return dict(bins=bins,start_u=start,gravity=gravity,k_over_m=[q[0],q[-1]],
                return_time_in_m_inverse=delta,
                expansion_since_first=rows[-1]["expansion_efolds"]-rows[0]["expansion_efolds"],
                initial_mass_over_k_min_squared=abs(d*d+f*d2)/(P*q[0])**2,
                crossings=rows)
