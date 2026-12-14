"""How far can a nonlinear shift-symmetric self-adjusting clock extend the result?"""

import sympy as sp


def identities():
    """Derive the general cubic relations without assuming constant B."""
    x,h,M,u = sp.symbols("x h M u",positive=True)
    B = sp.Function("B")(x)
    # On the connected late-time interval the zero-current equation fixes G_X.
    kx = -B/x**2
    gx = B/(3*h*x**3)
    H,X = u*h,x**2/2
    J = x*kx+6*H*X*gx
    D = kx+x*sp.diff(kx,x)+6*H*x*(gx+x*sp.diff(gx,x)/2)+6*X**2*gx**2/M**2
    F0 = kx+4*h*x*gx-2*X**2*gx**2/M**2
    eta = x*sp.diff(B,x)/B
    beta = B/(6*M**2*h**2)
    equations = (x*J-B*(u-1),x**2*D-B*((u-1)*(eta-1)+beta),
                 3*x**2*F0-B*(1-beta))
    if any(sp.factor(v)!=0 for v in equations):
        raise ArithmeticError("nonlinear current or sound coefficients disagree")
    return dict(current=True,kinetic=True,de_sitter_gradient=True)


def shift_box(lo,hi,rlo,rhi):
    """Extrema of u²-1-r-2 beta (u-1), beta in [0,1].

    At beta zero the polynomial is u²-1-r. At beta one it is
    (u-1)²-r. Their union bounds the interpolation at fixed u.
    """
    if not (0<=lo<=hi and 0<=rlo<=rhi):
        raise ValueError("invalid expansion or density range")
    points = (lo,hi,min(hi,max(lo,1)))
    values = [u*u-1-r-2*b*(u-1) for u in points for r in (rlo,rhi) for b in (0,1)]
    return [min(values),max(values)]


def width(lo=3,hi=4,r=10):
    """Upper bound on a continuous interval of vacuum energies, in units of rho_*."""
    if not (2<lo<=hi and r>0):
        raise ValueError("the extension needs a test epoch above twice the late rate")
    path = shift_box(0,hi,0,r)
    epoch = shift_box(lo,hi,r,r)
    slope = 1-1/(lo-1)
    # At the test epoch B_s > slope*B, so int B ds < (B2-B1)/slope.
    cap = 2/slope
    span = (path[1]-path[0])+(epoch[1]-epoch[0])+cap
    return dict(u_min=lo,u_max=hi,density=r,path_box=path,epoch_box=epoch,
                minimum_log_slope=slope,interior_cap=cap,maximum_span=span)


def example(n,u=3):
    # U = const + B0 exp(n*s)/n, B0>0. Positive n and 0<beta<1.
    if n<=0:
        raise ValueError("the exponential test uses a positive exponent")
    return dict(exponent=n,maximum_late_span=2/n,
                infimum_kinetic_at_epoch=(u-1)*(n-1),
                supremum_kinetic_at_epoch=(u-1)*(n-1)+1)


def audit(target,largest_shift):
    bound = width()
    alternatives = [width(2.5,5,10),width(3,10,10)]
    if bound["maximum_span"]!=41 or largest_shift<=target*bound["maximum_span"]:
        raise ArithmeticError("review the connected family exclusion")
    return dict(identities=identities(),benchmark=bound,alternatives=alternatives,
                maximum_GeV4=target*bound["maximum_span"],
                required_to_allowed=largest_shift/(target*bound["maximum_span"]),
                trials=[example(n) for n in (.01,.5,1,2)])
