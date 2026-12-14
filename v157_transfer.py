"""Linear mode transfer along the leading undamped one-field excursion."""
from math import acosh, cosh, pi, sqrt

import numpy as np
from scipy.integrate import simpson,solve_ivp

from v156_inflation import MASS, V0


def scatter(lo,hi,points=97,ratio=1.e-3):
    """Start/end at |negative leading curvature| = ratio * lo**2."""
    if not 0<lo<hi or ratio<=0 or points<3:
        raise ValueError("invalid band, matching ratio or quadrature")
    u = (8*lo**2*ratio/7)**(1/6)
    if not 0<u<.6:
        raise ValueError("invalid band or matching surface")
    q = np.geomspace(lo,hi,points)
    end = acosh(sqrt(2)/u**4)
    def equations(z,y):
        c = cosh(z)
        x = (sqrt(2)/c)**.25
        freq = q*q+(15*x**14-7*x**6)/8
        C,Cp,S,Sp = y.reshape(4,points)
        return (x*c*np.array([Cp,-freq*C,Sp,-freq*S])).ravel()
    init = np.repeat([1.,0.,0.,1.],points)
    r = solve_ivp(equations,[0,end],init,t_eval=[end],method='DOP853',rtol=2.e-11,atol=1.e-14)
    if not r.success:
        raise ArithmeticError(r.message)
    C,Cp,S,Sp = r.y[:,-1].reshape(4,points)
    omega = np.sqrt(q*q+(15*u**14-7*u**6)/8)
    number = (omega*C*S+Cp*Sp/omega)**2
    energy = MASS**4/(2*pi*pi*V0)*simpson(q**3*omega*number,x=np.log(q))
    return dict(lo=lo,hi=hi,u=u,ratio=ratio,points=points,energy=energy,
                n_lo=number[0],n_hi=number[-1],wronskian=max(abs(C*Sp-Cp*S-1)))

EDGES = [.002,.012,.06,.3,1.5,6.]


def bands():
    runs = []
    for points,ratio in ((97,1.e-3),(193,2.5e-4)):
        rows = [scatter(l,h,points,ratio) for l,h in zip(EDGES,EDGES[1:])]
        if max(r["wronskian"] for r in rows)>1.e-7:
            raise ArithmeticError("lost Wronskian")
        runs.append(dict(intervals=rows,short=sum(r["energy"] for r in rows[1:])))
    return runs
