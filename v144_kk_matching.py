"""Finite-mode determinants at the single Spin(14) breaking site."""

from math import log,pi,sqrt

import numpy as np
import sympy as sp
from scipy.linalg import eigvalsh
from scipy.optimize import root

from v140_tensor_spectrum import hex_shells
from v144_thresholds import logs,tower_log
from v144_visible_running import run_visible,original_preserving_ratios,DEFAULT


def exact_determinants():
    # Two nondegenerate modes suffice as symbolic unit tests. The
    # rank-one determinant argument is valid for every finite truncation.
    m,n,r,x,y,z = sp.symbols("m n r x y z",positive=True)
    u = sp.Matrix([1,x,y])
    gap = sp.diag(0,m*m,n*n)
    kinetic = sp.eye(3)+r*u*u.T
    higgsed = gap+z*z*u*u.T
    norm = m*m*n*n
    reduced = sp.expand((gap-z*kinetic).det()).coeff(z,1)
    chiral = sp.zeros(5)
    chiral[:3,:3] = z*u*u.T
    chiral[1,3] = chiral[3,1] = m
    chiral[2,4] = chiral[4,2] = n
    if (sp.simplify(higgsed.det()-norm*z*z) or sp.simplify(reduced+norm*(1+r))
            or sp.simplify(chiral.det()-norm*z)):
        raise ValueError("the rank-one threshold determinant changed")
    return {
        "broken_vector_mass_squared_product":str(sp.factor(higgsed.det())),
        "chiral_mass_product":str(sp.factor(chiral.det())),
        "unbroken_nonzero_squared_product_ratio":str(sp.factor(-reduced/norm/kinetic.det())),
        "proof":"Truncate the cover to complete rotation orbits. In each broken-generator channel let D=diag(0,m₁²,…) and u₀=1. A single-site mass adds mV² u u†. Only the term from the zero-mode cofactor survives in the determinant, giving mV² times the product of the unperturbed nonzero m_n². For a pair of bulk chirals the mass block is a localized rank-one matrix plus diagonal KK pairings to the conjugate modes. Expanding along the conjugate rows and columns forces every massive pairing, leaving the zero-mode Higgs entry. Thus these mass mixings alone do not alter the logarithmic products. This assumes the supersymmetric projected quadratic operators and a common mode cutoff.",
        "kinetic":"A kinetic insertion on unbroken generators has metric I+r u u†. The nonzero generalized eigenvalue product of D relative to the unperturbed product is (1+r)/(1+r u†u), from the coefficient linear in the spectral parameter divided by the kinetic determinant. For N nonzero rotation orbits at a fixed point, u†u=1+3N. A massive vector has b=−2T, so the additional log C is C_adj log[(1+r(1+3N))/(1+r)]. Only visible nonabelian adjoints enter this particular insertion.",
    }


def mode_data(cutoff,r):
    if not cutoff >= 1 or r < 0:
        raise ValueError("use a complete first shell and a nonnegative kinetic term")
    shells = hex_shells(int(cutoff**2))
    levels = [0]+[q for q,n in shells.items() for _ in range(n)]
    u = np.array([1.]+[sqrt(3)]*(len(levels)-1))
    metric = np.eye(len(levels))+r*np.outer(u,u)
    masses = eigvalsh(np.diag(levels),metric)
    log_ratio = log((1+r*float(u@u))/(1+r))
    if (abs(masses[0]) > 1e-10 or min(masses[1:]) <= 0
            or abs(np.log(masses[1:]/levels[1:]).sum()+log_ratio)>1e-10):
        raise ValueError("generalized gauge masses do not reproduce the threshold")
    return len(levels)-1,log_ratio,sqrt(masses[1])


def solve_with_wall(s_b,cutoff=1.5,inputs=DEFAULT,scheme="two_with_top"):
    ratios = original_preserving_ratios()
    base = np.array(logs(ratios))
    n = sum(hex_shells(int(cutoff**2)).values())

    def residual(unknowns):
        ms,m,delta = np.exp(unknowns)
        r = delta/s_b
        kinetic = np.array([0,2,3])*log((1+r*(1+3*n))/(1+r))
        return run_visible(ms,m,scheme,inputs)+base[:3]+kinetic-(s_b+delta)

    solution = root(residual,np.log([2e4,1.e16,120.]),tol=1e-10)
    error = max(abs(residual(solution.x)))
    if error > 1e-7:
        raise ValueError("visible fit with kinetic insertion failed")
    ms,m,delta = map(float,np.exp(solution.x))
    n,kinetic,gap = mode_data(cutoff,delta/s_b)
    return {
        "cutoff_over_first_KK":cutoff,"nonzero_orbits":n,
        "MS_GeV":float(format(ms,".10g")),"M_GeV":float(format(m,".10g")),
        "wall_action":round(delta,9),"wall_inverse_g_squared":round(delta/(8*pi*pi),10),
        "bulk_plus_wall_inverse_alpha":round((s_b+delta)/(2*pi),9),
        "relative_wall_kinetic":round(delta/s_b,9),
        "first_unbroken_adjoint_mass_over_KK":round(gap,9),
        "extra_visible_log_C":[0,round(2*kinetic,9),round(3*kinetic,9)],
        "residual_bound":1e-7,
    }


def wall_certificate(actions):
    s_b,s_h = actions
    ratios = original_preserving_ratios()
    trials = []
    for cutoff in (1.5,2.0):
        row = solve_with_wall(s_b,cutoff)
        # H3 has b=0 with the three mirror and three spectator pairs
        # restored. This is the leading log control, not a UV boundary.
        row["separate_SU3_action_at_cutoff_step_test"] = round(s_h-36*tower_log(cutoff),8)
        trials.append(row)
    return {
        "mass_ratio":round(ratios["dual"],10),
        "log_C_before_kinetic":[round(a,10) for a in logs(ratios)],
        "trials":trials,"separate_SU3_action_at_three_KK_step_test":round(s_h-36*tower_log(3),8),
        "deformation":"This is a new boundary condition. At the Higgs wall use a positive kinetic term on the unbroken visible algebra, with the same coefficient for the three normalized factors and zero on the hidden ones. On the orbit the stabilizer-invariant projectors can be transported with the Higgs representative. This tests the quadratic expansion at that vacuum. The coefficient does not follow from anomaly cancellation. Set the independent dual, six spectator 14 and two hidden-doublet mirror masses to one common multiple of M to cancel the hidden mass logs. Leave the other ratios at one. The power is 10+6+2=18. This is a tuning.",
        "convention":"Use the same renormalized bulk actions as the chosen V143 example at M. Set the ratio of the localized to the unperturbed zero-mode kinetic term to r=delta/S_b. Fit the common positive delta, M and MS to the three visible inputs after including the kinetic determinant. Assume the first unperturbed KK mass is well above all heavy scales, for instance 30 M, and keep complete unperturbed shells. All remaining counterterms and finite conversions are set to zero at the matching point. These are finite-cutoff existence tests. Changing the cutoff changes the implicit boundary data.",
        "cutoff_test":"The separate SU(3) has formal b=0 above its six extra pairs and below the first KK shell. With no compensating counterterms the step approximation would give S_h(cutoff)=80−36 times the shell log sum. Its negative value by three KK units signals a breakdown of that extrapolation. It is not a regulator-independent upper bound on a microscopic theory.",
    }
