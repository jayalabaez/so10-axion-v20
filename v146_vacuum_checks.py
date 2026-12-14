"""Precision controls and limits on the local supergravity solutions."""

from math import log

import mpmath as mp

from v145_messenger_matching import fit as gauge_fit,match
from v145_wall_breaking import breaking_certificate
from v146_supergravity import Model,N,P,X,D2,TUNE,real
from v146_minkowski import spectrum,solve


def fmt(value):
    return float(mp.nstr(value,11))


def matching(model,y,state,solution):
    # TeV and messenger scales use the same tree-level spurion convention
    # as V145. Effects of the gravitino on the soft spectrum are omitted.
    fit = solution["fit"]
    n = y[N[0]]
    f_x = state["af"][X]*model.a
    f_n = state["af"][N[0]]*model.a*y[X]
    messenger = (model.bare+model.k*n*y[X])*mp.sqrt(model.f)
    gm = model.k*model.f*abs(n*f_x+f_n)/messenger
    spin_action = 48+y[0]-2*y[1]
    delta = log(float(messenger)/fit["messenger_GeV"])
    residual,_ = match([log(fit["M_GeV"]),log(float(messenger)),log(fit["wall_over_M"])],
                       gm=float(gm),counts=fit["counts"],spin_action=float(spin_action))
    return {
        "messenger_GeV":fmt(messenger),"log_messenger_change":fmt(delta),
        "effective_Lambda_G_GeV":fmt(gm),"max_visible_action_residual":fmt(max(map(abs,residual))),
        "scope":"Hold the V145 fitted scales and coefficients fixed. Reinsert the shifted action and the leading X N spurion into the V145 running. The old matching ratios are frozen. This checks the size of the drift without refitting gauge data or adding supergravity corrections to the soft spectrum.",
    }


def check_solution(solution,alpha,mediator_ratio=20,detail=True):
    with mp.workdps(145):
        model = Model(solution,alpha,mediator_ratio)
        y,state,iterations,error = solve(model,digits=99)
        blocks = spectrum(model,y,state)
        eig = [mass for n,values in blocks.values() for mass in values for _ in range(n)]
        bmin = min(mass for key,(_,values) in blocks.items() if "baryon" in key for mass in values)
        energies = []
        for relative in ("-1e-90","0","1e-90"):
            trial = y.copy()
            trial[TUNE] *= 1+real(relative)
            energies.append(model.energy(trial)*model.f**2)
        if (not energies[0]>0>energies[2] or abs(energies[1])>real("1e-50")
                or error>real("1e-99") or len(eig)!=94):
            raise ValueError("insufficient cancellation, missing modes or failed bracketing")
        z1,z2 = [base+y[i] for i,base in enumerate(model.zref)]
        b,h = z1-2*z2,z1+2*z2
        driver_mass = [y[D2+i]*model.planck/mp.sqrt(i+2) for i in range(2)]
        ratios = [abs(m/v) for m,v in zip(driver_mass,model.v,strict=True)]
        slope = abs(state["du"][TUNE]*mp.exp(state["k"])*y[TUNE]*model.f**2)
        result = {
            "alpha":str(alpha),"mediator_to_v3":mediator_ratio,
            "iterations":iterations,"working_digits":145,"normalized_equation_residual_less_than":"1e-99",
            "absolute_energy_residual_GeV4_less_than":"1e-50",
            "relative_detuning_1e_minus_90_energy_GeV4":[fmt(energies[0]),fmt(energies[2])],
            "c_tadpole":mp.nstr(y[TUNE],110),
            "W_star_GeV3":fmt(model.planck*model.f*y[TUNE]),
            "effective_tadpole_W_at_point_GeV3":fmt(model.planck*model.f*y[TUNE]*y[P[0]]),
            "gravitino_mass_GeV":fmt(mp.exp(state["k"]/2)*abs(state["w"])*model.f/model.planck),
            "absolute_dV_dlog_c_GeV4":fmt(slope),
            "relative_precision_for_illustrative_1e_minus_47_GeV4":fmt(real("1e-47")/slope),
            "bulk_actions":[fmt(b),fmt(h)],"t":fmt(mp.sqrt(z1/(2*z2))),
            "dimensionless_area":fmt(mp.sqrt(2*z1*z2)/(2*mp.pi)),
            "diagonal_driver_GeV":list(map(fmt,driver_mass)),
            "driver_abs_over_strong_scales":list(map(fmt,ratios)),
            "driver_abs_over_M":[fmt(abs(d)/model.M) for d in driver_mass],
            "both_driver_masses_below_strong_scales":bool(max(ratios)<1),
            "X_GeV":fmt(y[X]*mp.sqrt(model.f)),
            "peak_wall_shift_in_wall_units":fmt(max(abs(y[j]-model.start()[j]) for j in range(5,TUNE))),
            "positive_zero_negative":[sum(x>0 for x in eig),sum(x==0 for x in eig),sum(x<0 for x in eig)],
            "smallest_mass_squared_GeV2":fmt(min(eig)),
            "smallest_baryon_block_mass_squared_GeV2":fmt(bmin),
        }
        if detail:
            result.update({
                "coordinates_z_offsets_D2_D3_X_P_N_Y_S":[mp.nstr(x,110) for x in y[:TUNE]],
                "auxiliary_norms_in_f_units":[fmt(abs(state["f"][j])*mp.sqrt(state["a"][j]))
                                             for j in range(TUNE)],
                "spectrum_GeV2":{name:{"multiplicity":n,"eigenvalues":list(map(fmt,values))}
                                 for name,(n,values) in blocks.items()},
                "matching_drift":matching(model,y,state,solution),
            })
        return result


