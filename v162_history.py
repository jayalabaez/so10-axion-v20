"""Independently compare integrated histories with the conserved clock charge."""

from math import exp,log,sqrt

from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from v162_clock import point


def invariant(u,b):
    """For nonzero charge W(u)-rho/rho_ref-6 beta N is constant."""
    return u*u-2*b*(u-1)-2*b*log(abs(u-1))


def vacuum(start,b):
    def rhs(N,y):
        return [point(y[0],b)["u_prime"]]
    sol = solve_ivp(rhs,(0.,2.),[start],rtol=2.e-12,atol=1.e-14,method="DOP853",
                    max_step=.025,dense_output=True)
    end = float(sol.y[0,-1])
    error = max(abs(invariant(v,b)-invariant(start,b)-6*b*t) for t,v in zip(sol.t,sol.y[0]))
    if not sol.success or error>1.e-9 or abs(end-1)>=abs(start-1):
        raise ArithmeticError("vacuum evolution inconsistent with conserved charge")
    return dict(start=start,end=end,max_residual=error,
                track=[[i/20,float(sol.sol(i/20)[0])] for i in range(41)],
                minimum_sound_squared=min(point(v,b)["sound_squared"] for v in sol.y[0]))


def dust(b,r0):
    """Integrate into the past until the first perturbative obstruction."""
    start = sqrt(1+r0)
    def rhs(N,y):
        return [point(y[0],b,3*r0*exp(-3*N))["u_prime"]]
    def gradient(N,y):
        gap = 1+b-y[0]
        return 6*b-3*r0*exp(-3*N)-4*gap-2*gap**2
    gradient.terminal = True
    sol = solve_ivp(rhs,(0.,-1.),[start],rtol=1.e-12,atol=1.e-14,
                    method="DOP853",events=gradient,max_step=.001,dense_output=True)
    if not sol.success or not len(sol.t_events[0]) or gradient(0,[start])<=0:
        raise ArithmeticError("review the backward dust solution")
    stop = float(sol.t_events[0][0])
    rows = []
    for k in range(25):
        N = stop*k/24
        r = r0*exp(-3*N)
        u = float(sol.sol(N)[0])
        target = invariant(start,b)+r-r0+6*b*N
        other = brentq(lambda x:invariant(x,b)-target,1+1.e-12,1+b,xtol=1.e-14)
        q = point(u,b,3*r)
        if abs(other-u)>1.e-9 or q["kinetic"]<=0:
            raise ArithmeticError("lost the physical root")
        rows.append(dict(z=exp(-N)-1,u=u,u_from_charge=other,reference=sqrt(1+r),
                         sound_squared=q["sound_squared"],kinetic=q["kinetic"]))
    return dict(z_limit=rows[-1]["z"],present=rows[0],track=rows)


def audit(v158,target):
    b = .5
    r = .315/.685
    density = v158["vacuum"]["radiation_GeV4"]/float(target)
    # The most permissive possible bound in the stable de Sitter family is p < 6.
    z = (2/r)**(1/3)-1
    live = dust(b,r)
    controls = [vacuum(u,b) for u in (.95,1.05)]
    if (not 0<live["z_limit"]<z or 4*density<6 or
            any(q["minimum_sound_squared"]<=0 for q in controls)):
        raise ArithmeticError("reconsider the history test")
    return dict(matter_ratio=r,dust=live,all_beta_z_upper=z,
                zero_current_today=point(1,b,3*r),radiation_ratio=density,
                radiation_load=4*density,radiation_reference_u=sqrt(1+density),
                vacuum=controls)
