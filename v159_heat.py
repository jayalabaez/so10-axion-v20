"""Leading thermal curvatures and a separate test of flavor-sector population."""

from math import exp,log,pi,sqrt

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq,minimize_scalar

from v152_thermal_history import MPL
from v155_reheating import H_INITIAL
from v155_thresholds import Bath,Spectrum
from v156_flavor import pmns


def transition(parent):
    v = parent["vacuum"]
    a,k,u = v["lam"],v["kappa"],v["u_GeV"]
    b = v["M_GeV"]*v["eta"]
    m2 = (v["f_GeV2"]/v["M_GeV"])**2
    dC,dT,*_ = v["central"]["contact"]
    mC,mT = -dC*m2,-dT*m2
    w = k*k/4
    h = a*a+w
    lower = w*b/h
    upper = sqrt(u*u-mT/(2*a*a))
    def theta2(x):
        return x*(2*a*a*(u*u-x*x)-mT)/(h*x-w*b)
    def c_mass(x):
        return mC-mT+k*k*(b-x)**2+w*b*theta2(x)/x
    # Polynomial division of theta²/x gives a linear term and one pole.
    pole = 2*a*a*(u*u-lower**2)-mT
    def derivative(x):
        return 2*k*k*(x-b)-w*b*(2*a*a+pole/(x-lower)**2)/h
    x = brentq(derivative,lower+1.e-5,upper)
    if not pole>0 or c_mass(x)<=0:
        raise ArithmeticError("old sign-preserving branch can become unstable")
    critical = sqrt(2*a*a*u*u/h)
    points = []
    for theta in [0.,5000.,1.e4,critical,1.5e4,2.e4,3.e4,5.e4]:
        def force(z):
            return (2*a*a*(z*z-u*u)+mT+h*theta**2)*z-w*b*theta**2
        z = upper if theta==0 else brentq(force,lower,upper)
        points.append(dict(temperature_GeV=theta,old_T_GeV=-z,
                           old_mass2_GeV2=c_mass(z),
                           new_origin_mass2_GeV2=h*theta**2-2*a*a*u*u,
                           new_abs_C_GeV=sqrt(max(0.,u*u-h*theta**2/(2*a*a)))))
    return dict(h=h,lo_GeV=lower,hi_GeV=upper,pole_GeV2=pole,
                minimum_mass2_GeV2=c_mass(x),minimum_x_GeV=x,
                temperature_at_min_GeV=sqrt(theta2(x)),critical_GeV=critical,points=points)


def portals(parent,v156):
    v = parent["vacuum"]
    nu = parent["neutrinos"]
    old = np.array(nu["real"])+1j*np.array(nu["imag"])
    odd = np.not_equal.outer([1,1,0],[1,1,0])
    scale = v["M_GeV"]
    target = v156["flavor"]
    y = np.asarray(target["masses_eV"])*1.e-9/target["vu_GeV"]
    # Even entries use the tiny eta coefficient directly. Only C has an
    # effective dimension-five operator involving a dynamical flavon.
    desired = pmns().conj()*y[None,:]
    factor = np.where(odd,v["u_GeV"]/scale,v["eta"])
    coefficients = desired/factor
    diagonal = pmns().T@(coefficients*factor)*target["vu_GeV"]*1.e9
    err = np.max(abs(diagonal-np.diag(target["masses_eV"])))
    if err>1.e-13:
        raise ArithmeticError("neutrino fit changed")
    return dict(old_norm2=np.sum(abs(old)**2),new_norm2=np.sum(abs(coefficients[odd])**2),
                coefficient_max=[np.max(abs(coefficients[~odd])),np.max(abs(coefficients[odd]))],
                real=coefficients.real,imag=coefficients.imag,error_eV=err)