def refit(solution):
    """Repeat the old three-scale fit, then iterate the bare messenger mass."""
    previous = solution["fit"]
    trial = gauge_fit(counts=previous["counts"],gm=previous["gm_GeV"],spin_action=48.)
    adjusted = {"fit":trial,"breaking":breaking_certificate(trial)}
    before = adjusted["breaking"]["bare_mass_GeV"]
    with mp.workdps(85):
        for _ in range(4):
            model = Model(adjusted,1)
            y,state,_,_ = solve(model,digits=44)
            error = (model.bare+model.k*y[X]*y[N[0]])*mp.sqrt(model.f)-real(trial["messenger_GeV"])
            if abs(error)<real("0.01"):
                break
            adjusted["breaking"]["bare_mass_GeV"] = float(real(adjusted["breaking"]["bare_mass_GeV"])-error)
    # Keep the V145 units, subtraction convention and common threshold
    # ratios. The numerical change to S_b at alpha=1 is below 10^(-9).
    result = check_solution(adjusted,1)
    if (not trial["within_assumed_window"] or abs(error)>=0.01
            or result["matching_drift"]["max_visible_action_residual"] >= 1.e-7
            or result["positive_zero_negative"] != [94,0,0]):
        raise ValueError("joint refit failed")
    return {"fit":trial,"input_breaking_sector":{key:adjusted["breaking"][key] for key in
            ("kappa","h","m_over_sqrt_f","f_GeV2","bare_mass_GeV","X_GeV")},
            "bare_mass_adjustment_GeV":round(adjusted["breaking"]["bare_mass_GeV"]-before,6),
            "centered_solution":result,
            "scope":"This is a separate refit of the seven-pair example. Recompute the V145 thresholds at S_b=48, readjust the bare messenger mass for the moving X and N fields, then repeat the energy solve. The old projected threshold ratios and leading gauge-mediation approximation remain assumptions. This restores the numerical gauge tolerance, without claiming physical precision at that level."}


def slope_check(solution):
    # Local slope and the crossing on the alpha < 1 side. This crossing
    # is a validity diagnostic rather than a mass-zero boundary.
    def ratio(alpha):
        model = Model(solution,alpha)
        y,_,_,_ = solve(model,digits=45)
        return y[D2+1]*model.planck/(mp.sqrt(3)*model.v[1])

    with mp.workdps(84):
        eps = mp.mpf("1e-8")
        derivative = (ratio(1+eps)-ratio(1-eps))/(2*eps)
        nominal = ratio(1)
        # A secant correction is sufficient for this nearly linear response.
        def crossing(sign):
            x = 1+(sign-nominal)/derivative
            for _ in range(2):
                x -= (ratio(x)-sign)/derivative
            if abs(ratio(x)-sign)>mp.mpf("1e-10"):
                raise ValueError("driver validity crossing failed")
            return fmt(x)
        return {
            "d_signed_SU3_mass_ratio_d_alpha":fmt(derivative),
            "alpha_at_unit_SU3_mass_ratio":[crossing(-1),crossing(1)],
            "one_tenth_scale_estimated_half_width":fmt(mp.mpf(".1")/abs(derivative)),
            "scope":"Vary the common slope with the same superpotential and retune only the energy coefficient. A quark mass equal to the strong scale marks loss of a small-source expansion. It does not prove a physical instability. Smaller masses give a more conservative test.",
        }
