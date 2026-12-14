"""Test whether the favorable point is invariant under the charged-lepton flow."""

from math import pi

import mpmath as mp
from scipy.integrate import quad

import susy_v150_visible_and_hidden_stability_audit as ref
from v160_visible import spectrum,trace,real
from v161_orbit import project,Rotation
from v161_determinant import right


def history(data):
    """Reintegrate V150's flavor difference from the universal messenger boundary."""
    flow = ref.soft.fit(ref.inputs()["refitted_inputs"]["fit"],loop=True)
    def rates(t):
        x = flow["run"](t)
        a = x[20]
        f = 2*x[5]**2/(16*pi*pi)
        return (1.e6*f*(x[9]+x[10]+x[12]+a*a),1000*f*a)
    delta,az = [quad(lambda t:rates(t)[k],0,-flow["span"],epsabs=1.e-11)[0] for k in range(2)]
    difference = flow["x"][9]-flow["x"][16]
    high = flow["run"](0.)
    ref_low = data["top_stop"]["soft_masses_squared_TeV2"]
    if (abs(delta-1.e6*difference)>.002 or abs(high[9]-high[16])>1.e-10 or
            abs(delta-1.e6*(ref_low[3]-ref_low[10]))>.1):
        raise ArithmeticError("V150 left soft splitting did not reproduce")
    return dict(start_GeV=flow["messenger"],end_GeV=ref.soft.PIVOT,
                initial_difference_GeV2=1.e6*(high[9]-high[16]),integrated_GeV2=delta,
                low_GeV2=1.e6*difference,integrated_A_difference_GeV=az,
                local_difference_beta_GeV2=rates(-flow["span"])[0],
                local_A_beta_GeV=rates(-flow["span"])[1])


def local(p,data):
    """Non-singlet part of the one-loop tangent, dropping O(Y_nu^4) in the test."""
    fit = data["top_stop"]
    trilinear = real(fit["A_TeV"][2])*1000
    tau = real(fit["third_family_yukawas"][2])
    sigma = sum(real(fit["soft_masses_squared_TeV2"][i])*10**6 for i in (3,4,6))+trilinear**2
    eps = tau**2/(16*mp.pi**2)
    return dict(sigma_GeV2=sigma,y_tau=tau,eps=eps,delta_beta=2*eps*sigma,z_beta=2*eps*trilinear)


def tangent(p,rot,source):
    """Direct first variation in the charged-lepton direction at z=0."""
    L,R,P = p["L"],right(p),project()
    live,zero = p["endpoint"],rot.initial
    h = live*live.H-zero*zero.H
    D = trace(P*h)
    K = trace(R*(live.H*P*live-zero.H*P*zero))
    analytic = 8*source["eps"]*((source["sigma_GeV2"]+p["b"])*D+K)
    def st(m,t):
        # At alignment B=0. Its first variation in Str M^4 vanishes.
        left = L+t*source["delta_beta"]*P
        mass = (mp.eye(3)+t*source["eps"]*P)*m
        return spectrum(mass,left,R,mp.mpf(0))["st4"]
    def delta(t):
        return st(live,t)-st(zero,t)
    step = mp.mpf("1e-11")
    numeric = (delta(step)-delta(-step))/(2*step)
    if abs(numeric/analytic-1)>mp.mpf("1e-21"):
        raise ArithmeticError("flavor tangent failed")
    # For either sign of D, bound the only term which could oppose it
    # when R is positive semidefinite with arbitrary orientation.
    old = trace(P*zero*zero.H)
    new = trace(P*live*live.H)
    cost = abs(D)*(source["sigma_GeV2"]+p["b"])
    opposition = old if D>0 else new
    needed = mp.sqrt(cost/opposition)
    bound = 8*source["eps"]*(cost-10000**2*opposition)
    if bound<=0:
        raise ArithmeticError("10 TeV stress no longer excluded")
    return dict(tau_state=rot.index+1,tau_change_GeV2=D,sterile_term_GeV4=K,
                delta_st4_beta_GeV4=analytic,central_difference_GeV4=numeric,
                abs_beta_bound_10TeV_GeV4=bound,necessary_right_GeV=needed)