def history(bath,M,norm2,vacuum=0.,branch=0.,step=.04,boost=1.):
    """Conditional V155 pressureless history through cooling past 1 TeV.

    Track separate comoving energies for direct injection and the two
    outgoing species together. Both are treated as radiation for this test.
    """
    if not (0<=branch<.1 and norm2>=0 and boost>=0):
        raise ValueError("invalid branch or rate")
    initial = 3*(MPL*H_INITIAL)**2
    rate = bath.hubble(1000.)
    def observe(n,y):
        tau,r,d,p,count = y
        matter = exp(-3*n-tau)
        red = exp(-4*n)
        vis = max(0.,r)*red
        hidden = (d+p)*red
        hub = H_INITIAL*sqrt(matter+vis+hidden+vacuum/initial)
        if vis*initial<=100.:
            return hub,0.,0.,matter
        l = bath.inverse(log(vis*initial))
        return hub,exp(l),1-3*bath.pressure(l)/bath.density(l),matter
    def rhs(n,y):
        H,temp,trace,matter = observe(n,y)
        source = rate/H*matter*exp(4*n)
        # Massless Maxwell-Boltzmann gamma = norm² T^6 / (pi^5 M²).
        gamma = boost*norm2*temp**6/(pi**5*M**2)
        injection = 6*temp*gamma*exp(4*n)/(H*initial)
        fill = boost*norm2*temp**3/(16*pi**3*M**2*H)
        return [rate/H,trace*y[1]+(1-branch)*source-injection,
                branch*source,injection,fill]
    def done(n,y):
        return observe(n,y)[1]-1000.
    done.direction = -1
    done.terminal = True
    sol = solve_ivp(rhs,[0,16],[0.]*5,rtol=2.e-10,atol=[1.e-15,1.e-17,1.e-23,1.e-36,1.e-30],
                    method="DOP853",events=done,dense_output=True,max_step=step)
    if sol.status!=1 or sol.t[-1]<5:
        raise ArithmeticError("no cooling through 1 TeV")
    def sample(n):
        y = sol.sol(n)
        H,T,_,_ = observe(n,y)
        direct,portal = y[2:4]*exp(-4*n)*initial
        return np.array([T,direct+portal,portal,boost*norm2*T**3/(16*pi**3*M**2*H)])
    grid = np.linspace(0,sol.t[-1],241)
    values = np.array([sample(n) for n in grid])
    def peak(j):
        i = int(np.argmax(values[:,j]))
        if values[i,j]==0:
            return 0.
        if i in (0,len(grid)-1):
            return values[i,j]
        result = minimize_scalar(lambda n:-sample(n)[j],bounds=(grid[i-1],grid[i+1]),method="bounded")
        return -result.fun
    peak_vis,hidden,portal,fill = map(peak,range(4))
    return dict(branch=branch,boost=boost,vis_peak_GeV=peak_vis,fill_peak=fill,
                exposure=sol.y[4,-1],N_at_TeV=sol.t[-1],
                portal_peak_GeV4=portal,hidden_peak_GeV4=hidden,
                equivalent_GeV=(30*hidden/(15*pi*pi))**.25)


def calculate(parent,v156,data,delta):
    thermal = transition(parent)
    portal = portals(parent,v156)
    bath = Bath(Spectrum(data))
    M = parent["vacuum"]["M_GeV"]
    def new(**kw):
        return history(bath,M,portal["new_norm2"],**kw)
    old = history(bath,M,portal["old_norm2"],vacuum=parent["vacuum"]["central"]["energy_GeV4"])
    primary = new(vacuum=delta)
    check = new(vacuum=delta,step=.02)
    stress = new(vacuum=delta,boost=1000.)
    crit = thermal["critical_GeV"]
    density = 15*pi**2/30*crit**4
    # At the early peak, relativistic visible and hidden gases provide
    # a separate analytic check of the required energy fraction.
    def error(b):
        return new(branch=b,step=.085)["hidden_peak_GeV4"]/density-1
    bcrit = brentq(error,0.,.005,xtol=1.e-13)
    verify = new(branch=bcrit,step=.02,vacuum=delta)
    width = bath.hubble(1000.)
    npeak = 2*log(8/3)/5
    simple = (3*(MPL*H_INITIAL)**2*(width/H_INITIAL)*(2/5)*
              (exp(-1.5*npeak)-exp(-4*npeak)))
    if abs(verify["equivalent_GeV"]/crit-1)>1.e-5 or abs(bcrit*simple/density-1)>.001:
        raise ArithmeticError("heating threshold checks disagree")
    return dict(thermal=thermal,portal=portal,old=old,primary=primary,refined=check,
                enhanced=stress,critical_density_GeV4=density,required_branch=bcrit,
                analytic_branch=density/simple,at_threshold=verify,
                injection_deficit=density/primary["portal_peak_GeV4"])
