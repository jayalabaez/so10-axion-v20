"""Stationary point, linear modes and a conditional quantum naturalness test."""

from math import pi,sqrt

import sympy as sp

from v163_action import zero,principal


def linear():
    # Perturb the exponential example with U=3 w^2/2 about w=-1/2.
    # h=M=1 in the linear equations. q is the dimensionless charge amplitude.
    w,y,a,q,e,n,l = sp.symbols("w y a q e n l")
    du = q-l*(3*w+y)/3
    up = -3*q-l*(3*y+a)/3
    sd = 2*up+n*e/3+3*q+l*y
    chi = a+3*y+3*w+l*(sd+3*du+3*l*w)
    k = 1-2*l**2/3
    zero(chi-k*(a+3*y)-3*w-l*n*e/3)
    amplitude = -l*n/(3*(3+k*n*(n-3)))
    zero(chi.subs({a:n*n*amplitude*e,y:-n*amplitude*e,w:amplitude*e}))
    transfer = sp.factor(6*du.subs({w:amplitude*e,y:-n*amplitude*e,q:0})/e)
    zero(transfer+2*l*l*n*(n-3)/(3*(3+k*n*(n-3))))
    examples = [transfer.subs({n:t,l:sp.Rational(1,2)}) for t in (3,4)]
    if examples!=[0,-sp.Rational(2,19)]:
        raise ArithmeticError("fluid response changed")
    return [float(v) for v in examples]


def loop(m,h):
    # One real massive spectator with mass^2=m^2+g (chi-chi0)^2.
    d,g,Q,M = sp.symbols("d g Q M",positive=True)
    t = M*M+g*d*d
    V = t*t*(sp.log(t/(Q*Q))-sp.Rational(3,2))/(64*sp.pi**2)
    zero(sp.diff(V,d).subs(d,0),sp.diff(V,d,2).subs(d,0)
         -g*M**2*(sp.log(M**2/Q**2)-1)/(16*sp.pi**2))
    limit = 3*h*h*16*pi*pi/(m*m)
    return dict(mass_GeV=m,tree_curvature_GeV2=3*h*h,matching_GeV=m,
                correction_per_coupling_GeV2=-m*m/(16*pi*pi),equal_size_coupling=limit)


def audit(parent):
    t = parent["thresholds"]
    h,M = t["h_GeV"],t["planck_GeV"]
    late = principal(1.,.5,0.,3.,0.,0.)
    alpha = 1-2*.5**2/3
    if (not late["healthy"] or abs(late["speed_squared"]-.2)>1.e-10
            or abs(3*M**2*h**2/t["reference_GeV4"]-1)>1.e-8):
        raise ArithmeticError("late vacuum or inherited scale failed")
    shifts = [dict(source=row["name"],delta_s=-row["energy_GeV4"]/t["reference_GeV4"])
              for row in t["rows"]]
    return dict(h_GeV=h,planck_GeV=M,B_GeV4=t["reference_GeV4"],C0_GeV3=M*M*h,
                mass_GeV=sqrt(3)*h,w0=-.5,shifted_s=.875,late=late,fluid_response=linear(),
                shifts=shifts,linear_modes=dict(charge=-3,real=-1.5,imaginary=sqrt(3/alpha-2.25)),
                loop=loop(10000,h))
