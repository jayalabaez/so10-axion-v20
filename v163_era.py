"""Analytic duration bounds for a conventional era with either sign of charge."""

from math import log,sqrt

from v163_action import principal


def certificate():
    # Envelope E=2 gamma - (rho+p)/(M^2 H^2) <= .1, gamma>=1.4 and H>=5h.
    eps,gamma = .1,1.4
    bmax = 6/5**2
    slope2 = 1.5
    zmax = 2.1
    lo,hi = -1.1,.7
    # F>0 implies z+E-z^2/2 > Y^2+zv+lambda^2 z^2.
    # For small z use RHS >= 3Y^2/4. For large z use RHS >= z(2|v|+v).
    neg_small = -sqrt(4*slope2*(.4+eps)/3)
    pos_small = sqrt(slope2*(.15+eps))  # v>=0
    def neg_large(z):
        return -1+z/2-eps/z
    pos_large = (1-.15/2+eps/.15)/3
    if not (1+sqrt(1+2*eps)<zmax and min(neg_small,neg_large(.4))>lo
            and max(pos_small,pos_large)<hi):
        raise ArithmeticError("slope envelope failed")
    # r=B/(H*C). r'/r=gamma-v. The q<=0 proof also uses 1+q>0.
    rate = gamma-hi
    nonpositive = log((3+hi)/(3+lo))/rate
    # Positive q forces r > 3+v-1.5 z. Split at z=.5.
    edge = .5
    lower = 3+lo-1.5*edge
    upper = 3+hi
    small = log(upper/lower)/rate
    # A large solution cannot cross the excluded band between .5 and .94.
    large_floor = .94
    if not ((3+lo-bmax/edge)/1.5>large_floor>edge
            and neg_large(large_floor)>-.64 and rate>0):
        raise ArithmeticError("positive charge gap failed")
    large = log(zmax/large_floor)/(gamma-.64)
    return dict(residual_max=eps,gamma_min=gamma,b_upper=bmax,max_lambda_squared=slope2,
                v_lower=lo,v_upper=hi,z_upper=zmax,z_large_lower=large_floor,
                nonpositive_N=nonpositive,positive_small_N=small,positive_large_N=large,
                maximum_N=max(nonpositive,small,large))


def reference():
    # Two idealized intervals. Only density ratios enter.
    ratios = [.315/.685*6**3,1.e6]
    spans = [log(51/6),log(10)]
    return [dict(n=n,minimum_u=sqrt(1+r),minimum_gamma=n*r/(2*(1+r)),duration_N=N)
            for n,r,N in zip((3,4),ratios,spans,strict=True)]


def audit():
    limit = certificate()
    examples = reference()
    if not all(x["minimum_gamma"]>limit["gamma_min"] and x["minimum_u"]>=5
               and x["duration_N"]>limit["maximum_N"] for x in examples):
        raise ArithmeticError("benchmark no longer excluded")
    # Unlike V162, high expansion need not imply negative kinetic energy
    # at an isolated point. These are local algebraic data, not a trajectory.
    point = principal(.01,.5,0,.03,1.5,3.)
    if not point["healthy"]:
        raise ArithmeticError("instantaneous control")
    return dict(bounds=limit,examples=examples,instantaneous=point)
