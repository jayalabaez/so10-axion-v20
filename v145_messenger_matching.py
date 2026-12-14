"""Projected differential wall running and leading gauge mediation for V145."""

from math import exp,log,pi,sqrt

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root

import v144_visible_running as rg
import v144_thresholds as heavy


PIVOT = 1.e4
GM = 4.e5
COUNTS = (7,5,3)
CASIMIRS = np.array([[1/60,3/4,4/3],[4/15,0,4/3],[1/15,0,4/3],
                     [3/20,3/4,0],[3/5,0,0]])
# Three generations times a scalar's one-third chiral contribution.
SCALAR_B = np.array([[.1,1.5,1],[.8,0,.5],[.2,0,.5],[.3,.5,0],[.6,0,0]])
GAUGINO_B = np.array([0.,4/3,2.])
HIGGS_B = np.array([.5,5/6,0.])
BM = np.array(rg.reference.B_MSSM,float)
LOG_C = np.array(heavy.logs(rg.original_preserving_ratios()))
ABOVE = np.r_[BM,-4.,-6.]+np.array(
    [float(sum(row[i] for _,_,row in heavy.log_terms())) for i in range(5)])
DIFFERENCE = ABOVE[:3]-ABOVE[3]


def messenger_data(counts=COUNTS):
    if len(counts)!=3 or any(not isinstance(x,int) or x < 1 for x in counts):
        raise ValueError("positive multiplicities required")
    pairs,weak,color = counts
    # n_i=sum T_i, including both members of the hypercharged pairs.
    n = np.array([6*pairs/5,2*weak,3*color])
    delta_b2 = np.diag(n*np.array([4*3/5,2*2+4*2,2*3+4*3]))
    return n,delta_b2,2*pairs+3*weak+8*color


def above_messengers(state,span,counts=COUNTS,loops=2):
    n,delta = messenger_data(counts)[:2]
    b = BM+n
    matrix = np.array(rg.reference.EXPECTED_MSSM_B_MATRIX,float)+delta
    if loops == 1:
        return state-np.r_[b,0.]*span

    def rhs(_,values):
        if min(values[:3]) <= 0:
            raise ValueError("nonpositive gauge action")
        g2 = 8*pi*pi/values[:3]
        y = values[3]
        ds = -b-(matrix@g2-np.array([26/5,6,4])*y*y)/(16*pi*pi)
        dy = y*(6*y*y-np.dot([13/15,3,16/3],g2))/(16*pi*pi)
        return np.r_[ds,dy]

    flow = solve_ivp(rhs,(0.,span),state,method="DOP853",rtol=1e-10,atol=1e-12)
    if not flow.success:
        raise ValueError("invalid high gauge evolution")
    return flow.y[:,-1]


def spectrum(messenger,gm=GM,counts=COUNTS,loops=2,inputs=rg.DEFAULT):
    if not (PIVOT < messenger and 0 < gm/messenger < .01):
        raise ValueError("outside the small-splitting messenger regime")
    n = messenger_data(counts)[0]
    scheme = "two_with_top" if loops == 2 else "one_loop"
    initial = rg.run_segment(np.r_[rg.initial(inputs),.97],log(PIVOT/rg.reference.MZ),False,scheme)
    initial[:3] -= np.array([0.,2.,3.])/6
    initial[3] *= sqrt(1.01)
    low = initial.copy()
    for _ in range(24):
        high = rg.run_segment(low,log(messenger/PIVOT),True,scheme)
        # M_i/g_i² is invariant at one loop. Evolve the gauge component
        # of m² using d(m²+2 C_i M_i²/b_i)/d log mu=0.
        g0 = gm*n/(2*high[:3])
        g = gm*n/(2*low[:3])
        scalar2 = 2*CASIMIRS@(n*(gm/(2*high[:3]))**2+(g0*g0-g*g)/BM)
        if min(scalar2) <= 0:
            raise ValueError("negative gauge contribution to sfermion mass squared")
        scalar = np.sqrt(scalar2)
        delta = (GAUGINO_B*np.log(g/PIVOT)+SCALAR_B.T@np.log(scalar/PIVOT)
                 +HIGGS_B*log(g[1]/PIVOT))
        new = initial+np.r_[delta,0.]
        if max(abs(new-low)) < 2.e-10:
            return low,high,g,scalar
        low = new
    raise ValueError("split thresholds did not converge")


def match(scales,gm=GM,counts=COUNTS,loops=2,inputs=rg.DEFAULT,spin_action=48.):
    # scales are log M, log messenger mass, log(Lambda_wall/M).
    m,mess,ratio = map(exp,scales)
    low,high,g,scalar = spectrum(mess,gm,counts,loops,inputs)
    light = above_messengers(high,log(m/mess),counts,loops)
    n = messenger_data(counts)[0]
    # All previous V144 thresholds included exactly once. No hard
    # kinetic insertion at the KK scale. The effect below M is in the RG.
    residual = light[:3]+LOG_C[:3]-spin_action-(DIFFERENCE+n)*log(ratio)
    return residual,(low,high,light,g,scalar)


