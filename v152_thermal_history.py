"""V152. Heavy-threshold pressure response and finite-temperature extrema."""

from math import log, pi, sqrt

import numpy as np
from scipy.optimize import brentq, minimize_scalar


# GUT-normalized U(1), SU(2), SU(3). Only the X-dependent thresholds enter.
INDEX = np.array([14*3/5,5*2,2*3])
ADJ = np.array([0.,2.,3.])
DIM = np.array([1.,3.,8.])
# MSSM Q, U, D, L plus both Higgs doublets, E. One entry per complex component.
MULT = np.array([18.,9.,9.,10.,3.])
CAS = np.array([[1/60,3/4,4/3],[4/15,0,4/3],[1/15,0,4/3],
                [3/20,3/4,0],[3/5,0,0]])
TRACE = MULT@CAS/DIM
GSTAR = 240.
MPL = 2.435e18


def hubble(m,t):
    """H/sqrt(f) at fixed radiation content."""
    return sqrt(pi**2*GSTAR/90)*m.scale/MPL*t*t


class Plasma:
    def __init__(self,m,data):
        self.m = m
        self.initial = np.array(data["top_stop"]["gauge_actions"])

    def couplings(self,t,light=False):
        # Hold the ultraviolet action fixed. For the separate p=0 test
        # run with the light messengers all the way down from the old mass.
        s = self.initial-(TRACE-3*ADJ)*log(self.m.scale*t/1.e4)
        if light:
            s = s+INDEX*log((self.m.b-self.m.k*self.m.landmarks["false_r"])/t)
        if (s<=0).any():
            raise ValueError("invalid running")
        return 8*pi*pi/s

    def response(self,t):
        """d(F/T^4)/d ln p in a gauge-only weak-coupling expansion."""
        g2 = self.couplings(t)
        dg2 = INDEX*g2**2/(8*pi*pi)
        a,b = (ADJ+TRACE)/2,CAS/2
        hard = DIM*(ADJ+3*TRACE)*dg2/64
        electric = -DIM*np.sqrt(a*g2)*a*dg2/(8*pi)
        scalar = -(MULT*np.sqrt(b@g2))@b*dg2/(4*pi)
        return dict(g2=g2,hard=hard,electric=electric,scalar=scalar,
                    leading=sum(hard),with_electric=sum(hard+electric),
                    with_gauge_rings=sum(hard+electric+scalar))

    def instabilities(self):
        """p=0 leading thermal mass sign tests, independent of the heavy log."""
        rows = []
        for i,(field,cas) in enumerate(zip(("Y=1","weak adjoint","color adjoint"),(.6,2,3))):
            def root(gauge):
                return brentq(lambda t:t*t*(gauge*cas*self.couplings(t,True)[i]
                                              +self.m.k**2/4)-self.m.k,.1,4.)
            t = root(.5)
            rows.append(dict(field=field,t=t,T_GeV=t*self.m.scale,
                             vector_only_t=root(.25)))
        return rows

    def populations(self,t=.75):
        m = self.m
        rows = []
        for x in (1,10,80,200):
            d = sqrt((m.h*x)**2+4*m.m*m.m)
            y = .5*m.h*(1-m.h*x/d)
            rows.append(dict(x=x,light_fermion_over_T=(d-m.h*x)/(2*t),y=y,
                             scattering_proxy_over_H=y**4*t/(16*pi*hubble(m,t))))
        return dict(t=t,p_over_t_min=(m.b-200*m.k)/t,
                    singlets=rows,light_check_t=5.,
                    hypercharge_proxy_over_H=(.6*self.couplings(5,True)[0]/(4*pi))**2
                    *5/hubble(m,5))

    def decays(self,x,t):
        """Vacuum partial widths to the massless rigid goldstino.

        Keep just one helicity in each open channel and one choice
        of real scalar for the decay of the heavy fermion.
        """
        m = self.m
        specs = list(m.spectra(x,t))
        _,hf,lf,_ = specs[2]
        af = .5*(1+m.h*x/sqrt((m.h*x)**2+4*m.m**2))
        widths = []
        for i,shift in enumerate((m.h,-m.h)):
            _,hs,ls,_ = specs[i]
            u = (m.h*x)**2+shift
            a = .5*(1+u/sqrt(u*u+4*(m.m*m.h*x)**2))
            # -h A psi_X psi_A gives h/sqrt(2) for a real scalar.
            widths.append(m.h**2*a*(1-af)*sqrt(hs)*(1-lf/hs)**2/(32*pi))
            if i==0:
                widths.append(m.h**2*af*(1-a)*sqrt(hf)*(1-ls/hf)**2/(64*pi))
        return min(widths)/hubble(m,t)

    def freeze_test(self,xd,td=.8,t=.75):
        """Compare instantaneous gradients after a prescribed decoupling."""
        m = self.m
        c = self.response(t)["leading"]
        x = np.linspace(xd,200,1001)
        rows = []
        for both in (False,True):
            def slope(r):
                return m.potential(r,t,True,0,c)+m.free_streaming(r,t,xd,td,both)
            grad = slope(x)
            roots = [brentq(slope,x[i],x[i+1]) for i in np.where(
                     (grad[:-1]<0)&(grad[1:]>=0))[0]]
            rows.append(dict(frozen_heavy=both,max_sampled_derivative=max(grad),
                             restoring_zeros=roots))
        return dict(xd=xd,td=td,t=t,vacuum_width_min_over_H=self.decays(xd,td),
                    comparisons=rows)

    def critical(self,t,occupation=1.,screen=0.,size=200):
        """Largest c needed to tilt the full interval toward increasing x."""
        m = self.m
        def value(x):
            return m.potential(x,t,True,occupation,0.,screen)*(m.zero-x)/t**4
        x = np.r_[np.linspace(0,5,size),np.linspace(5,200,size+1)[1:]]
        vals = value(x)
        candidates = [(vals[0],0.),(vals[-1],200.)]
        for j in np.where((vals[1:-1]>vals[:-2])&(vals[1:-1]>=vals[2:]))[0]+1:
            opt = minimize_scalar(lambda r:-value(r),bounds=(x[j-1],x[j+1]),
                                  method="bounded",options={"xatol":1.e-8})
            if not opt.success:
                raise ArithmeticError("force peak did not converge")
            candidates.append((-opt.fun,opt.x))
        return max(candidates)

    def gap(self,weight=1.,occupation=1.,screen=0.):
        """Follow the two folds around the minimum in required tilt."""
        def margin(t):
            return self.critical(t,occupation,screen)[0]-weight*self.response(t)["leading"]
        opt = minimize_scalar(margin,bounds=(.55,.95),method="bounded",
                              options={"xatol":1.e-9})
        center = opt.x
        row = dict(weight=weight,occupation=occupation,screen=screen,
                   smallest_margin=opt.fun,folds=[])
        if opt.fun<0:
            if min(margin(.55),margin(.95))<=0:
                raise ArithmeticError("fold outside search window")
            for limit in (.55,.95):
                t = brentq(margin,*sorted((limit,center)),xtol=2.e-11)
                c,x = self.critical(t,occupation,screen)
                row["folds"].append(dict(t=t,T_GeV=t*self.m.scale,x=x,c=c))
        return row

    def snapshot(self,t):
        c = self.response(t)["leading"]
        crit,x = self.critical(t)
        return dict(t=t,T_GeV=t*self.m.scale,critical=crit,limiting_x=x,leading=c,
                    ideal=self.m.roots(t),tilted=self.m.roots(t,log_coeff=c))

    def history(self):
        m = self.m
        return dict(asymptotic_x=m.n*m.k*m.b/(m.h**2+m.n*m.k**2),
                    indices=INDEX,trace=TRACE,response_at_075=self.response(.75),
                    snapshots=[self.snapshot(t) for t in (.2,.33,.5,.6,.7,.75,.8,.85,1.,5.)],
                    gaps=[self.gap(w,o,s) for w,o,s in
                          [(1,1,0),(.25,1,0),(0,1,0),(1,0,0),(1,1,1)]],
                    messenger_crossings=self.instabilities(),population=self.populations(),
                    decoupling=[self.freeze_test(xd) for xd in (10,15,20)])
