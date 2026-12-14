"""V153. Radiation histories, scalar pair rates and a late abundance check."""

from math import pi, sqrt

from v152_thermal_history import GSTAR, MPL, hubble
from v153_kinetics import equilibrium, evolve, mb_slope, spectrum
from v153_scalar_pairs import average, vertices


def pair_rates(m):
    rows = []
    t = .75
    for x in (10,20,50,100,200):
        eq,_ = equilibrium(spectrum(m,x)[0],t)
        for idx,v in enumerate(list(vertices(m,x))[1::2]):
            value = average(v,t)
            contact = average(v,t,contact_only=True)
            rows.append(dict(x=x,cp="+" if idx==0 else "-",t=t,rate=value,
                             fraction_of_contact=value/contact,
                             rate_over_H=value*eq[2*idx+1]*t/hubble(m,t)))
    return rows


def late_check(m,row):
    """Stipulated late s-wave envelope. No extrapolation of the hot potential."""
    end = row["final"]
    if row["outcome"]!="inside" or abs(end["t"]-.08)>1.e-10 or not 0<end["x"]<1:
        raise ValueError("require a cold trajectory")
    mass = min(spectrum(m,m.landmarks["false_r"])[0])*m.scale
    z = mass/(end["t"]*m.scale)
    obs = 4.4e-10
    s = (2*pi**2/45)*GSTAR
    y = end["total"]/s
    # Y=n/s. Ignore the positive inverse source to maximize depletion.
    a = s/sqrt(pi**2*GSTAR/90)
    cap = a*MPL/mass*32*sqrt(pi/z)
    floor = 1/(1/y+cap)
    return dict(mass_GeV=mass,z=z,Y_at_stop=y,DM_budget_GeV=obs,
                required_Y=obs/mass,excess_if_conserved=mass*y/obs,
                max_inverse_yield_gain=cap,conditional_Y_floor=floor,
                conditional_excess=mass*floor/obs)


def compact(row,details=False):
    """Round displayed dynamical values to the resolution of the comparison."""
    keys = ("order","mode","gamma","x0","fraction","start","initial","end",
            "pair_scale","outcome","peak_x")
    def sample(s):
        return {k:float(format(float(s[k]),".6g")) for k in ("t","x","total","eq")}
    out = {k:row[k] for k in keys}
    out["peak_x"] = float(format(row["peak_x"],".4g"))
    out["final"] = sample(row["final"])
    if details:
        out["samples"] = [sample(s) for s in row["samples"]]
    return out


def cooling(response,pairs):
    starts = dict(start=.85,x0=.1,end=.08)
    tracks = {}
    stress = []
    for order in ("hard","screened"):
        for mode in ("pairs","decays","equilibrium"):
            row = evolve(response,pairs,order,mode=mode,**starts)
            tracks[order+"_"+mode] = compact(row,True)
            if order=="screened" and mode=="pairs":
                late = late_check(response.m,row)
        for gamma in (.1,10.):
            stress.append(compact(evolve(response,pairs,order,gamma=gamma,**starts)))
        stress.append(compact(evolve(response,pairs,order,fraction=.25,**starts)))
        # V152 prescribed a different point at decoupling. Give it the same
        # dynamics and follow the depleted benchmark into the cold region.
        for fraction in (1.,.25):
            stress.append(compact(evolve(response,pairs,order,fraction=fraction,
                                         end=.08 if fraction==.25 else .55)))
    # Sensitivity to the starting density and to artificially enhanced
    # number-changing reactions, restricted to the hot part of the path.
    for fraction,mult in ((.4,1.),(.41,1.),(.25,1000.),(.25,100000.)):
        stress.append(compact(evolve(response,pairs,"hard",fraction=fraction,pair_scale=mult)))
    if not (tracks["hard_pairs"]["outcome"]=="upper_exit"
            and tracks["screened_pairs"]["outcome"]=="inside"
            and late["conditional_excess"]>1.e6):
        raise ValueError("reassess cooling conclusion")
    m = response.m
    mb_crit = max((m.zero-x)*mb_slope(m,x,.75,0)/.75**4
                  for x in (.002+.2*j for j in range(1000)))
    return dict(tracks=tracks,sensitivity=stress,late=late,pair_rates=pair_rates(m),
                mb_critical_sample_075=mb_crit)
