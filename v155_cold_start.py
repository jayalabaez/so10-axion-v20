"""V155. Cold-start displacement, production totals and budget comparisons."""

from math import pi, sqrt

from scipy.optimize import brentq

from v152_thermal_history import MPL
from v155_reheating import H_INITIAL, INFLATON_MASS, history, slepton, yields


def displacement(parent,bath,tr,hi=H_INITIAL):
    """Energy comparison for a canonical scalar driven by two smooth sources."""
    path = history(bath,tr,hi=hi)
    n = path[0][-1]
    density = 3*(MPL*hi)**2
    mass = sqrt(parent["X_response"]["even_GeV2"])
    messenger = parent["inputs"]["b"]*parent["inputs"]["sqrt_f_GeV"]
    coupling = parent["inputs"]["k"]
    friction = 1.  # illustrative upper bound on non-Hubble damping in GeV
    # Initial condition at the minimum in the pre-existing matter source.
    shift = density/(MPL*mass**2)
    energy = .5*(mass**2+2.25*hi**2)*shift**2
    # sup |a^(3/2) J| + initial absolute value + total variation.
    variation = 3*density*(1/MPL+coupling/(sqrt(2)*messenger))
    epsilon = (.5*hi+1.5*friction*n)/mass
    if epsilon>=1:
        raise ValueError("no oscillator bound")
    drive = variation/mass
    limit = (drive+sqrt(drive**2+2*energy*(1-epsilon)))/(1-epsilon)
    transfer = limit**2*(1+(3*friction*hi+2.25*hi**2)/mass**2)
    entropy = density/(path[5]*INFLATON_MASS)
    return dict(mass_GeV=mass,T_peak_GeV=path[4],initial_shift_GeV=shift,
                canonical_amplitude_upper_GeV=limit/mass,epsilon=epsilon,
                normalized_displacement_upper=limit/(mass*sqrt(2)*parent["inputs"]["sqrt_f_GeV"]),
                two_body_yield_upper=2*transfer/(mass*entropy))


def scan(parent,production):
    bath = production.bath
    budget = parent["goldstino"]["allowed_yield"]
    records = []
    for tr in (500.,1000.,2000.,3000.,5000.,10000.):
        row = yields(production,tr)
        instant = yields(production,tr,True)
        osc = displacement(parent,bath,tr)
        room = budget-row["total"]-osc["two_body_yield_upper"]
        row.update(fraction=row["total"]/budget,instantaneous=instant,
                   instant_fraction=instant["total"]/budget,oscillator=osc,
                   pair_branch_room=max(0.,room/(2*row["inflaton_number_per_entropy"])))
        records.append(row)
    normalization = (bath.spec.f/(sqrt(3)*MPL*parent["goldstino"]["mass_GeV"]))**2
    roots = []
    for instant in (False,True):
        def margin(tr):
            return yields(production,tr,instant)["total"]/budget-1
        roots.append(brentq(margin,1000.,5000.,xtol=.02))
    def alternative(tr):
        row = yields(production,tr)
        return (normalization*(row["decay_total"]+row["scatter_total"])
                +row["nlsp"]["late_yield"])/budget-1
    shifted = brentq(alternative,1000.,5000.,xtol=.02)
    stress = []
    for tr in (500.,1000.,3000.):
        path = history(bath,tr)
        stress.append(dict(TR_GeV=tr,gauge_only=slepton(bath,path,"gauge"),
                           one_injected=slepton(bath,path,cascade=1.)))
    sensitivity = [dict(H_initial_GeV=h,run=yields(production,1000.,hi=h),
                        oscillator=displacement(parent,bath,1000.,h)) for h in (1.e-6,1.e-3)]
    thermodynamics = []
    for tr in (500.,1000.,3000.,10000.,100000.):
        r,s,d = bath.eos(tr)
        thermodynamics.append(dict(T_GeV=tr,g_rho=30*r/pi**2,g_s=45*s/(2*pi*pi),clock=d))
    return dict(yield_budget=budget,h_initial_GeV=H_INITIAL,inflaton_mass_GeV=INFLATON_MASS,
                reference=records,finite_crossing_GeV=roots[0],instant_crossing_GeV=roots[1],
                alternate_rate_factor=normalization,rescaled_crossing_GeV=shifted,
                slepton_controls=stress,start_controls=sensitivity,thermodynamics=thermodynamics)