def fit(gm=GM,counts=COUNTS,loops=2,inputs=rg.DEFAULT,spin_action=48.):
    guess = np.log([5.e15,4.e11,7.])
    solve = root(lambda x:match(x,gm,counts,loops,inputs,spin_action)[0],guess,tol=1.e-10)
    residual,(low,high,top,g,scalar) = match(solve.x,gm,counts,loops,inputs,spin_action)
    m,mess,ratio = map(exp,solve.x)
    n,_,rank = messenger_data(counts)
    if (max(abs(residual))>1.e-7 or not PIVOT < mess < m
            or min(top[:3]) <= 0 or max(g) > mess or max(scalar)>mess):
        raise ValueError("no physical scale fit in the stated running approximation")
    # Above M use the projected one-loop beta coefficients only.
    uv = top[:3]+LOG_C[:3]-(ABOVE[:3]+n)*log(ratio)
    if max(abs(uv-(spin_action-ABOVE[3]*log(ratio)))) > 1.e-7:
        raise ValueError("the common boundary did not reproduce the input")
    return {
        "counts":list(counts),"messenger_chiral_components":rank,"spin_action":float(format(spin_action,".12g")),
        "gm_GeV":float(gm),"loops_below_M":loops,
        "wall_over_M":float(format(ratio,".10g")),"M_GeV":float(format(m,".10g")),
        "messenger_GeV":float(format(mess,".10g")),"wall_GeV":float(format(m*ratio,".10g")),
        "within_assumed_window":bool(6 < ratio < 30),
        "wall_common_S":round(float(uv[0]),8),
        "gaugino_GeV":[round(float(x),4) for x in g],
        "gauge_only_sfermion_GeV":[round(float(x),4) for x in scalar],
        "S_pivot":[round(float(x),7) for x in low[:3]],
        "S_messenger":[round(float(x),7) for x in high[:3]],
        "S_M_light":[round(float(x),7) for x in top[:3]],
        "local_M_difference":[round(float(x),7) for x in (DIFFERENCE+n)*log(ratio)],
        "messenger_log_below_M":[round(float(x),7) for x in n*log(m/mess)],
        "residual_bound":1.e-7,
    }


def matching_certificate(parent):
    if (parent["projected_thresholds"]["total_heavy_b"] != ["5","-3","5","0","6"]
            or parent["benchmark"]["benchmark_actions"] != [48,80]
            or max(abs(LOG_C[3:])) > 1.e-10):
        raise ValueError("the V144 matching conventions changed")
    central = fit()
    n,delta,dim = messenger_data()
    if not central["within_assumed_window"] or dim!=53:
        raise ValueError("the selected trial violates the wall scale ordering")
    return {
        "b_above_heavy_without_new_fields":ABOVE.tolist(),
        "original_visible_minus_hidden2":DIFFERENCE.tolist(),
        "existing_wall_at_30M":[round(float(x)*log(30),6) for x in DIFFERENCE],
        "messenger_indices":n.tolist(),"extra_two_loop_gauge":delta.tolist(),
        "selected_fit":central,
        "comparison_fits":[fit(gm=2.e5),fit(gm=8.e5),fit(counts=(6,5,3)),fit(counts=(8,5,3))],
        "one_loop_controls":[fit(counts=(6,5,3),loops=1),fit(loops=1)],
        "original":"Use V144 action units S=8π²/g². Adding the V144 heavy coefficients to the light ones gives (58/5,−2,2,−4,0). Relative to hidden SU(2) the projected running above M is (78/5,2,6). Even a wall scale just below 30 M only supplies 2 log(30) in the weak direction. This excludes generating the required splitting from these logs alone, under a zero differential boundary condition. The finite wall counterterm remains independent.",
        "new_multiplets":"At the Higgs wall add seven pairs of hypercharged singlets with Y=±1, five weak adjoint chirals and three color adjoint chirals. These are stabilizer representations, using the weak determinant and the two adjoints, with no hidden charges. Each scalar has normal weight one, so its fermion has weight zero. There is no new perturbative wall index from these real or conjugate representations. No new six-dimensional bulk multiplet is introduced. Messenger masses are taken equal at their threshold.",
        "boundary":"Impose equal normalized visible and hidden SU(2) gauge actions at a wall scale Λw above all projected masses and below the first KK level, taken as 30 M. This is a new renormalization condition. Keep the V144 mass ratios that set both hidden logarithms to zero. Absorb universal terms into S_b=48 at M. In this trial no large hard wall coefficient is inserted in the KK metric. All KK and ultraviolet thresholds above Λw are part of the assumed boundary condition.",
        "matching":"For each visible factor impose S_i(light,M)+L_i=48+(Δb_i+n_i) log(Λw/M), where Δb is the old visible minus hidden running and n the messenger index. Below M the messengers run only from their mass to M. The extra one-loop action at lower energies is n_i log(M/messenger) plus the above-M term. The fit includes the two-loop running below M. Adding the full V144 wall coefficient again would double count the proposed replacement. This effect depends on scale and gauge group.",
        "flow":"Run V144's light inputs to a 10 TeV pivot, including the MS-bar to DR-bar conversion. Iterate the one-loop split thresholds with gauge-mediated soft masses. Take the heavy Higgs and Higgsino masses equal to the running wino mass as an extra input. Use the V144 top-only Yukawa approximation with tan beta 10 and add the messenger two-loop gauge matrix above the messenger mass. Use one-loop running from M to Λw. This ignores messenger Yukawa effects on the gauge evolution, finite conversions beyond V144, other charged mass splittings and higher operators. The fit varies three scales for three gauge data. It is a consistency example.",
        "soft":"Take ΛG=κ f/messenger and indices n. At the messenger threshold M_i=n_i ΛG/(2 S_i), m_r²=2 sum_i C_i(r)n_i[ΛG/(2 S_i)]² to leading order in ΛG/messenger. Run the gauge contributions to the pivot, neglecting Yukawa and mixing effects on soft masses. The tabulated scalar entries are Q,U,D,L,E. They do not settle electroweak symmetry breaking, the Higgs mass or the physical pole spectrum.",
    }
