"""Two-field action, homogeneous constraints and principal scalar matrices."""

import sympy as sp


def zero(*items):
    for item in items:
        if sp.factor(item)!=0:
            raise ArithmeticError(str(sp.factor(item)))


def homogeneous():
    H,x,y,B,C,D,U,x0,V = sp.symbols("H x y B C D U x0 V",positive=True)
    s = sp.log(x/x0)
    # D = C_chi. Integrate -a^3 C dot(s) by parts.
    L = (3*H*C+D*y-B)*s-3*H*C+y**2/2-U-V
    J = sp.diff(L,x)
    energy = sum(v*sp.diff(L,v) for v in (H,x,y))-L
    zero(x*J-(3*H*C+D*y-B),energy-(V+U+y*y/2+B*s+x*J))
    sigma = sp.symbols("sigma",real=True)
    # Use the unintegrated covariant coupling. It has a constant scaling weight zero.
    box = sp.symbols("box")
    clock = -B*s+C*box/x-V
    transformed = clock.subs({x:sp.exp(sigma)*x,box:sp.exp(sigma)*box,V:V-B*sigma})
    zero(sp.expand_log(transformed-clock,force=True))
    sd,yd,dd,ux = sp.symbols("sd yd dd ux")
    # Check the chi equation and clock stress by conservation.
    momentum = sp.diff(L,y)
    force = sp.diff(L,C)*D+sp.diff(L,D)*dd+sp.diff(L,U)*ux
    eq = yd+dd*y*s+D*sd+3*H*momentum-force
    zero(eq-(yd+3*H*y+ux+D*(sd+3*H)))
    drho = B*sd+x*J*(sd-3*H)+y*yd+ux*y
    zero(drho.subs(yd,-3*H*y-ux-D*(sd+3*H))+3*H*(x*J+y*y+D*y-C*sd))
    return dict(rescaling=True,current=True,lapse_energy=True,chi_equation=True,enthalpy=True)


def adm():
    """Unitary gauge. Set M=H=1 locally and keep the lapse until variation.

    The fluid variable is delta psi / dot psi for minimally coupled P(X_psi).
    Its velocity coefficient is enthalpy/sound speed squared. Dust is a limit.
    """
    z,l,Y,b,g,T,w = sp.symbols("z l Y b g T w")
    N,s,r,d,f = sp.symbols("N s r d f")
    # r=dot zeta, d=dot delta chi, f=normalized fluid velocity perturbation.
    S = s-sp.log(N)
    L = (-3*(1+r)**2/N+3*z*(1+r)*(S-1)+l*z*(Y+d)*S
         -N*b*S+(Y+d)**2/(2*N)+T*(f-(N-1))**2/(2*w))
    raw = sp.hessian(L,(r,d,f,N)).subs({N:1,r:0,d:0,f:0})
    # Linear momentum constraint from the shift. The undifferentiated fields
    # multiplying the lapse affect spatial derivatives through the curvature term.
    t = 1/(1-z/2)
    chi,fluid = sp.symbols("chi fluid")
    shift = 2*(r-(N-1))+z*(N-1)-l*z*(s-1)*chi+(Y+l*z*s)*chi+T*fluid
    lapse = sp.solve(shift,N)[0]-1
    zero(lapse-t*(r+(Y+l*z)*chi/2+T*fluid/2))
    A = sp.eye(3).col_join(sp.Matrix([[sp.diff(lapse,r),0,0]]))
    kinetic = A.T*raw*A
    # + (grad zeta)^2 - 2 alpha Laplacian(zeta), alpha=lapse perturbation.
    # Integrating dot(zeta) Laplacian(zeta) differentiates a*t/H.
    tp = sp.diff(t,z)*z*(g+l*Y)
    spatial = sp.Matrix([[2*((1+g)*t+tp-1),-2*sp.diff(lapse,chi),-2*sp.diff(lapse,fluid)],
                         [-2*sp.diff(lapse,chi),1,0],[-2*sp.diff(lapse,fluid),0,T]])
    P = sp.Matrix([[1/t,0,0],[Y+l*z,1,0],[1,0,1]])
    k = (sp.Rational(3,2)-l*l)*z*z-(3*z+l*z*Y-b)
    F = z+2*g-T-Y*Y-l*z*Y-(sp.Rational(1,2)+l*l)*z*z
    zero(*(P.T*kinetic*P-sp.diag(k,1,T/w)),*(P.T*spatial*P-sp.diag(F,1,T)))
    # At C_chi=0 and constant chi reduce to V162 on the background equations.
    u,beta,p = sp.symbols("u beta p")
    gap = 1+beta-u
    prime = (u-1)*(p-6*beta)/(2*u*gap)
    ref = {z:2*beta/u,b:6*beta/u**2,Y:0,l:0,g:-prime/u,T:p/u**2}
    zero((F/k).subs(ref)-(6*beta-p-4*gap-2*gap**2)/(6*gap**2))
    return dict(lapse=True,common_congruence=True,fluid_decoupled=True,single_field_limit=True)


def principal(z,lam,Y,b,gamma,load):
    """Two Schur complements after removing the ordinary and canonical modes."""
    v = lam*Y
    q = z*(3+v)/b-1
    E = 2*gamma-load
    k = (1.5-lam*lam)*z*z-b*q
    F = z+E-Y*Y-z*v-(.5+lam*lam)*z*z
    return dict(kinetic=k,gradient=F,clock_charge=q,healthy=bool(k>0 and F>0),
                speed_squared=F/k if k else None)


def audit():
    return dict(background=homogeneous(),perturbations=adm())
