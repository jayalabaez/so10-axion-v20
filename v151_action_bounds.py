"""Flat-space, zero-temperature O(4) action bounds for V151."""

from math import factorial

import mpmath as mp

from v146_supergravity import real
from v149_hexagonal_sum import coefficients


def monotonicity(e):
    """Check caps and the V149 small-t polynomial on its entire used interval."""
    def ell(p):
        return mp.log(8*mp.pi/(mp.sqrt(3)*(e.length*p)**2))
    low,high = ell(3*e.b),ell(e.guard/2)
    c,d = coefficients()
    if not (c[0]>0 and low>0 and high>low):
        raise ValueError("unexpected winding interval")
    pol = [sum(abs(v)*high**(j-order)/factorial(j-order)
               for j,v in enumerate(reversed(d)) if j>=order) for order in range(3)]
    remainder = mp.exp(-low)
    slope_min = c[0]*low+c[1]-remainder*(pol[0]+pol[1])
    slope_abs = abs(c[0])*high+abs(c[1])+remainder*(pol[0]+pol[1])
    curvature_abs = abs(c[0])+remainder*(pol[0]+2*pol[1]+pol[2])
    # For r <= 1 use the Euclidean determinant of the OR pair. The
    # log-ratio derivative has a positive integrand with a uniform floor.
    m,k,h = e.m,e.k,e.h
    w = h*h/(4*m*m)
    y = h*h/m**4
    or_floor = h**4/(24*mp.pi**2*m*m)*(1-2*w*(3+2*y/(1-y)))/(1+w)**3
    # C_mess = n k²/(64 pi²) [2 ln(p²/m²) - sum_j
    # 4 (k/p²)^(2j) / ((2j+2)(2j+1)(2j))]. Bound two log derivatives.
    p = e.b-k
    t = (k/p**2)**2
    gauge_bound = (k/p)**2*(
        e.n*k*k/(64*mp.pi**2)*(4+16*t/(1-t)**2+64*t*(1+t)/(1-t)**3)
        +e.alpha*(2*slope_abs+4*curvature_abs))
    # Z lies between the following bounds everywhere in the radial ball.
    zmin = 1+e.or_energy(0)+e.gauge_energy(e.guard/2)
    zmax = 1+e.or_energy(e.zero)+e.gauge_energy(2*e.b)
    if not (slope_min>0 and or_floor>gauge_bound and 0<e.false<1
            and zmin>0 and zmax*h<m*m and k*zmax<e.guard**2
            and abs(mp.diff(e.origin,e.false))<real("1e-35")):
        raise ValueError("no protected neighborhood for the action bound")
    return dict(ell_interval=[low,high],winding_slope_floor=slope_min,
                OR_curvature_floor=or_floor,other_curvature_bound=gauge_bound,
                Z_lower=zmin,Z_upper_in_ball=zmax)


def intervals(e,step=10):
    """Monotone brackets, not sampling of the minimum at grid points."""
    if step<1 or step>20:
        raise ValueError("use a positive moderate partition width")
    pts = [mp.mpf(1)]
    while pts[-1]<100:
        pts.append(min(real(100),pts[-1]*real("1.08")))
    while pts[-1]<e.valid:
        pts.append(min(e.valid,pts[-1]+step))
    # The CW terms are evaluated with high precision. This numerical pad
    # is not an enclosure of omitted operators or of perturbative errors.
    pad = real("1e-12")
    OR = [e.or_energy(r) for r in pts]
    G = [e.gauge_energy(e.b-e.k*r) for r in pts]
    if min(OR[i+1]-OR[i] for i in range(len(pts)-1))<=0 or min(
            G[i]-G[i+1] for i in range(len(pts)-1))<=0:
        raise ValueError("unexpected shape")
    lam,wall_height = mp.mpf(0),mp.mpf(0)
    first = None
    for i,left in enumerate(pts[:-1]):
        lo = 1+OR[i]+G[i+1]-e.vf-pad
        hi = 1+OR[i+1]+G[i]-e.vf+pad
        if lo<0 and first is None:
            first = left
        lam = max(lam,-lo/(left-e.false)**4)
        wall_height = max(wall_height,hi)
    # Also cover r<1 by convexity and r>guard by monotonicity of the
    # separate pieces, for the messenger-free part of a trial profile.
    wall_height = max(wall_height,e.origin(0)-e.vf+pad,e.origin(1)-e.vf+pad,
                      1+e.or_energy(e.zero)+G[-1]-e.vf+pad)
    if not (lam>0 and first is not None and first>1):
        raise ValueError("inner-field bound failed")
    return dict(interval_count=len(pts)-1,inner_lambda_upper=lam,
                nonnegative_through_r=first,wall_height_upper=wall_height)


def trial(e,wall_height,condensate):
    """Upper bound from maximizing the action along a scale orbit.

    A constant core extends to s=1. X then follows the radial harmonic
    interpolant to s=L. For the restored model the pair turns off in the
    last 0.001 of the core before the X excursion begins.
    """
    center = e.zero if condensate else real(2300)
    q = 2/mp.sqrt(e.k) if condensate else mp.mpf(0)
    inner = real(".999") if condensate else real(1)
    depth = -e.valley(center,q,frozen=True)-real("1e-12")
    height = wall_height+e.wall_cost*center**2
    # Bound the whole pair interpolation by convexity in k q²/4.
    length = ((1+depth/height)*inner**4)**(mp.mpf(1)/6)
    kinetic = 2*(center-e.false)**2/(1-length**-2)
    if condensate:
        kinetic += q*q*(1-inner**4)/(8*(1-inner)**2)
    neg = (depth*inner**4-height*(length**4-inner**4))/4
    if not (depth>0 and length>1 and neg>0):
        raise ValueError("trial profile fails to enclose negative volume")
    return dict(center_r=center,center_q=q,inner=inner,outer=length,
                core_depth_lower=depth,kinetic_over_2pi2=kinetic,minus_volume_over_2pi2_lower=neg,
                scale_upper_in_sqrt_f_units=mp.sqrt(kinetic/(2*neg)),
                action_upper=2*mp.pi**2*kinetic**2/(4*neg))


def bounds(e,step=10):
    signs = monotonicity(e)
    inner = intervals(e,step)
    dist = e.valid-e.false
    def lower(depth):
        return 24/max(inner["inner_lambda_upper"],depth/dist**4)
    # Outside the heavy chart the continued model has nonnegative
    # absolute potential. Also quote a weaker bound if it can go deeper.
    guard_only = trial(e,inner["wall_height_upper"],False)
    restored = trial(e,inner["wall_height_upper"],True)
    result = dict(monotone=signs,partition=inner,action_lower=lower(e.vf),
                  action_lower_depth_10=lower(real(10)),action_lower_depth_1000=lower(real(1000)),
                  heavy_only_trial=guard_only,restored_trial=restored)
    if not (0<result["action_lower"]<min(guard_only["action_upper"],restored["action_upper"])):
        raise ValueError("incompatible action estimates")
    return result
