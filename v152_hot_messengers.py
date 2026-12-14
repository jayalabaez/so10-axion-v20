"""Finite-temperature projections of the V151 messenger and singlet fields."""

from math import sqrt

import mpmath as mp
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from scipy.special import roots_legendre

from v151_messenger_escape import Escape
from v152_thermal_functions import gas


class Bath:
    """x=-Re X/sqrt(f), T in units of sqrt(f). Work on 0 <= x <= b/k."""

    def __init__(self,parent):
        with mp.workdps(60):
            e = Escape(parent)
            self.f,self.b,self.k,self.m,self.h = map(float,(e.f,e.b,e.k,e.m,e.h))
            self.zero = self.b/self.k
            self.guard = float(e.guard)
            self.n = e.n
            self.landmarks = {k:float(v) for k,v in e.landmarks().items()}
            self.original = e
            # Interpolate the two independent smooth, monotone V151 functions.
            # Use p² for the infrared continuation to preserve the zero slope.
            x = np.r_[np.linspace(0,1,101),np.geomspace(1,self.zero*1.01,801)[1:]]
            self.ora = CubicSpline(x,[float(e.or_energy(mp.mpf(r))) for r in x],
                                   bc_type=((1,0.),"not-a-knot"))
            p = np.geomspace(self.guard/2*(1-1.e-8),self.b*1.01,801)
            self.gauge = CubicSpline(np.log(p),[float(e.gauge_energy(mp.mpf(v))) for v in p])
        self.scale = sqrt(self.f)

    def baseline(self,x,force=False):
        """The force option returns the derivative, not its negative."""
        p = self.b-self.k*x
        pc = self.guard
        mass = np.where(p<pc,(pc+p*p/pc)/2,p)
        if force:
            return self.ora(x,1)-self.k*self.gauge(np.log(mass),1)*np.minimum(p/pc,1)/mass
        return 1+self.ora(x)+self.gauge(np.log(mass))

    def spectra(self,x,t,screen=0.):
        """Return squared masses and the common logarithmic slope magnitude."""
        pi_a = screen*(self.h*t)**2/4
        for shift,count in ((self.h+pi_a,1),(-self.h+pi_a,1),(0,2)):
            m2 = self.m**2
            h2 = self.h**2
            tr = 2*m2+shift+h2*x*x
            gap = np.sqrt((shift+h2*x*x)**2+4*m2*h2*x*x)
            hi = (tr+gap)/2
            lo = m2*(m2+shift)/hi
            # The fermions are degenerate at x=0. The trace is even there.
            yield count,hi,lo,2*h2*x/np.maximum(gap,1.e-100)

    def singlets(self,x,t,force=False,screen=0.):
        """All four real and four fermionic O'Raifeartaigh degrees."""
        total = np.zeros_like(x,dtype=float)
        for count,hi,lo,slope in self.spectra(x,t,screen):
            f1 = gas(hi/t**2,count==2,force)
            f2 = gas(lo/t**2,count==2,force)
            if force:
                total += count*slope*t*t*(hi*f1-lo*f2)
            else:
                total += count*t**4*(f1+f2)
        return total

    def free_streaming(self,x,t,xd,td,keep_heavy=False,order=120):
        """Singlet energy gradient at fixed comoving occupations from (xd,td).

        If only the light eigenstates decouple, the heavy ones still track
        equilibrium. Assume adiabatic eigenstates and constant entropy degrees.
        """
        x = np.asarray(x,dtype=float)
        if not (0<t<=td and 0<xd) or np.any(x<xd):
            raise ValueError("invalid post-decoupling comparison")
        nodes,w = roots_legendre(order)
        y = 25*(nodes+1)
        weight = 25*w*y*y/(4*np.pi**2)
        total = np.zeros_like(x)
        for now,then in zip(self.spectra(x,t),self.spectra(xd,td)):
            count,hi,lo,slope = now
            def integral(mass,initial):
                den = np.exp(np.sqrt(y*y+initial/td**2))+(1 if count==2 else -1)
                return np.sum((weight/den)/np.sqrt(y*y+mass[...,None]/t**2),axis=-1)
            light = integral(lo,then[2])
            heavy = integral(hi,then[1]) if keep_heavy else gas(hi/t**2,count==2,True)
            total += count*slope*t*t*(hi*heavy-lo*light)
        return total

    def messengers(self,x,t,force=False):
        """Leading degenerate messenger thermal gas on the uncondensed branch."""
        p = self.b-self.k*x
        s = (p/t)**2
        value = 2*self.n*(gas(s,False,force)+gas(s,True,force))
        return -2*self.k*p*t*t*value if force else t**4*value

    def potential(self,x,t,force=False,occupation=1.,log_coeff=0.,screen=0.):
        x = np.asarray(x,dtype=float)
        if t<0 or np.any(x<0) or np.any(x>self.zero+1.e-9):
            raise ValueError("invalid thermal chart")
        if not (0<=occupation<=1 and 0<=screen<=1):
            raise ValueError("invalid singlet weight or screening")
        value = self.baseline(x,force)
        if t>0:
            value = value+self.messengers(x,t,force)
            if occupation:
                value = value+occupation*self.singlets(x,t,force,screen)
            if log_coeff:
                p = self.b-self.k*x
                if np.any(p<max(10*t,self.guard)):
                    raise ValueError("heavy threshold log outside its chart")
                value = value+log_coeff*t**4*(-self.k/p if force else np.log(p/self.b))
        return value

    def roots(self,t,occupation=1.,log_coeff=0.,screen=0.,size=480):
        # Extrema in the neighborhood containing the V151 saddle only.
        x = np.r_[0.,np.geomspace(1.e-9,2,size//2),np.linspace(2,200,size)[1:]]
        args = (t,True,occupation,log_coeff,screen)
        values = self.potential(x,*args)
        roots = []
        for i in np.where((values[:-1]<0)!=(values[1:]<0))[0]:
            r = brentq(lambda v:self.potential(v,*args),x[i],x[i+1],xtol=1.e-12)
            roots.append((r,"min" if values[i]<0 else "max"))
        return roots
