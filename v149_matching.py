"""Matching and stability checks for the V149 winding calculation."""

import mpmath as mp

from v146_supergravity import X, real
from v146_vacuum_checks import fmt
from v147_vacuum_checks import gauge_check, scales
from v148_checks import summary
from v148_top_forms import critical_amplitude
from v149_corrected_vacuum import Corrected, solve, spectrum


def fit(parent):
    """Retain c, the matching scales and the V148 gauge targets."""
    inp = dict(fit=parent["fit"],breaking=parent["breaking"].copy())
    goal = inp["fit"]
    with mp.workdps(84):
        for _ in range(6):
            m,y,s,_,_,_ = solve(Corrected(inp),dual=True)
            mass,gm,_ = scales(m,y,s)
            ratio = real(goal["messenger_GeV"])/mass
            scale = real(goal["gm_GeV"])/gm
            if max(abs(ratio-1),abs(scale-1))<real("1e-12"):
                if gauge_check(m,y,s,goal)["max_visible_action_residual"]>=1.e-7:
                    raise ValueError("gauge matching outside tolerance")
                return inp
            breaking = inp["breaking"]
            breaking["bare_mass_GeV"] = float(real(breaking["bare_mass_GeV"])*ratio)
            breaking["f_GeV2"] = float(m.f*scale*ratio)
    raise ValueError("gauge fit failed")


def check(inp,strength=1,kinetic=0,detail=False):
    with mp.workdps(92):
        m,y,s,d,w,b = solve(Corrected(inp,strength=strength,kinetic=kinetic),dual=True,digits=52)
        blocks = spectrum(m,y,s,d)
        result = summary(m,y,s,d,blocks)
        if abs(m.physical(y,w))>real("1e-49"):
            raise ValueError("unbalanced continuous test")
        result.update(strength=fmt(real(strength)),gauge_action_offset=fmt(real(kinetic)),
                      X_GeV=fmt(y[X]*mp.sqrt(m.f)),wall=fmt(w),bulk=fmt(b),
                      winding_in_f_squared=fmt(s["winding"]*mp.exp(s["k"])),
                      winding_GeV4=fmt(s["winding"]*mp.exp(s["k"])*m.f**2),
                      critical_D_power_2=fmt(critical_amplitude(m,y,s,d,2)),
                      critical_D_power_1p5=fmt(critical_amplitude(m,y,s,d,"1.5")))
        if detail:
            result["spectrum_GeV2"] = {key:dict(multiplicity=n,eigenvalues=list(map(fmt,values)))
                                      for key,(n,values) in blocks.items()}
            result["coordinates"] = [mp.nstr(v,30) for v in y]
            result["index_sum"] = fmt(m.index)
        return result


def contact_control(inp):
    """Demonstrate nonuniqueness with a local quadratic insertion.

    At a fixed point each invariant normalized nonzero orbit has three
    times the zero-mode overlap squared. The multiplicity cancels the
    factor of one third in V148's linearized winding response.
    """
    with mp.workdps(55):
        fit_data = inp["fit"]
        side = 4*mp.pi/(mp.sqrt(3)*30*real(fit_data["M_GeV"]))
        area = mp.sqrt(3)*side**2/6
        cutoff = real(fit_data["wall_GeV"])
        soft2 = real(inp["breaking"]["f_GeV2"])**2/(area*cutoff**4)
        z2 = 6*mp.zeta(2)*mp.dirichlet(2,[0,1,-1])
        response = mp.sqrt(3)*z2/(16*mp.pi**3*side**2)
        return dict(reference_side_inverse_GeV=fmt(side),orbifold_area_inverse_GeV2=fmt(area),
                    test_scale_GeV=fmt(cutoff),unit_contact_soft_squared_GeV2=fmt(soft2),
                    derivative_per_real_scalar_GeV2=fmt(response),
                    energy_per_unit_coefficient_GeV4=fmt(response*soft2),
                    included_in_benchmark=False)
