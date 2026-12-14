"""V154. Late singlet disappearance and the independent goldstino budget."""

from math import exp, pi, sqrt

import numpy as np
from scipy.integrate import quad
from scipy.special import kve, zeta

from v152_thermal_history import GSTAR, MPL


HBAR_GEV_S = 6.582119569e-25
ENTROPY = 2*pi**2*GSTAR/45
RAD = sqrt(pi**2*GSTAR/90)/MPL


def sources(z,mass,width):
    """Upper integral of inverse reactions from z to infinity in n/T^3."""
    # K_2(z) <= exp(-z+2/z) sqrt(pi/(2z)) from cosh u >= 1+u²/2.
    phi = 8*z*z*sqrt(pi/(2*z))*exp(-z+2/z)/(2*pi*pi)
    cap = 16*sqrt(pi*z)/mass**2
    decay = width*z*phi/(RAD*mass**2)
    pair = mass*cap*phi**2/(RAD*z*z)
    return decay/(1-2.5/z)+pair/(2-1.5/z)


def disappearance(m,parent,rows,yield_at_stop=None):
    """Comparison for a prescribed radiation bath, not a Friedmann solve."""
    late = parent["cooling"]["late"]
    y0 = late["Y_at_stop"] if yield_at_stop is None else yield_at_stop
    mass = rows[0]["mass_GeV"]
    biggest = max(v["mass_GeV"] for v in rows)
    g,h = min(v["width_GeV"] for v in rows),max(v["width_GeV"] for v in rows)
    t0 = .08*m.scale
    dom = (4/3)*mass*y0
    z0,cut,zf = mass/t0,100.,mass/dom
    if not (10<z0<cut<zf and abs(mass/late["mass_GeV"]-1)<1.e-8):
        raise ValueError("late hierarchy changed")
    # Test a bracket on the late direct widths in addition to time dilation.
    slow = .8*g*kve(1,z0)/kve(2,z0)
    h *= 1.2
    # Allow up to ten percent faster expansion. Ignoring any dilution
    # by entropy production is conservative for the residual yield.
    alpha = slow/(2.2*RAD*mass**2)
    q = ENTROPY*y0+sources(z0,mass,h)
    tail = sources(cut,mass,h)
    def upper(z):
        return (q*exp(-alpha*(z*z-cut*cut))+tail)/ENTROPY
    # Mean energy per particle is M K1/K2 + 3T. Use K1/K2 <= 1.
    def ratio(z,y):
        return (4/3)*y*(biggest*z/mass+3)
    peak = min(zf,max(cut,1/sqrt(2*alpha)))
    energy = ((4/3)*q/ENTROPY*(3+biggest*peak/mass*exp(-alpha*(peak**2-cut**2)))
              +ratio(zf,tail/ENTROPY))
    return dict(T_start_GeV=t0,z_start=z0,T_dom_without_decay_GeV=dom,
                T_width_equals_H_GeV=sqrt(g/RAD),
                lifetime_light_s=HBAR_GEV_S/rows[0]["width_GeV"],
                upper_width_over_H_start=h/(RAD*t0**2),
                initial_yield=y0,source_yield_upper=sources(z0,mass,h)/ENTROPY,
                exponent_at_dom=alpha*(zf*zf-cut*cut),residual_yield_upper=upper(zf),
                residual_budget_ratio_upper=upper(zf)*biggest/late["DM_budget_GeV"],
                peak_energy_ratio_upper=energy,
                passes=bool(upper(zf)*biggest<late["DM_budget_GeV"] and energy<1.1**2-1))


def decay_production(m,data,reheat):
    """No initial goldstino. Unbroken, fixed-mass gauge and matter controls."""
    fit = data["top_stop"]
    soft = np.array(fit["soft_masses_squared_TeV2"])
    masses = 1000*np.r_[fit["gaugino_TeV"],np.sqrt(soft[:5]),np.sqrt(soft[7:])]
    counts = [2,6,16,12,6,6,4,2,24,12,12,8,4]
    values = []
    for d,mass in zip(counts,masses):
        width = mass**5/(16*pi*m.f**2)
        moment = quad(lambda z:z**3*kve(1,z)*exp(-z),mass/reheat,np.inf,epsabs=1.e-12)[0]
        values.append(d*width*moment/(2*pi*pi*ENTROPY*RAD*mass**2))
    return dict(T_R_GeV=reheat,yields=values,gauginos=sum(values[:3]),
                sfermions=sum(values[3:]),total=sum(values))


def goldstino(m,data,parent):
    """Test stable longitudinal gravitinos separately from the A,B parity."""
    hier = data["top_stop_joint"]["hidden_hierarchy"]
    masses = [v["gravitino_over_YM"]*v["YM_GeV"] for v in hier]
    if abs(masses[0]/masses[1]-1)>1.e-7:
        raise ValueError("inconsistent gravitino mass")
    mass = masses[0]
    budget = parent["cooling"]["late"]["DM_budget_GeV"]
    thermal = 3*zeta(3)/(2*pi*pi*ENTROPY)
    controls = [decay_production(m,data,t) for t in (1.e3,1.e4,.08*m.scale)]
    for v in controls:
        v["budget_ratio"] = v["total"]*mass/budget
    return dict(mass_GeV=mass,thermal_yield=thermal,allowed_yield=budget/mass,
                thermal_budget_ratio=thermal*mass/budget,
                allowed_fraction_of_thermal=budget/(mass*thermal),
                decay_controls=controls)