def harmonics(p,rot,R,eps):
    """Two necessary Fourier coefficients for a protected continuous rotation."""
    tau = mp.eye(3)[:,2]
    plane = rot.J*tau
    m = rot.initial
    d,A = mp.re(m[2,2]),trace(plane.H*m*plane)
    q = trace(plane.H*m*m*plane)-d*d
    gap = mp.re(R[2,2])-trace(plane.H*R*plane)
    needed = p["a"]-p["b"]
    second = -2*q*(gap-needed)
    fourth = eps*gap*(d-A)**2
    # Extract harmonics by exact-bandwidth sampling of the unexpanded traces.
    terms = []
    for n in range(16):
        phi = mp.pi*n/8
        u = rot.mass(phi/rot.theta)
        diff = u*u.H-m*m.H
        st4 = 4*(trace(p["L"]*diff)+trace(R*(u.H*u-m.H*m)))
        k = trace(R*(u.H*project()*u-m.H*project()*m))
        terms.append((st4*mp.cos(2*phi),8*eps*k*mp.cos(4*phi)))
    c2,c4 = [mp.fsum(v)/8 for v in zip(*terms)]
    if abs(c2-second)+abs(c4-fourth)>mp.mpf("1e-90"):
        raise ArithmeticError("harmonic obstruction mismatch")
    return dict(tau_state=rot.index+1,plane_difference_GeV=d-A,q_GeV2=q,
                projected_gap_GeV2=gap,initial_cos2_GeV4=c2,beta_cos4_GeV4=c4,
                required_beta_cos4_GeV4=eps*needed*(d-A)**2)


def feedback(p,rot,R,source,data):
    """Retain the pure soft trace response to the Dirac Yukawa itself.

    Include the non-universal one-loop sources of eqs. 67-69 of hep-ph/9510309
    at the matching point. Flavor-independent terms have no fourth harmonic.
    """
    vu = p["vu"]
    f = 1/(16*mp.pi**2*vu**2)
    L,T = p["L"],project()
    soft = data["top_stop"]["soft_masses_squared_TeV2"]
    l = mp.diag([real(soft[i])*10**6 for i in (10,10,3)])
    gamma = real(soft[5])*10**6+p["z"]**2  # A_nu=mu*cot(beta) here
    eps = source["eps"]
    def derivative(m):
        H,G = m*m.H,m.H*m
        dl = (source["delta_beta"]*T+
              f*(l*H+H*l+2*m*R*m.H+2*gamma*H))
        dr = 2*f*(R*G+G*R+2*m.H*l*m+2*gamma*G)
        dm = eps*T*m+3*f*H*m
        dh,dg = dm*m.H+m*dm.H,dm.H*m+m.H*dm
        # 2 tr[(L+H)^2+(R+G)^2] - 4 tr G^2 at z=0.
        return 4*trace((L+H)*(dl+dh)+(R+G)*(dr+dg)-2*G*dg)
    base = derivative(rot.initial)
    def term(phi):
        return (derivative(rot.mass(phi/rot.theta))-base)*mp.cos(4*phi)
    numeric = mp.fsum(term(mp.pi*i/8) for i in range(16))/8
    e = rot.J[:,2]
    gap = mp.re(R[2,2])-trace(e.H*R*e)
    change = mp.re(rot.initial[2,2])-trace(e.H*rot.initial*e)
    factor = eps+3*f*(p["b"]-p["a"])
    prediction = factor*gap*change**2
    if abs(numeric-prediction)>mp.mpf("1e-80"):
        raise ArithmeticError("pure soft feedback mismatch")
    return dict(tau_state=rot.index+1,factor=factor,required_gap_GeV2=eps/(3*f),
                numeric_cos4_GeV4=numeric,analytic_cos4_GeV4=prediction,
                endpoint_GeV4=derivative(p["endpoint"])-base)


def audit(p,data):
    flow = history(data)
    source = local(p,data)
    if (abs(flow["local_difference_beta_GeV2"]/source["delta_beta"]-1)>1.e-7 or
            abs(flow["local_A_beta_GeV"]/source["z_beta"]-1)>1.e-7):
        raise ArithmeticError("charged lepton source mismatch")
    rows = [tangent(p,Rotation(p,j),source) for j in range(3)]
    modes = [harmonics(p,Rotation(p,j),right(p),source["eps"]) for j in range(3)]
    if any(abs(m["q_GeV2"])<mp.mpf("1e-30") or m["required_beta_cos4_GeV4"]<=0
           or abs(m["initial_cos2_GeV4"])>mp.mpf("1e-90") for m in modes):
        raise ArithmeticError("continuous exclusion no longer holds")
    neutral = [feedback(p,Rotation(p,j),right(p),source,data) for j in range(3)]
    if any(row["numeric_cos4_GeV4"]>=0 for row in neutral):
        raise ArithmeticError("review the neutral-sector running")
    return dict(history=flow,local=source,rows=rows,harmonics=modes,neutral=neutral)
