"""Static exchange of a trial even massive mediator on the hexagonal quotient."""

from math import exp, pi, sqrt

import numpy as np
from scipy.special import k0


def green(mass_ratio,shells=24):
    """mass_ratio is mu/(30 M). Delta functions normalized on the quotient."""
    if mass_ratio<=0 or shells<1:
        raise ValueError("need a massive field and at least one shell")
    w = complex(-.5,sqrt(.75))
    p = 1/(1-w)
    ell = 4*pi*mass_ratio/sqrt(3)
    q = np.arange(-shells,shells+1)
    values = ell*abs(p+q[:,None]+q[None,:]*w)
    norm = 3/(2*pi)
    # On shell k=max(|m|,|n|), distance >= k sqrt(3)/2 - |p|.
    # The K0 integral and cosh(t)>=1+t²/2 give a geometric tail.
    start = shells+1
    first = ell*(start*sqrt(.75)-abs(p))
    r = exp(-ell*sqrt(.75))
    tail = norm*sqrt(pi/(2*first))*exp(-first)*8*(start/(1-r)+r/(1-r)**2)
    return dict(mu_over_cutoff=mass_ratio,minimum_distance_times_mu=ell/sqrt(3),
                three_images=3*norm*k0(ell/sqrt(3)),sum=norm*np.sum(k0(values)),
                shells=shells,tail_bound=tail)


def exchange(parent,wall):
    target = parent["consistency"]["coefficient_for_radiation_equality"]
    cases = []
    for mass in (.25,.5,1.):
        row = green(mass)
        d = -row["sum"]/30**2
        row.update(d=d,absolute_over_isolated_limit=abs(d)/target)
        row["coupling_product_bound"] = [
            min(-p["contact_interval"][0],p["contact_interval"][1])/abs(d)
            for p in wall["placements"]]
        cases.append(row)
    if cases[-1]["three_images"]/900<=target:
        raise ArithmeticError("revisit separation claim")
    return dict(cases=cases,isolated_limit=target)
