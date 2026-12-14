"""Visible light running in S=2 pi alpha^-1 and single-threshold diagnostics."""

from math import exp, log, pi, sqrt

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root

import susy_v66_spin11_gm_overlap_unification_repair_audit as reference
import v144_thresholds as heavy


DEFAULT = (reference.ALPHA_EM_INVERSE,reference.SIN2_THETA_W,reference.ALPHA_S)
SCHEMES = ("one_loop","two_gauge","two_with_top")


def initial(inputs):
    em,sine,strong = inputs
    return 2*pi*np.array([.6*(1-sine)*em,sine*em,1/strong])


def run_segment(state,span,susy,scheme):
    if scheme not in SCHEMES:
        raise ValueError("unknown running convention")
    if susy:
        b = np.array(reference.B_MSSM,float)
        matrix = np.array(reference.EXPECTED_MSSM_B_MATRIX,float)
        c,y_coeff,y_gauge = np.array([26/5,6,4]),6,np.array([13/15,3,16/3])
    else:
        b = np.array(reference.B_SM,float)
        matrix = np.array(reference.SM_B_MATRIX,float)
        c,y_coeff,y_gauge = np.array([17/10,3/2,2]),9/2,np.array([17/20,9/4,8])
    if scheme == "one_loop":
        return state-np.r_[b,0.]*span

    def rhs(_,values):
        g2 = 8*pi*pi/values[:3]
        y = values[3]
        ds = -b-(matrix@g2-c*y*y)/(16*pi*pi)
        dy = y*(y_coeff*y*y-y_gauge@g2)/(16*pi*pi)
        return np.array([*ds,dy])

    run = solve_ivp(rhs,(0.,span),state,method="DOP853",rtol=2e-11,atol=1e-12)
    if not run.success or np.min(run.y[:3]) <= 0:
        raise ValueError("invalid visible flow")
    return run.y[:,-1]


def run_visible(ms,m,scheme="two_with_top",inputs=DEFAULT,yt=.97,tan_beta=10):
    if not reference.MZ < ms < m or tan_beta <= 0:
        raise ValueError("require MZ < MS < M and positive tan beta")
    state = np.r_[initial(inputs),yt if scheme=="two_with_top" else 0.]
    state = run_segment(state,log(ms/reference.MZ),False,scheme)
    state[:3] -= np.array([0,2,3])/6
    state[3] *= sqrt(1+1/tan_beta**2)
    return run_segment(state,log(m/ms),True,scheme)[:3]


def fit(ratios=None,scheme="two_with_top",inputs=DEFAULT):
    logs = np.array(heavy.logs(ratios))
    def parent(scales):
        return run_visible(*np.exp(scales),scheme,inputs)+logs[:3]
    def residual(scales):
        return np.diff(parent(scales))
    solution = root(residual,np.log([2000,1.e16]),tol=1e-10)
    if np.max(np.abs(residual(solution.x))) > 1e-7:
        raise ValueError("no visible intersection for this trial")
    ms,m = np.exp(solution.x)
    common = float(np.mean(parent(solution.x)))
    if common <= 0:
        raise ValueError("negative matched gauge action")
    return {
        "scheme":scheme,"MS_GeV":float(ms),"M_GeV":float(m),
        "visible_common_action":common,"visible_common_inverse_alpha":common/(2*pi),
        "weak_light_action":common-logs[1],
        "hidden2_light_action_no_new_terms":common-logs[3],
        "log_C":list(map(float,logs)),
    }


def original_preserving_ratios():
    # Choose one common ratio for 16 powers from dual and 14s plus
    # two powers from the SU(2) quark mirrors, at fixed Phi and vectors.
    ratio = exp(-heavy.logs()[3]/18)
    names = ["dual","H2_mirror_0","H2_mirror_1"]+[f"fourteen_{i}" for i in range(6)]
    ratios = dict.fromkeys(names,ratio)
    if max(abs(x) for x in heavy.logs(ratios)[3:]) > 1e-11:
        raise ValueError("the hidden log matching condition failed")
    return ratios


def show(row):
    # No environment-dependent solver metadata in the certificate.
    return {key:(value if isinstance(value,str) else
                 [round(x,9) for x in value] if isinstance(value,list) else float(format(value,".10g")))
            for key,value in row.items()}


def running_certificate():
    rows = [show(fit(scheme=scheme)) for scheme in SCHEMES]
    return {
        "inputs":[*DEFAULT,reference.MZ],"base":rows,
        "input_control":"Use the V66 numerical inputs at MZ=91.1876 GeV, inverse electromagnetic coupling 127.930, MS-bar weak sine squared 0.23122 and strong coupling 0.1177. Use only the SM and MSSM matrices from V66. Its orphan spectrum is absent. One light Higgs doublet is assumed below MS, with the full MSSM above it. The gauge-neutral singlets and hidden light matter do not enter the visible one-loop running.",
        "matching":"Solve the two differences between the three values S_i(M)+L_i for log MS and log M, then take their common value. Use one universal superpartner scale MS and the MS-bar to DR-bar shift −C_adj/6 in S. All unfixed heavy ratios equal one in the reference run. The vector and Higgs eigenvalue multiples remain explicit. These scales are fitted parameters. A common gauge action plus the two fitted scales uses all three visible inputs.",
        "equations":"In log scale use dS_i/dlog μ=−b_i−(sum_j B_ij g_j²−c_i yt²)/(16π²), g_i²=8π²/S_i. The three tests retain the one-loop term, then gauge two-loop terms, then the top contribution with one-loop Yukawa evolution. The last assumes yt(MZ)=0.97 and tan beta=10 and divides by sin beta across MS. These are diagnostics. Weak-scale finite thresholds, bottom and tau Yukawas, a measured superpartner spectrum, and full two-loop high-scale matching are absent.",
    }
