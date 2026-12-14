"""A tuned one-field low-scale inflection model. All energies in GeV."""

from math import asinh, cosh, exp, log, pi, sinh, sqrt

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, root

from v152_thermal_history import MPL
from v155_reheating import H_INITIAL, INFLATON_MASS, history, T_END


H0 = H_INITIAL
MASS = INFLATON_MASS
V0 = 3*(MPL*H0)**2
P = 8
V = P*sqrt(2*V0)/MASS
PIVOT = .05*1.973269804e-16/3.08567758149e22
AS = exp(3.044)*1.e-10
NS = .9649


def matching(bath):
    n = history(bath,1000.)[0][-1]
    g = bath.eos(T_END)[1]*45/(2*pi*pi)
    today = 2.7255*8.617333262e-14
    redshift = log(T_END/today)+log(g/3.91)/3
    return dict(post_inflation_efolds=n,post_bath_efolds=redshift,
                pivot_efolds=log(H0/PIVOT)-n-redshift)


class Shelf:
    """V0 W², with two dimensionful coefficients chosen by a CMB fit."""
    def __init__(self,alpha,beta):
        self.alpha,self.beta = alpha,beta
        self.c = 1-(alpha*V+beta*V**3/3)/(2*MPL**2)

    def shape(self,u):
        """W, W_u and W_uu for u=phi/V."""
        a,b = self.alpha*V/(2*MPL**2),self.beta*V**3/(6*MPL**2)
        return (1-a*u-b*u**3-self.c*u**P,-a-3*b*u*u-P*self.c*u**(P-1),
                -6*b*u-P*(P-1)*self.c*u**(P-2))

    def background(self,phi,speed):
        w,du,d2 = self.shape(phi/V)
        eps = .5*(speed/MPL)**2
        grad = -2*MPL**2*du/(V*w)
        eta = 2*(MPL/V)**2*(d2/w+(du/w)**2)
        return eps,(3-eps)*(grad-speed),H0*w/sqrt(1-eps/3),eta

    def pivot(self,efolds,start=-9.):
        """Integrate in asinh(phi/GeV) through the rapid end of inflation."""
        def rhs(t,z):
            speed = exp(z[1])
            _,acc,_,_ = self.background(sinh(t),speed)
            dt = cosh(t)/speed
            return [dt,dt*acc/speed]
        def end(_,z):
            return z[1]-log(sqrt(2)*MPL)
        end.terminal = True
        end.direction = 1
        w,d,_ = self.shape(start/V)
        initial = -2*MPL**2*d/(V*w)
        sol = solve_ivp(rhs,[asinh(start),asinh(.88*V)],[0.,log(initial)],
                        events=end,dense_output=True,method="DOP853",max_step=.075,
                        rtol=2.e-11,atol=2.e-12)
        if sol.status!=1:
            raise ArithmeticError("epsilon_H did not reach one")
        n = sol.y[0,-1]-efolds
        if n<8:
            raise ValueError("insufficient subhorizon history")
        t = brentq(lambda s:sol.sol(s)[0]-n,sol.t[0],sol.t[-1])
        phi,speed = sinh(t),exp(sol.sol(t)[1])
        end_phi = sinh(sol.t[-1])
        end_h = self.background(end_phi,sqrt(2)*MPL)[2]
        return phi,speed,end_phi,end_h,sol.y[0,-1],sol,n

    def spectrum(self,efolds,depth=5.,stop=7.,start=-9.,dk=.08):
        phi,speed,end_phi,end_h,total,sol,n = self.pivot(efolds,start)
        eps,_,hp,_ = self.background(phi,speed)
        # Start each Fourier mode at the same k/(aH) up to negligible
        # corrections. Integrate sqrt(2k) times the Mukhanov variable.
        offsets = np.array([-dk,0.,dk])
        t0 = [brentq(lambda s:sol.sol(s)[0]-n-d+depth,sol.t[0],sol.t[-1])
              for d in offsets]
        pos = np.sinh(t0)
        rate = np.exp(sol.sol(t0)[1])
        y0 = exp(depth)
        initial = np.vstack((pos,rate,np.full(3,1+1j/y0),np.full(3,1-1j*y0+1j/y0)))
        def rhs(elapsed,state):
            field,velocity,v,vn = state.reshape(4,3)
            field,velocity = field.real,velocity.real
            w,d,d2 = self.shape(field/V)
            e = .5*(velocity/MPL)**2
            accel = (3-e)*(-2*MPL**2*d/(V*w)-velocity)
            h = H0*w/np.sqrt(1-e/3)
            y = exp(-elapsed)*hp/h
            eta = 2*(MPL/V)**2*(d2/w+(d/w)**2)
            pump = 2-e-(3-e)*eta+2*e*(3-e+2*accel/velocity)
            return np.concatenate((velocity,accel,vn,-(1-e)*vn+(pump-y*y)*v))
        modes = solve_ivp(rhs,[-depth,stop],initial.ravel(),method="DOP853",
                          rtol=2.e-10,atol=1.e-12)
        if not modes.success:
            raise ArithmeticError("scalar integration failed")
        _,velocity,v,_ = modes.y[:,-1].reshape(4,3)
        power = (hp*exp(-stop)*abs(v)/(2*pi*velocity.real))**2
        ns = 1+log(power[2]/power[0])/(2*dk)
        running = log(power[2]*power[0]/power[1]**2)/dk**2
        return dict(phi_star_GeV=phi,velocity_GeV=speed,phi_end_GeV=end_phi,
                    H_end_GeV=end_h,total_efolds=total,epsilon_H=eps,
                    As=power[1],ns=ns,running=running,
                    tensor_ratio_leading=2*(hp/(pi*MPL))**2/power[1],
                    classical_to_quantum=2*pi*speed/hp)


def fit(bath):
    match = matching(bath)
    n = match["pivot_efolds"]
    def error(z):
        s = Shelf(*np.exp(z)).spectrum(n)
        return [log(s["As"]/AS),10*(s["ns"]-NS)]
    sol = root(error,np.log([.33,.0055]),options={"eps":1.e-10})
    if max(abs(sol.fun))>1.e-6:
        raise ArithmeticError("pivot fit failed")
    m = Shelf(*np.exp(sol.x))
    s = m.spectrum(n)
    control = m.spectrum(n,depth=6.,stop=8.,dk=.04,start=-11.)
    mass = sqrt(2*V0)*abs(m.shape(1.)[1])/V
    simple = MASS**2*n*n/(24*pi*pi*MPL**2)
    return m,dict(matching=match,V0_GeV4=V0,minimum_GeV=V,mass_GeV=mass,
                  alpha_GeV=m.alpha,beta_inverse_GeV=m.beta,power=P,coefficient=m.c,
                  pivot=s,refined=control,simple_plateau_As=simple,
                  slope_GeV3=-3*H0**2*m.alpha,
                  unprotected_mass_ratio=(.21/H0)**2/3)
