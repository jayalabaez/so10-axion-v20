"""V155. Unbroken MSSM masses, equilibrium bath and decay reaction densities."""

from math import pi

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.special import kv

from v150_soft_flow import CAS
from v152_thermal_history import MPL


# V150 Q,U,D,L,E for family 3 and then families 1,2. Count Weyl components.
MULT = np.array([6,3,3,2,1,12,6,6,4,2])
GAUGE = np.array([2,6,16])
SM = 106.75


class Spectrum:
    def __init__(self,data):
        fit = data["top_stop"]
        self.f = data["top_stop_joint"]["f_GeV2"]
        self.g2 = 8*pi*pi/np.array(fit["gauge_actions"])
        self.gaugino = 1000*np.array(fit["gaugino_TeV"])
        soft = np.array(fit["soft_masses_squared_TeV2"])
        self.sfermion = 1000*np.sqrt(np.r_[soft[:5],soft[7:]])
        tan = fit["tan_beta"]
        self.higgs = 1000*np.sqrt(fit["b_TeV2"]*(tan+1/tan))
        self.mu = 1000*abs(fit["mu_TeV"])
        self.casimir = np.vstack((CAS[:5],CAS[:5]))
        self.mass = np.r_[self.gaugino,self.sfermion,self.higgs,self.mu]
        self.dof = np.r_[GAUGE,2*MULT,4,8]
        self.fermion = np.r_[np.ones(3),np.zeros(11),1].astype(bool)
        if not (self.mu<self.higgs and np.argmin(self.mass)==7):
            raise ValueError("expected a right stau and heavy Higgs above higgsinos")
        # One light and one heavy scalar doublet. The two higgsinos together
        # project onto one light doublet for decay into a light Higgs.
        self.width = self.mass**5/(16*pi*self.f**2)
        self.width[-2] *= (1-(self.mu/self.higgs)**2)**4
        self.width[-1] *= .5


def ideal(z,fermion,orders=14):
    """P/T^4, rho/T^4 and the number density weighted by m/E per T^3."""
    z = np.asarray(z)
    p = np.zeros_like(z,dtype=float)
    d = p.copy()
    for j in range(1,orders+1):
        signs = np.where(fermion,-1.,1.) if j%2==0 else 1.
        p += signs*kv(2,j*z)/j**2
        d += signs*kv(1,j*z)/j
    p *= z*z/(2*pi*pi)
    d *= z*z/(2*pi*pi)
    return p,3*p+z*d,d


def thermal(spectrum,temperatures,orders=14):
    """Treat SM b and lighter fields as relativistic. Smooth W,Z,h,t thresholds."""
    t = np.atleast_1d(temperatures)
    if min(t)<=0:
        raise ValueError("positive T required")
    mass = np.r_[spectrum.mass,80.4,91.2,125.,173.]
    g = np.r_[spectrum.dof,6,3,1,12]
    fermion = np.r_[spectrum.fermion,False,False,False,True]
    p,r,d = ideal(mass[None,:]/t[:,None],fermion,orders)
    pressure = p@g+86.25*pi**2/90
    rho = r@g+86.25*pi**2/30
    emissivity = d[:,:len(spectrum.mass)]*spectrum.dof*spectrum.width/t[:,None]
    # Dimensionless gamma/T^4, grouped by physical sector.
    dec = np.column_stack([emissivity[:,:3].sum(axis=1),emissivity[:,3:13].sum(axis=1),
                           emissivity[:,13:].sum(axis=1)])
    return pressure,rho,dec


class Bath:
    """Invert rho(T) and tabulate pressure and entropy with one mass list."""
    def __init__(self,spectrum,points=481,orders=14):
        self.spec = spectrum
        self.logt = np.linspace(np.log(1.),np.log(1.e7),points)
        p,r,dec = thermal(spectrum,np.exp(self.logt),orders)
        self.pressure = CubicSpline(self.logt,p)
        self.density = CubicSpline(self.logt,r)
        self.decays = CubicSpline(self.logt,dec,axis=0)
        self.inverse = CubicSpline(4*self.logt+np.log(r),self.logt)

    def eos(self,t):
        """Dimensionless rho, s and d log(s)/d log(T) divided by three."""
        l = np.log(t)
        p,r = self.pressure(l),self.density(l)
        s = r+p
        d = 1+(self.density(l,1)+self.pressure(l,1))/(3*s)
        return r,s,d

    def hubble(self,t):
        return np.sqrt(self.density(np.log(t))/3)*t*t/MPL
