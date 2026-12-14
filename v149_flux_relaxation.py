"""Test compact wall momenta and thin-wall discharge, with the bulk fixed."""

import mpmath as mp

from v146_supergravity import real
from v146_vacuum_checks import fmt
from v147_massive_flavors import inertia, eigenvalues
from v148_top_forms import compact_step
from v149_corrected_vacuum import Corrected, solve, spectrum


def bounce(outside,drop,tension,planck):
    """Signed Euclidean caps. outside, drop are energy densities in GeV^4."""
    if min(outside,drop,tension,planck)<=0:
        raise ValueError("need a de Sitter parent and a downward step")
    s = 3*tension**2/(4*planck**2*drop)
    x = outside/drop
    d = mp.sqrt((1-s)**2+4*s*x)
    radius = 3*tension/(drop*d)
    # Rationalize the small difference d+1-s for a tiny parent energy.
    plus = d+1-s if s<=1 else 4*s*x/(d+s-1)
    action = 2*mp.pi**2*radius**3*tension*d**2/((d+1+s)*plus)
    return dict(B=action,radius=radius,s=s,outer=(1-s)/d,inner=(1+s)/d)


def transition(outside,drop,tension,planck):
    params = bounce(outside,drop,tension,planck)
    return dict(B=fmt(params["B"]),s=fmt(params["s"]),
                radius_inverse_GeV=fmt(params["radius"]),
                outer_cap_sign=int(mp.sign(params["outer"])))


def branch(inp,wall,seed=None,digits=52):
    m,y,s,data,_,_ = solve(Corrected(inp,wall=wall),initial=seed,digits=digits)
    value = m.physical(y)*m.f**2
    if abs(data["value"]*m.f**2-value)>mp.mpf("1e-56"):
        raise ValueError("independent vacuum energy evaluation failed")
    return value,eigenvalues(spectrum(m,y,s,data))


def flux_trial(inp,depth=174):
    """The grid examples are numerical diagnostics, not predicted energies."""
    with mp.workdps(146):
        m,y,s,_,wall,_ = solve(Corrected(inp),digits=100)
        if abs(m.physical(y,wall))*m.f**2>real("1e-57") or not -mp.mpf(1)/3<wall<0:
            raise ValueError("wrong reference ground state")
        # The same f, couplings and fixed c enter every charge sector.
        fraction = compact_step(depth)
        step = mp.mpf(fraction.numerator)/fraction.denominator
        nearest = int(mp.ceil(wall/step))
        values,inertias = [],[]
        for offset in (-1,0,1):
            v,eig = branch(inp,(nearest+offset)*step,y,95)
            if inertia(eig)!=[64,0,0]:
                raise ValueError("lost the local scalar minimum")
            values.append(v)
            inertias.append(inertia(eig))
        after,target,before = values
        if not after<0<target<before or target>real("1e-47"):
            raise ValueError("wrong sign or insufficient grid density")
        incoming,outgoing = before-target,target-after
        sample = []
        for name,tension in (("drop_to_three_quarters",incoming**mp.mpf(".75")),
                             ("supercritical",mp.sqrt(8*m.planck**2*incoming/3))):
            sample.append(dict(law=name,tension_GeV3=fmt(tension),
                               arrival=transition(before,incoming,tension,m.planck),
                               departure=transition(target,outgoing,tension,m.planck)))
        coarse = []
        for w in (mp.mpf(0),-mp.mpf(1)/3,-mp.mpf(1)):
            v,eig = branch(inp,w)
            coarse.append(dict(wall=fmt(w),energy_GeV4=fmt(v),
                               positive_zero_negative=inertia(eig),
                               lightest_mass_GeV=fmt(mp.sqrt(min(eig)))))
        # No last-step quenching at a moderate action for approximately
        # constant drops up to f². See the proof in the audit.
        lower = mp.pi**2*m.planck**4/m.f**2
        # Recompute the vacua across the original V148 target at unchanged
        # input couplings, then switch on the V149 winding interaction.
        _,old_y,_,_,old_wall,_ = solve(Corrected(inp,strength=0),digits=65)
        changed,_ = branch(inp,old_wall,old_y)
        return dict(continuous_wall=fmt(wall),reference_c=fmt(m.fixed),
                    no_winding_wall=fmt(old_wall),old_wall_with_winding_GeV4=fmt(changed),
                    coarse=coarse,depth=depth,wall_step_GeV4=fmt(step*m.f**2),
                    displacement_steps=fmt(abs(wall-old_wall)/step),
                    formal_adjacent_energies_GeV4=list(map(fmt,values)),
                    adjacent_inertias=inertias,
                    incoming_drop_GeV4=fmt(incoming),outgoing_drop_GeV4=fmt(outgoing),
                    samples=sample,supercritical_B_lower_bound=fmt(lower),
                    s_upper_at_B_1000=fmt(mp.sqrt(1000/lower)),
                    physical_target_resolved=False,automatic_selection_established=False)
