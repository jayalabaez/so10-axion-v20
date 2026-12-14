"""High-precision checks for V147, including the visible and no-scale trials."""

from math import log

import mpmath as mp

from v145_messenger_matching import fit, match
from v145_wall_breaking import breaking_certificate, chiral_masses, cw
from v146_supergravity import N, TUNE, X, real
from v146_vacuum_checks import fmt
from v147_wall_geometry import QuarkThreshold, WallModel, solve
from v147_massive_flavors import (eigenvalues, hierarchy, inertia, no_scale_base,
                                 spectrum, transverse)


def scales(m,y,s):
    """Leading gauge-mediation convention including the matter metric."""
    n = y[N[0]]
    hol = mp.sqrt(m.f)*(m.bare+m.k*n*y[X])
    norm = mp.exp(s["k"]/2)
    mess = norm*s["logs"][m.site]*hol
    spurion = m.a*(n*s["af"][X]+y[X]*s["af"][N[0]])
    gm = m.k*m.f*norm*abs(spurion)/hol
    return mess,gm,48+y[0]-2*y[1]


def gauge_check(m,y,s,trial):
    mess,gm,spin = scales(m,y,s)
    residual,_ = match([log(trial["M_GeV"]),log(float(mess)),log(trial["wall_over_M"])],
                       gm=float(gm),counts=trial["counts"],spin_action=float(spin))
    return dict(messenger_GeV=fmt(mess),Lambda_G_GeV=fmt(gm),spin_action=fmt(spin),
                max_visible_action_residual=fmt(max(map(abs,residual))),
                messenger_split_fraction=fmt(gm/mess),
                minimum_AB_mass_squared_rigid_GeV2=fmt(m.f*min(
                    chiral_masses(abs(y[X]),m.h,m.m,-1))))


def refit(original,kappa,quark_loop=False):
    """Refit the three running scales and match f and the bare mass at fixed gm."""
    gm = original["gm_GeV"]
    with mp.workdps(85):
        spin = mp.mpf(48)
        for _ in range(3):
            trial = fit(gm=gm,counts=original["counts"],spin_action=float(spin))
            breaking = breaking_certificate(trial,kappa=kappa)
            before = breaking["bare_mass_GeV"],breaking["f_GeV2"]
            inp = dict(fit=trial,breaking=breaking)
            for _ in range(5):
                m = WallModel(inp)
                y,s,_,_ = solve(m,digits=43)
                if quark_loop:
                    m = QuarkThreshold(inp)
                    y,s,_,_ = solve(m,digits=43,initial=m.from_tree(y))
                mass,scale,spin = scales(m,y,s)
                ratio = real(trial["messenger_GeV"])/mass
                if max(abs(ratio-1),abs(scale/gm-1))<mp.mpf("1e-12"):
                    break
                breaking["bare_mass_GeV"] = float(real(breaking["bare_mass_GeV"])*ratio)
                breaking["f_GeV2"] = float(m.f*real(gm)/scale*ratio)
            check = gauge_check(m,y,s,trial)
            if (trial["within_assumed_window"] and check["max_visible_action_residual"]<1.e-7
                    and max(abs(ratio-1),abs(scale/gm-1))<mp.mpf("1e-12")):
                return inp,dict(bare_mass_change_GeV=fmt(breaking["bare_mass_GeV"]-before[0]),
                                relative_f_change=fmt(breaking["f_GeV2"]/before[1]-1))
    raise ValueError("visible coupling refit failed")


def mixing_scan(m,y,s):
    def masses(x):
        return [transverse(m,y,s,1,True,x,sign) for sign in (1,-1)]

    def crossing(index):
        root = mp.findroot(lambda x:masses(x)[index],("0.002","0.009"),solver="anderson")
        if not 0<root<1 or abs(masses(root)[index])>mp.mpf("1e-45"):
            raise ValueError("lost baryon-driver crossing")
        return fmt(root)

    rows = []
    for ratio in ("0","0.001","0.005","0.01","0.1","1","10"):
        values = masses(ratio)
        rows.append(dict(mixing_over_v3=float(ratio),masses_squared_GeV2=list(map(fmt,values)),
                         negative_real_modes=2*sum(v<0 for v in values)))
    return dict(crossings_over_v3=[crossing(0),crossing(1)],samples=rows)


