"""Conditional two-body widths in a real pseudoscalar wall EFT."""

from math import pi, sqrt

from scipy.optimize import brentq

from v155_reheating import INFLATON_MASS, H_INITIAL
from v152_thermal_history import MPL


def light_state(mass,mp,epsilon):
    """Light eigenvalue and kinetic-normalized (inflaton,p) eigenvector."""
    if not 0<mass<mp or abs(epsilon)>=1:
        raise ValueError("need positive kinetic form and heavier pseudoscalar")
    a,b = mass**2,mp**2
    eig = 2*a*b/(a+b+sqrt((b-a)**2+4*epsilon**2*a*b))
    ratio = epsilon*eig/(b-eig)
    amplitude = 1/sqrt(1+2*epsilon*ratio+ratio**2)
    return sqrt(eig),amplitude,ratio*amplitude


def projection(data,v154,bath,c,scale,contact=0.):
    """p couples as i m_p² p GG/(2 sqrt(2) f) plus h.c.

    contact parametrizes an independent on-shell operator in units of
    m_light²/(sqrt(2) f), with the sign defined by the amplitude below.
    """
    m = INFLATON_MASS
    f = data["top_stop_joint"]["f_GeV2"]
    x0 = data["top_stop_joint"]["X_GeV"]
    mp = sqrt(v154["X_response"]["odd_GeV2"])
    eps = sqrt(2)*x0*c/scale
    mass,a,p = light_state(m,mp,eps)
    gauge = mass**3*a*a/(64*pi*scale**2)
    effective = p*mp**2/mass**2+contact*a
    gold = mass**5*effective**2/(32*pi*f*f)
    return dict(current=c,contact=contact,scale_GeV=scale,kinetic_mixing=eps,
                p_component=p,light_GeV=mass,gauge_width_GeV=gauge,
                goldstino_width_GeV=gold,effective=effective,
                pair_branch=gold/(gauge+gold),total_over_target=(gauge+gold)/bath.hubble(1000.))


def direct(data,v154,v155,bath):
    ref = v155["reheating"]["reference"][1]
    max_b = ref["pair_branch_room"]
    width = bath.hubble(1000.)
    # Calibrate the visible coupling once. Keep it fixed across all controls.
    scale = sqrt(INFLATON_MASS**3/(64*pi*width))
    def run(c,d=0.):
        row = projection(data,v154,bath,c,scale,d)
        y = 2*ref["inflaton_number_per_entropy"]*row["pair_branch"]
        row["conditional_yield"] = y
        row["conditional_total_fraction"] = (
            ref["total"]+ref["oscillator"]["two_body_yield_upper"]+y
            )/v155["reheating"]["yield_budget"]
        return row
    threshold = brentq(lambda k:run(k)["pair_branch"]-max_b,0.,100.)
    rows = [run(c) for c in (0.,1.,5.,10.)]+[run(1.,-1.e-5),run(1.,1.e-5)]
    min_contact = brentq(lambda d:run(1.,d)["pair_branch"]-max_b,-.01,0.)
    max_contact = brentq(lambda d:run(1.,d)["pair_branch"]-max_b,0.,.01)
    return dict(visible_scale_GeV=scale,nominal_width_GeV=width,max_branch=max_b,
                max_current_zero_contact=threshold,contact_interval_at_one=[min_contact,max_contact],
                projected=rows,rate_over_H_initial=width/H_INITIAL,
                density_scale_GeV=(3*(MPL*H_INITIAL)**2)**.25)
