"""Symbolic identities for a rolling scalar coupled to the expansion rate."""

import sympy as sp


def exact():
    # X = x^2/2, x = phi_dot > 0, B = 6 beta M^2 h^2.
    x,h,M,b,u = sp.symbols("x h M beta u", positive=True)
    p,up,spN,s = sp.symbols("p up spN s", real=True)
    X,H = x*x/2,h*u
    B = 6*b*M**2*h**2
    K,G = -B*sp.log(x),-B/(3*h*x)

    def dx(expr):
        return sp.diff(expr,x)/x

    def check(expr):
        if sp.factor(expr)!=0:
            raise ArithmeticError(sp.factor(expr))

    # The scale in log(x/x0) is set to one for differentiation.
    J = x*dx(K)+6*H*X*dx(G)
    check(J-B*(u-1)/x)
    check(x*J-K-B*(sp.log(x)+u-1))
    # Friedmann derivative and a^3 J constant. No division by u-1.
    eq1 = 2*(u-b)*up-2*b*spN+p
    eq2 = up+(u-1)*(3-spN)
    sol = sp.solve([eq1,eq2],[up,spN],dict=True)[0]
    delta = 1+b-u
    check(sol[up]-(u-1)*(p-6*b)/(2*u*delta))
    check(sol[spN]-3-(p-6*b)/(2*u*delta))
    xdot = H*x*sol[spN]
    # High frequency scalar coefficients after mixing with the metric.
    kin = (dx(K)+2*X*dx(dx(K))+6*H*x*(dx(G)+X*dx(dx(G)))
           +6*X**2*dx(G)**2/M**2)
    grad = (dx(K)+2*dx(G)*(xdot+2*H*x)
            +2*X*dx(dx(G))*xdot-2*X**2*dx(G)**2/M**2)
    check(x*x*kin/B-delta)
    check(grad/kin-(6*b-p-4*delta-2*delta**2)/(6*delta**2))
    check((grad/kin).subs({u:1,p:0})-(1-b)/(3*b))
    check(sp.diff(sol[up],u).subs({u:1,p:0})+3)
    # A nonlinear dependence on the log speed spoils constant-shift screening.
    e,r = sp.symbols("epsilon r",real=True)
    z = 1+e*s
    check((z**2-r-2*b*(s+e*s*s/2))*e-(e-b)*z**2-b+e*r)
    return dict(current=True,density=True,flow=True,kinetic=True,gradient=True,
                attractor_slope=-3,deformation=True)


def point(u,b,p=0):
    """p = -d(rho_external/rho_ref)/d ln a. The kinetic zero is singular."""
    if u<=0 or not 0<b<1:
        raise ValueError("require expansion and the stable de Sitter parameter range")
    gap = 1+b-u
    if not gap:
        raise ValueError("vanishing kinetic term")
    ds = 3+(p-6*b)/(2*u*gap)
    du = (u-1)*(p-6*b)/(2*u*gap)
    c2 = (6*b-p-4*gap-2*gap**2)/(6*gap**2)
    return dict(u=u,beta=b,load=p,kinetic=gap,sound_squared=c2,
                u_prime=du,s_prime=ds,healthy=bool(gap>0 and c2>0))


def audit():
    checks = exact()
    rows = [point(1,b) for b in (.2,.25,.5,.75,.99)]
    if not all(q["healthy"] for q in rows):
        raise ArithmeticError("de Sitter branch changed")
    return dict(identities=checks,examples=rows)