def check(solution,alpha=(0,0),site=0,detail=False,quark_loop=False):
    with mp.workdps(145 if detail else 85):
        m = WallModel(solution,alpha,site)
        y,s,iterations,err = solve(m,digits=99 if detail else 43)
        threshold = {}
        if quark_loop:
            m = QuarkThreshold(solution,alpha,site)
            initial = m.from_tree(y)
            y,s,iterations,err = solve(m,digits=99 if detail else 43,initial=initial)
            threshold = dict(energy_before_readjustment_GeV4=fmt(m.energy(initial)*m.f**2),
                             relative_c_change=fmt(y[TUNE]/initial[TUNE]-1),
                             driver_metric_leading_log=[fmt(1-(i+2)*mp.log(
                                 abs(m.driver(y,i)[0])**2/((i+2)*m.wall**2))/(16*mp.pi**2))
                                 for i in range(2)])
        blocks = spectrum(m,y,s,1)
        values = eigenvalues(blocks)
        rows = hierarchy(m,y,s)
        if (inertia(values)!=[64,0,0] or min(q["quark_over_YM"] for q in rows)<10
                or max(q["quark_over_M"] for q in rows)>=1
                or max(q["auxiliary_over_quark_squared"] for q in rows)>mp.mpf("1e-9")):
            raise ValueError("failed a projected stability or scale check")
        res = dict(slopes=list(alpha),wall_log=site+1,positive_zero_negative=inertia(values),
                   minimum_mass_GeV=fmt(mp.sqrt(min(values))),iterations=iterations,
                   hierarchy=[{k:fmt(v) for k,v in row.items()} for row in rows],
                   c=fmt(y[TUNE]),gauge=gauge_check(m,y,s,solution["fit"]),**threshold)
        if not detail:
            return res
        energies = []
        for offset in ("-1e-90","0","1e-90"):
            trial = y.copy()
            trial[TUNE] *= 1+real(offset)
            energies.append(m.energy(trial)*m.f**2)
        if not (energies[0]>0>energies[2] and abs(energies[1])<real("1e-50") and err<real("1e-99")):
            raise ValueError("cancellation check failed")
        slope = abs(y[TUNE]*s["du"][TUNE]*mp.exp(s["k"])*m.f**2)
        z = [base+y[i] for i,base in enumerate(m.zref)]
        geometric = [base*s["logs"][i] for i,base in enumerate(m.zref)]
        control = eigenvalues(spectrum(m,y,s,0))
        if inertia(control)!=[60,0,4]:
            raise ValueError("unexpected unmixed control")
        res.update(
            unmixed_positive_zero_negative=inertia(control),mixing=mixing_scan(m,y,s),
            c_high_precision=mp.nstr(y[TUNE],110),
            coordinates_z_offsets_D2_D3_X_P_N_Y_S=[mp.nstr(v,110) for v in y[:TUNE]],
            precision_digits=145,absolute_energy_residual_GeV4_below="1e-50",
            normalized_stationarity_and_energy_residual_below="1e-99",
            relative_c_offsets_1e_minus_90_GeV4=[fmt(energies[0]),fmt(energies[2])],
            dV_dlog_c_abs_GeV4=fmt(slope),precision_for_1e_minus_47=fmt(real("1e-47")/slope),
            gravitino_GeV=fmt(mp.exp(s["k"]/2)*abs(s["w"])*m.f/m.planck),
            actions=[fmt(z[0]-2*z[1]),fmt(z[0]+2*z[1])],
            geometric_t=fmt(mp.sqrt(geometric[0]/(2*geometric[1]))),
            geometric_area=fmt(mp.sqrt(2*geometric[0]*geometric[1])/(2*mp.pi)),
            spectrum_GeV2={key:dict(multiplicity=n,eigenvalues=list(map(fmt,v)))
                           for key,(n,v) in blocks.items()})
        return res


def no_scale_excess(u,zeta,eps=0):
    """k_U g^(-1) k_Ubar - 3 for the neutral field. U in Planck units."""
    h = 1-2*mp.re(u)/mp.sqrt(3)+zeta*abs(u)**4
    dh = -1/mp.sqrt(3)+2*zeta*mp.conj(u)*abs(u)**2
    dk = -3*dh/h+eps*2*mp.re(u)
    g = 3*abs(dh/h)**2-12*zeta*abs(u)**2/h+eps
    if g<=0 or h<=0:
        raise ValueError("invalid neutral-field metric")
    return abs(dk)**2/g-3


def no_scale_trial(solution):
    with mp.workdps(86):
        m,y,s = no_scale_base(solution)
        base = eigenvalues(spectrum(m,y,s,1,no_scale=True))
        grav2 = mp.exp(s["k"])*(m.f/m.planck*s["w"])**2
        extra = [grav2*mp.diff(lambda t:no_scale_excess(unit*t,1),0,2)/2
                 for unit in (1,mp.j)]
        if (inertia(base+extra)!=[64,0,0]
                or max(abs(val/grav2-36) for val in extra)>real("1e-60")):
            raise ValueError("quartic no-scale trial failed")
        # Rigid, frozen-background loop diagnostic. No reference subtraction.
        # The heavy couplings are set in canonical units at the test point.
        aux = mp.sqrt(3*grav2)*m.planck
        bare = real(solution["breaking"]["bare_mass_GeV"])/mp.sqrt(aux)
        loop = lambda x,t:cw(x,t,bare,m.nmess,m.h,m.m,m.k)
        x0 = mp.findroot(lambda x:mp.diff(lambda dx:loop(dx,0),x),(-mp.mpf(".1"),0))
        masses = [aux*mp.diff(lambda dx:loop(x0+dx,0),0,2)/2,
                  aux*mp.diff(lambda dt:loop(x0,dt),0,2)/2]
        eps = real("1e-6")
        shift = no_scale_excess(0,1,eps)*grav2*m.planck**2
        return dict(c=fmt(y[TUNE]),gravitino_GeV=fmt(mp.sqrt(grav2)),F_U_GeV2=fmt(aux),
                    flat_positive_zero_negative=inertia(base+[0,0]),
                    quartic_positive_zero_negative=inertia(base+extra),
                    quartic_minimum_mass_GeV=fmt(mp.sqrt(min(base+extra))),
                    neutral_mass_squared_over_gravitino_squared=[fmt(e/grav2) for e in extra],
                    allowed_metric_change_1e_minus_6_GeV4=fmt(shift),
                    rigid_loop_gradient_at_origin_GeV3=fmt(mp.diff(lambda x:loop(x,0),0)*aux**1.5),
                    rigid_loop_stationary_U_GeV=fmt(x0*mp.sqrt(aux)),
                    rigid_loop_curvatures_GeV2=list(map(fmt,masses)),
                    rigid_loop_at_origin_GeV4=fmt(loop(0,0)*aux**2),
                    rigid_loop_at_stationary_GeV4=fmt(loop(x0,0)*aux**2))
