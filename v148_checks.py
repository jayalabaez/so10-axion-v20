"""Numerical controls for the V148 two-volume experiment."""

import mpmath as mp

from v146_supergravity import N, TUNE, real
from v146_vacuum_checks import fmt
from v147_vacuum_checks import gauge_check, scales
from v147_massive_flavors import eigenvalues, hierarchy, inertia
from v148_fixed_vacuum import Model, dual_solve, freeze, response, solve, spectrum
from v148_top_forms import power_scan, quantum_test, tower_test


def refit(parent):
    """Keep c=1/2, the two fluxes equal and the V147 running scales fixed."""
    inputs = dict(fit=parent["fit"],breaking=parent["breaking"].copy())
    target = inputs["fit"]
    params = inputs["breaking"]
    with mp.workdps(82):
        for _ in range(5):
            m = Model(inputs)
            y,s,_,_,_ = dual_solve(m)
            mass,gm,_ = scales(m,y,s)
            factor = real(target["messenger_GeV"])/mass
            scale = real(target["gm_GeV"])/gm
            if max(abs(factor-1),abs(scale-1))<real("1e-12"):
                if gauge_check(m,y,s,target)["max_visible_action_residual"]>=1.e-7:
                    raise ValueError("gauge fit missed tolerance")
                return inputs
            params["bare_mass_GeV"] = float(real(params["bare_mass_GeV"])*factor)
            params["f_GeV2"] = float(m.f*scale*factor)
    raise ValueError("messenger matching did not converge")


def summary(m,y,s,data,blocks):
    values = eigenvalues(blocks)
    rows = hierarchy(m,y,s)
    if (inertia(values)!=[64,0,0] or y[TUNE]!=m.fixed
            or max(row["quark_over_M"] for row in rows)>=1
            or min(row["quark_over_YM"] for row in rows)<=10
            or max(row["auxiliary_over_quark_squared"] for row in rows)>real("1e-9")
            or max(map(abs,data["grad"]))>=real("1e-40")):
        raise ValueError("invalid branch, unstable spectrum or lost fixed c")
    return dict(c=fmt(m.fixed),area_over_reference=fmt(mp.exp(-s["k"]/2)),
                z_offsets=list(map(fmt,y[:2])),positive_zero_negative=inertia(values),
                lightest_mass_GeV=fmt(mp.sqrt(min(values))),
                gauge=gauge_check(m,y,s,m.solution["fit"]),
                hierarchy=[{key:fmt(val) for key,val in row.items()} for row in rows])


def one_volume(inputs,p):
    with mp.workdps(88):
        m = Model(inputs,p=p)
        y,s,data,_,_ = solve(m)
        if abs(m.physical(y,-data["value"]))>=real("1e-40"):
            raise ValueError("single-volume residual")
        result = summary(m,y,s,data,spectrum(m,y,s,data))
        result.update(p=fmt(m.p),lambda_over_f_squared=fmt(-data["value"]))
        return result


def fixed_momenta(inputs,wall,bulk,log_scale=0):
    """Solve the ordinary local field equations in a specified rotor sector.

    p=0 makes the differentiated potential the physical potential itself.
    No additional constant is subtracted. A fixed Euler momentum imposes
    no continuous theta variation in this comparison.
    """
    with mp.workdps(88):
        m = Model(inputs,p=0,extra=[(1,wall),(".5",bulk)],log_scale=log_scale)
        y,s,data,_,_ = solve(m)
        result = summary(m,y,s,data,spectrum(m,y,s,data))
        energy = m.physical(y)*m.f**2
        if abs(energy)<real("1e33"):
            raise ValueError("unexpected near cancellation in compact control")
        result.update(momenta=[wall,bulk],log_Q_change=log_scale,
                      vacuum_energy_GeV4=fmt(energy),
                      scalar_curvature_GeV2=fmt(4*energy/m.planck**2),
                      wall_shift_response=fmt(mp.exp(s["k"])),
                      bulk_shift_response=fmt(mp.exp(s["k"]/2)))
        return result


def dual(inputs,c="0.5",ratio="1",log_scale=0,subtract=False,detail=False):
    with mp.workdps(150 if detail else 88):
        m = Model(inputs,c=c,log_scale=log_scale,subtract=subtract)
        y,s,h,it,err = dual_solve(m,ratio,digits=100 if detail else 46)
        frozen,wall,bulk = freeze(m,s,h)
        data = response(frozen,y,s)
        blocks = spectrum(frozen,y,s,data)
        result = summary(frozen,y,s,data,blocks)
        result.update(wall_over_f_squared=fmt(wall),bulk_over_f_squared=fmt(bulk),
                      volume_ratio=fmt(real(ratio)),iterations=it,
                      raw_energy_GeV4=fmt(m.energy(y)*m.f**2),
                      log_Q_change=fmt(real(log_scale)),reference_CW_subtracted=subtract)
        if abs(frozen.physical(y,wall))>real("1e-42"):
            raise ValueError("nonzero curvature source")
        if not detail:
            return result
        if (ratio!="1" or abs(frozen.physical(y,wall))*m.f**2>real("1e-50")
                or err>=real("1e-100")):
            raise ValueError("precision check failed")
        # Matched local shifts in either volume direction are exactly
        # reabsorbed in the continuous ensemble, including the Hessian.
        controls = []
        for q,shift in (("0.5","1e25"),("1","-1e25")):
            shifted,_,_ = freeze(m,s,h)
            # Evaluate the actual translated action below. Keep the bulk
            # term for a bulk shift, or move the wall coefficient otherwise.
            shifted.extra = [(real(".5"),bulk-(real(shift) if q=="0.5" else 0)),
                             (real(q),real(shift))]
            adjusted = wall-(real(shift) if q=="1" else 0)
            trial = response(shifted,y,s)
            controls.append(dict(power=float(q),shift_GeV4=fmt(real(shift)*m.f**2)))
            if (abs(shifted.physical(y,adjusted))*m.f**2>real("1e-50")
                    or mp.norm(trial["grad"]-data["grad"])>real("1e-90")
                    or mp.norm(trial["hessian"]-data["hessian"])>real("1e-90")
                    or abs(trial["transverse_shift"]-data["transverse_shift"])>real("1e-90")):
                raise ValueError("volume shift failed")
        n = y[N[0]]
        log_coefficient = (m.h**2+m.nmess*m.k**2*n**2)/(16*mp.pi**2)
        result.update(
            normalized_stationarity_residual_below="1e-100",
            absolute_curvature_source_GeV4_below="1e-50",working_precision=150,
            local_shifts=controls,
            coefficients_wall_bulk=[mp.nstr(v,110) for v in (wall,bulk)],
            coordinates=[mp.nstr(v,110) for v in y[:TUNE]],
            spectrum_GeV2={k:dict(multiplicity=n,eigenvalues=list(map(fmt,vals)))
                           for k,(n,vals) in blocks.items()},
            normalized_CW_log_coefficient=fmt(-log_coefficient),
            CW_log_change_at_old_fields_GeV4=fmt(-mp.exp(s["k"])*s["logs"][m.site]
                                                 *log_coefficient*m.f**2),
            compact=quantum_test(m,wall,bulk,log_coefficient),
            instability=power_scan(m,y,s,h,data),tower=tower_test(m,y,s,h,data))
        return result
