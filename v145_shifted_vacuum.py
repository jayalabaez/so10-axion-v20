"""Local constrained stability with an explicit choice of gravitational response."""

from math import exp,log

import mpmath as mp
import numpy as np
from scipy.optimize import brentq,root

from v143_quantum_constraints import solve_real


def unpack(m,mediator=None):
    """Keep the target vevs fixed and rematch the bulk action."""
    v = m*np.exp(-np.array([12.,40/3]))
    if mediator is None:
        return v,np.array([48.,80.]),m
    if not v[1] < mediator < m:
        raise ValueError("the mediators must decouple between the hidden and wall thresholds")
    # Two heavy 3+bar3 pairs. Holomorphic decoupling gives
    # Lambda_low^6 = mediator² M⁴ exp(−S_h).
    return v,np.array([48.,80.+2*log(mediator/m)]),mediator


def stationary_data(shifts,actions,v,f):
    """Reduced potential and derivatives in units of v3^4."""
    b,h = actions+shifts
    if not h>b>0:
        raise ValueError("left the positive cone")
    n = np.array([2.,3.])
    c = (v/v[1])**4
    r = np.exp(-shifts/n)
    rminus = np.expm1(-shifts/n)
    u = (f/v[1]**2)**2+np.sum(n*c*rminus**2)
    du = -2*c*r*rminus
    ddu = 2*c*r*(2*r-1)/n
    den = h*h-b*b
    scale = (actions[1]**2-actions[0]**2)/den
    g = np.array([2*b,-2*h])/den
    dg = np.diag([2.,-2.])/den+np.outer(g,g)
    gradient = scale*(du+u*g)
    hessian = scale*(np.diag(ddu)+np.outer(du,g)+np.outer(g,du)+u*(dg+np.outer(g,g)))
    angular = scale*2*c*r/n
    return scale*u,gradient,hessian,angular


def transverse(r,epsilon,n):
    # In unit composite coordinates the two real eigenvalues for each
    # traceless or baryon direction are proportional to these coefficients.
    shear = abs(r-1)/r
    mixing = abs(r-1)/r**(n-1)
    return [1-shear,1+shear],[epsilon-mixing,epsilon+mixing]


def local_test(m,f,mediator=None):
    v,actions,m_b = unpack(m,mediator)
    result = root(lambda z:stationary_data(z,actions,v,f)[1],[0.,0.],
                  jac=lambda z:stationary_data(z,actions,v,f)[2],tol=1.e-11)
    shifts = result.x
    value,grad,real,angular = stationary_data(shifts,actions,v,f)
    eigen = np.linalg.eigvalsh(real)
    if max(abs(grad))>1.e-10 or min(eigen)<=0 or min(angular)<=0:
        raise ValueError("no positive stationary point on the two-action slice")
    area,t = solve_real(*(actions+shifts))
    r = np.exp(-shifts/np.array([2.,3.]))
    eps = (v[1]/m_b)**2
    trans = [transverse(r[0],1,2),transverse(r[1],eps,3)]
    # In either complex baryon pair the lower coefficient occurs twice
    # in real coordinates. The same is true once per complex traceless mode.
    negatives = sum((n*n-1)*sum(x<0 for x in traceless)+2*sum(x<0 for x in baryons)
                    for n,(traceless,baryons) in enumerate(trans,2))
    # Verify the two signs directly, away from roundoff in the angular chart.
    if f>0 and not (r[0]>1>r[1]):
        raise ValueError("unexpected sign of the response")
    def number(x):
        return float(format(x,".10g"))
    return {
        "integrated_mediator_pairs":0 if mediator is None else 2,
        "baryon_suppression_GeV":number(m_b),"v2_v3_GeV":list(map(number,v)),
        "bulk_actions_pre_shift":list(map(number,actions)),
        "delta_actions":list(map(number,shifts)),"rho2_rho3":list(map(number,r)),
        "dimensionless_area":number(area),"t":number(t),
        "positive_energy_GeV4":number(value*v[1]**4),
        "real_action_Hessian_over_v3_fourth":list(map(number,eigen)),
        "phase_Hessian_over_v3_fourth":list(map(number,angular)),
        "traceless_min_coefficients":[number(row[0][0]) for row in trans],
        "baryon_min_coefficients":[number(row[1][0]) for row in trans],
        "epsilon3":number(eps),"SU3_baryon_mixing":number(abs(r[1]-1)/r[1]**2),
        "negative_real_directions_in_composite_and_moduli_block":int(negatives),
        "strict_local_minimum_on_reduced_block":bool(min(min(e) for row in trans for e in row)>0),
    }


def finite_baryon_check(r,epsilon,sign):
    """Independent exact restriction to B=y, Btilde=±y on real y."""
    with mp.workdps(45):
        r,e = mp.mpf(r),mp.mpf(epsilon)
        def energy(y):
            diagonal = (r**3+sign*y*y)**(mp.mpf(1)/3)
            return 3*(diagonal-1)**2+2*e*y*y
        return float(mp.diff(energy,mp.mpf(0),2)/4)


