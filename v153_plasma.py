"""V153. Shift just the active messenger mass at fixed ultraviolet couplings."""

from math import log, pi

import numpy as np

import v150_soft_flow as rg
from v152_thermal_history import ADJ, DIM, TRACE


# V150 ordering Q3,U3,D3,L3,E3,Hu,Hd, then the first two families.
MULT = np.array([6.,3.,3.,2.,1.,2.,2.,12.,6.,6.,4.,2.])
YCOUNT = np.array([[1,1,0],[2,0,0],[0,2,0],[0,0,1],[0,0,2],
                   [3,0,0],[0,3,1]]+[[0,0,0]]*5,dtype=float)
INDICES,DELTA,_ = rg.gauge.messenger_data(rg.ACTIVE)


def jump(state):
    return np.r_[-INDICES-DELTA@(8*pi*pi/state[:3])/rg.LOOP,np.zeros(3)]


def tangent_rhs(state):
    z,d = state[:6],state[6:]
    g = 8*pi*pi/z[:3]
    dg = -g*d[:3]/z[:3]
    y,dy = z[3:],d[3:]
    ds = (-rg.MATRIX@dg+rg.CY@(2*y*dy))/rg.LOOP
    dy_flow = (dy*(rg.YY@(y*y)-rg.YGAUGE@g)
               +y*(rg.YY@(2*y*dy)-rg.YGAUGE@dg))/rg.LOOP
    return np.r_[rg.beta(z),ds,dy_flow]


def coefficients(g2,y2):
    """F/T^4 terms or their directional derivative in squared couplings."""
    hard_g = DIM@((ADJ+3*TRACE)*g2)/64
    hard_y = 3*np.dot([6,6,2],y2)/64
    electric = (ADJ+TRACE)*g2/2
    scalar = rg.CAS@g2/2+YCOUNT@y2/4
    return hard_g,hard_y,electric,scalar


def free_energy(z):
    g,y,e,s = coefficients(8*pi*pi/z[:3],z[3:]**2)
    return np.array([g,y,-DIM@(e**1.5)/(12*pi),-MULT@(s**1.5)/(6*pi)])


class Response:
    def __init__(self,bath,data):
        self.m = bath
        ref = data["top_stop"]
        self.start = np.array(ref["messenger_actions_and_yukawas"])
        self.mass = ref["messenger_GeV"]
        self.run = rg.integrate(tangent_rhs,np.r_[self.start,jump(self.start)],
                                log(rg.PIVOT/self.mass),dense=True)

    def at(self,t,scale=1.):
        mu = scale*t*self.m.scale
        if not rg.PIVOT<=mu<=self.mass:
            raise ValueError("outside the MSSM running interval")
        state = self.run(log(mu/self.mass))
        z,d = state[:6],state[6:]
        g2,y = 8*pi*pi/z[:3],z[3:]
        dg2,dy2 = -g2*d[:3]/z[:3],2*y*d[3:]
        _,_,e,s = coefficients(g2,y*y)
        g,q,de,ds = coefficients(dg2,dy2)
        electric = -DIM@(np.sqrt(e)*de)/(8*pi)
        scalar = -MULT@(np.sqrt(s)*ds)/(4*pi)
        return dict(t=t,scale=scale,g2=g2,y=y,dg2=dg2,dy2=dy2,
                    gauge=g,yukawa=q,electric=electric,scalar=scalar,
                    hard=g+q,screened=g+q+electric+scalar)

    def displaced(self,t,ell):
        """Independent rerun, decreasing the active threshold by exp(ell).

        The spectator threshold stays at the reference mass.
        """
        span = log(t*self.m.scale/self.mass)
        if not span<ell<=0:
            raise ValueError("displacement must keep active threshold above T")
        z = self.start if ell==0 else rg.integrate(lambda a:rg.beta(a)+jump(a),
                                                    self.start,ell)
        return free_energy(rg.integrate(rg.beta,z,span-ell))

    def scan(self,plasma):
        rows = []
        for t in (.55,.65,.70,.75,.8,.83,.85):
            c = self.at(t)
            crit,_ = plasma.critical(t)
            ref = self.m.b-self.m.k*self.m.landmarks["false_r"]
            ell = log((self.m.b-200*self.m.k)/ref)
            secant = (self.displaced(t,ell)-self.displaced(t,0))/ell
            rows.append(dict(t=t,c_crit=crit,hard=c["hard"],screened=c["screened"],
                             hard_secant=sum(secant[:2]),screened_secant=sum(secant),
                             hard_extrema=self.m.roots(t,log_coeff=c["hard"]),
                             screened_extrema=self.m.roots(t,log_coeff=c["screened"])))
        return dict(temperatures=rows,scale_variation=[self.at(.75,s) for s in (.5,1.,2.,2*pi)])
