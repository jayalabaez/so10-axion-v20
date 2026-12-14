"""V157. Periodic 3D classical scalar modes and energy exchange in V156 units.

s=m t, x=m x_comoving, u=phi/v, momentum=du/ds. The finite Gaussian
ensemble populates only the specified band. No UV vacuum bath is included.
"""

from math import asinh, exp, pi, sqrt

import numpy as np
from scipy.fft import fftfreq, fftn, irfftn, rfftfreq, rfftn
from scipy.integrate import solve_ivp
from scipy.signal import resample
from scipy.special import beta

from v156_inflation import H0, MASS, MPL, P, V, Shelf


def remesh(state,n):
    """Fourier interpolation, splitting any Nyquist modes across the new grid."""
    old = round(((len(state)-4)/2)**(1/3))
    if n<old:
        raise ValueError("refine only")
    fields = state[:-4].reshape(2,old,old,old)
    if n>old:
        for axis in (1,2,3):
            fields = resample(fields,n,axis=axis)
    return np.r_[fields.ravel(),state[-4:]]


def delay(deficit):
    """Time between the two near-plateau legs in the leading small-deficit limit."""
    return 2*P*2**(-.125)*deficit**(-.375)*beta(.375,.5)/8


class Box:
    def __init__(self,parent,n,b=.002):
        fit = parent["inflation"]
        self.model = model = Shelf(fit["alpha_GeV"],fit["beta_inverse_GeV"])
        self.efolds = fit["matching"]["pivot_efolds"]
        self.passes = [q["time_in_m_inverse"] for q in parent["linear_checks"][2]["crossings"]]
        self.gamma = parent["direct"]["nominal_width_GeV"]/MASS
        self.hard_comoving = 0.
        self.n,self.b = n,b
        self.shape = (n,n,n)
        self.a = model.alpha*V/(2*MPL**2)
        self.d = model.beta*V**3/(6*MPL**2)
        self.c = model.c
        freq = fftfreq(n)*n*b
        x,y,z = np.meshgrid(freq,freq,rfftfreq(n)*n*b,indexing="ij",sparse=True)
        self.q2 = x*x+y*y+z*z
        self.outer = np.maximum(np.maximum(abs(x),abs(y)),z)>n*b/3
        self.mult = np.full(n//2+1,2)
        self.mult[0] = 1
        if n%2==0:
            self.mult[-1] = 1

    def initial(self,seed=157,amp=1.,lo=.002,hi=.012,start=.05):
        """A common set of Gaussian mode amplitudes across grid refinements."""
        if not 0<lo<=hi<self.b*self.n/2:
            raise ValueError("seed band must be inside Nyquist")
        *_,sol,_ = self.model.pivot(self.efolds)
        vel = exp(sol.sol(asinh(start*V))[1])
        h = self.model.background(start*V,vel)[2]/MASS
        q = np.sqrt(self.q2)
        mask = (q>=lo-1.e-12)&(q<=hi+1.e-12)
        side = 2*int(hi/self.b+1.e-9)+1
        k = np.rint(fftfreq(self.n)*self.n).astype(int)%side
        indices = np.ix_(k,k,np.arange(self.n//2+1)%side)
        rng = np.random.default_rng(seed)
        scale = amp*(MASS/V)*self.n**3*sqrt(.5*(self.b/(2*pi))**3)
        def draw():
            white = fftn(rng.normal(size=(side,)*3),norm="ortho")
            return white[indices]*mask*scale/np.sqrt(np.maximum(q,lo))
        du = draw()
        dv = draw()*q-h*du
        return np.r_[(start+irfftn(du,s=self.shape)).ravel(),
                     (vel*h/V+irfftn(dv,s=self.shape)).ravel(),np.zeros(4)]

    def fields(self,state):
        return state[:-4].reshape((2,)+self.shape)

    def rhs(self,s,state,measure=False):
        u,v = self.fields(state)
        N,R,loss,integral = state[-4:]
        u2 = u*u
        u4 = u2*u2
        u7 = u4*u2*u
        W = 1-(self.a+self.d*u2+self.c*u7)*u
        D = -self.a-3*self.d*u2-8*self.c*u7
        lap = irfftn(-self.q2*rfftn(u),s=self.shape)*exp(-2*N)
        K = P**2*np.mean(v*v)
        G = -P**2*np.mean(u*lap)
        U = np.mean(W*W)
        hard = self.hard_comoving*exp(-4*N)
        E = K+G+U+R+hard
        H = H0/MASS*sqrt(E)
        if measure:
            power = abs(rfftn(v))**2*self.mult
            vmean = np.mean(v)
            return dict(s=s,mean=np.mean(u),sigma=np.std(u),velocity=vmean,
                        K=K,G=G,U=U,K_fluct=P**2*np.var(v),energy=E,
                        pressure=K-U+(R+hard-G)/3,efolds=N,radiation=R,loss=loss,
                        integrated_K=integral,hard=hard,low=np.min(u),high=np.max(u),
                        outer_K=np.sum(power[self.outer])/max(np.sum(power),1.e-90))
        out = np.empty_like(state)
        z = self.fields(out)
        z[0] = v
        z[1] = lap-(3*H+self.gamma)*v-D*W/P**2
        out[-4:] = H,2*self.gamma*K-4*H*R,2*H*(3*K+G+2*(R+hard)),K
        return out

    def measure(self,t,y):
        return self.rhs(t,y,True)

    def solve(self,initial,times,rtol,events=None):
        tol = np.r_[np.full(self.n**3,1.e-14),np.full(self.n**3,1.e-17),
                    1.e-16,1.e-30,1.e-22,1.e-12]
        sol = solve_ivp(self.rhs,(times[0],times[-1]),initial,t_eval=times,
                        events=events,method="DOP853",rtol=rtol,atol=tol)
        if not sol.success:
            raise ArithmeticError(sol.message)
        return sol

    def approach(self,y,rtol=2.e-12,transfer=0.,at=.16):
        """Stop when the mean rises through 0.25 after turning back."""
        self.hard_comoving = 0.
        def turn(t,state):
            return self.fields(state)[1].mean()
        turn.direction = 1
        def stop(t,state):
            return self.fields(state)[0].mean()-.25
        stop.direction = 1
        stop.terminal = 2
        times = [0,*self.passes[:2],32000]
        rows = []
        if transfer:
            # Stress test only. Remove homogeneous kinetic energy once on
            # the downward leg and keep it in a separate collisionless fluid.
            def exit_leg(t,state):
                return self.fields(state)[0].mean()-at
            exit_leg.direction = -1
            exit_leg.terminal = True
            pre = self.solve(y,times,rtol,exit_leg)
            if pre.status!=1 or len(pre.t)!=3:
                raise ArithmeticError("missing transfer surface")
            rows = [self.measure(s,z) for s,z in zip(pre.t,pre.y.T,strict=True)]
            t = pre.t_events[0][0]
            y = pre.y_events[0][0].copy()
            before = self.measure(t,y)
            v = self.fields(y)[1]
            mean = v.mean()
            if mean>=0 or not 0<transfer<(P*mean)**2:
                raise ValueError("insufficient kinetic energy")
            v -= mean+sqrt(mean**2-transfer/P**2)
            self.hard_comoving = transfer*exp(4*y[-4])
            if abs(self.measure(t,y)["energy"]-before["energy"])>2.e-14:
                raise ArithmeticError("transfer lost energy")
            times = [t,32000]
            stop.terminal = 1
        sol = self.solve(y,times,rtol,[turn,stop])
        if sol.status!=1 or len(sol.t_events[0])!=1 or len(sol.t)!=len(times)-1:
            raise ArithmeticError("unexpected first excursion")
        mid = self.measure(sol.t_events[0][0],sol.y_events[0][0])
        t = sol.t_events[1][-1]
        end = sol.y_events[1][-1]
        rows.extend(self.measure(s,z) for s,z in zip(sol.t,sol.y.T,strict=True))
        rows.extend([mid,self.measure(t,end)])
        return rows,end

    def pulse(self,initial,t,offsets,rtol):
        y = remesh(initial,self.n)
        sol = self.solve(y,t+np.array(offsets),rtol)
        return [self.measure(s,z) for s,z in zip(sol.t,sol.y.T,strict=True)]