def stability_certificate(fit,breaking):
    m = fit["M_GeV"]
    f = breaking["f_GeV2"]
    v3 = m*exp(-40/3)
    trials = [local_test(m,f),*[local_test(m,f,scale*v3) for scale in (10,20,40,100)]]
    if trials[0]["negative_real_directions_in_composite_and_moduli_block"] != 2:
        raise ValueError("the baseline baryon instability changed")
    chosen = trials[2]
    if not chosen["strict_local_minimum_on_reduced_block"]:
        raise ValueError("the trial deformation failed")
    for trial in trials:
        check = min(finite_baryon_check(trial["rho2_rho3"][1],trial["epsilon3"],s) for s in (-1,1))
        if abs(check-trial["baryon_min_coefficients"][1]) > 2.e-9:
            raise ValueError("the nonlinear baryon check failed")
    critical = brentq(lambda r:local_test(m,f,r*v3)["baryon_min_coefficients"][1],40,100)
    critical_f = brentq(lambda r:local_test(m,r*f,20*v3)["baryon_min_coefficients"][1],1,5)
    return {
        "baseline":trials[0],"mediator_scan":trials[1:],"selected":chosen,
        "first_bracketed_zero_MB_over_v3":round(critical,6),
        "first_bracketed_zero_f_multiplier":round(critical_f,6),
        "regime":"Freeze the massive V141 wall fields at their V143 reference point. Keep the hidden quantum constraints, unit meson driver couplings and the two complex moduli. Take canonical driver metrics and the normalized logarithmic modulus Kähler potential. To leading order retain the common gravitational prefactor multiplying f² and the hidden driver energy. Neglect the tiny OR expectation value divided by the Planck scale, terms suppressed by composite scales over the Planck scale, mediation into the hidden strong sectors and compensating vacuum-energy terms. This tests one gravitational coupling of the breaking energy. Other Kähler couplings need separate checks.",
        "potential":"Let S_i=S_i0+x_i be the positive real instanton actions and θ_i the two phases measured from a minimum. Work in units of v_i² for mesons and v_i^N for baryons. The symmetric solution has dimensionless mesons ρ_i exp(i θ_i/N_i) times the identity, with ρ_i=exp(−x_i/N_i) and zero baryons. For SU(2) this is the two-flavor determinant form of the Pfaffian. The logarithmic metric gives G=(S_h0²−S_b0²)/(S_h²−S_b²). The reduced potential is G times [f² + sum_i N_i v_i⁴ |ρ_i exp(i θ_i/N_i)−1|²]. The reference normalization G=1 is used in each matching trial. Solve both real derivatives and check the real and angular Hessians.",
        "transverse":"Write the meson fluctuation as traceless T plus a second-order diagonal adjustment. At fixed action, det(M)−B Btilde=ρ^N gives N times that adjustment equal to tr(T²)/(2ρ)+B Btilde/ρ^(N−1). The normalized traceless quadratic energy is ||T||²+(ρ−1) Re tr(T²)/ρ. The baryon part is ε(|B|²+|Btilde|²)+2(ρ−1) Re(B Btilde)/ρ^(N−1). For SU(2) set ε=1. For SU(3) ε=(v₃/M_B)² when the two dimension-four superpotential operators have coefficient 1/M_B. Each lower baryon coefficient occurs in two real directions. Mixed derivatives with the action variables vanish at zero baryons and traceless components. A separate high-precision derivative along B=±Btilde verifies the sign.",
        "drivers":"The 17 driver directions pair with the 17 independent invariants on the constrained chart, including both complex actions. Their Jacobian remains invertible for nonzero operator coefficients and an invertible charge matrix. In this leading approximation their quadratic block is a positive Hermitian square for positive regular kinetic terms. The spectrum statements count signs, without predicting physical pole masses. The test concerns the stationary point connected to V143. It does not classify displaced baryonic branches.",
        "repair":"V143 did not determine M_B. First test M_B=M, the heavy reference scale. To enhance this interaction introduce two new massive hidden SU(3) triplet pairs on the Higgs wall. One pair has W=M_B R Rbar + D_B Q₁ Rbar + R Q₂ Q₃, with epsilon contraction in the last term. Use another, conjugated pair for the antibaryon driver. Take scalar normal weights 2 and 0 for R and Rbar, so their fermion anomalies cancel. Eliminating them gives −D_B B/M_B and its antibaryon counterpart. The sign is absorbed by the drivers. This is an extra model choice with unit Yukawas.",
        "rematching":"These mediators also change the hidden running. At fixed targets require Λ₃⁶=M_B² M⁴ exp(−S_h0), so S_h0=80+2 log(M_B/M). Keep S_b0=48. Both mediators are visible singlets. The altered S_h0 changes the area and tensor scalar. The selected mass is 20 v₃, well above the hidden strong scale. Perturbative threshold logs, the holomorphic confining scale and real kinetic normalizations are identified in the same leading convention as V144.",
        "limit":"This is a local calculation in a specific reduced theory. Its breaking energy is positive and large. No realistic cosmological constant, lifetime, full compact gravitational solution, visible electroweak vacuum or microscopic protection against additional soft terms has been obtained.",
    }
