"""Distinguish a test of the V143 inputs from two conditional refits."""

from math import exp,log,sqrt

import mpmath as mp
import numpy as np

import v143_quantum_constraints as vacuum
from v144_visible_running import DEFAULT,fit,initial,reference,run_segment,run_visible


def compatible_action(s_weak,phi=1.,mirror1=1.,mirror2=1.,delta_diff=0.):
    # delta_diff=delta_hidden2 - delta_weak in S units.
    return s_weak-log(4*(3/5)**6*phi*mirror1*mirror2)+delta_diff


def reference_verdict(actions,base):
    s_b,s_h = actions
    weak = base["weak_light_action"]
    predicted = compatible_action(weak)
    if abs(predicted-base["hidden2_light_action_no_new_terms"])>1e-6:
        raise ValueError("the hidden doublet scale failed the independent matching identity")
    scan = []
    for strong in (DEFAULT[2]-.0009,DEFAULT[2]+.0009):
        row = fit(inputs=(*DEFAULT[:2],strong))
        scan.append([round(strong,5),round(float(row["hidden2_light_action_no_new_terms"]),6)])
    # Conditional bound independent of the other heavy masses, even when
    # they move the visible best-fit point. S_weak varies monotonically:
    # the SM coefficient makes S grow, the MSSM coefficient makes it fall.
    minimum_weak = run_visible(1.e3,1.e17,"one_loop")[1]
    maximum_weak = run_visible(1.e5,1.e15,"one_loop")[1]
    bounds = [compatible_action(minimum_weak,3,3,3),
              compatible_action(maximum_weak,1/3,1/3,1/3)]
    return {
        "benchmark_actions":actions,
        "effective_hidden2_at_original_inputs":round(s_b-base["log_C"][3],8),
        "weak_at_original_inputs":round(s_b-base["log_C"][1],8),
        "hidden2_required_by_visible":round(predicted,8),
        "visible_minus_hidden_delta_needed_at_fixed_target":round(predicted-s_b,8),
        "required_product_with_zero_delta_at_reference_weak":float(format(exp(predicted-s_b),".9g")),
        "strong_input_and_refit_hidden2":scan,
        "one_loop_bounded_hidden2_action":[round(float(x),6) for x in bounds],
        "original_survives_minimal_matching":bool(abs(predicted-s_b)<1e-6),
        "interpretation":"Identify the V143 reference μ with M. Its targets require S_hidden2(light)=48 and S_hidden3(light)=80. With the default projected splittings, keeping the tree actions 48 and 80 already shifts the hidden SU(2) exponent. If the original target is held fixed, visible matching instead requires a large relative localized or finite correction. A universal change to the whole Spin(14) kinetic term cannot generate that splitting. Varying the input strong coupling by ±0.0009 is a sensitivity test only.",
        "bound":"At one loop with the stated scheme shift, S_weak increases with MS and decreases with M. Bound it on 1–100 TeV for MS and 10^15–10^17 GeV for M. Take each of rPhi, rD1, rD2 in [1/3,3], with no nonuniversal residual. The resulting interval uses only the weak input and the exact mass-log ratio. The bounds need no fit of the other two couplings and apply only in this specified box.",
    }


def hierarchy(m,ms,s2,s3,s_b,s_h):
    # s2,s3 are the matched exponents and s_b,s_h are the bulk actions.
    area,t = vacuum.solve_real(s_b,s_h)
    v2,v3 = m*exp(-s2/4),m*exp(-s3/6)
    return {
        "actions":[round(s_b,8),round(s_h,8)],
        "effective_exponents":[round(s2,8),round(s3,8)],
        "t":round(t,10),"area":round(area,10),
        "v2_GeV":float(format(v2,".10g")),"v3_GeV":float(format(v3,".10g")),
        "lower_strong_scale_over_visible_MS":float(format(min(v2,v3)/ms,".9g")),
    }


def soft_test(m,ms,s2,s3,s_b,s_h):
    # Composite kinetic mixing and wall response are frozen in this
    # diagnostic. At zero drivers use the minimum of the driver F energy
    # over all other composites tangent to the two constraints.
    v2,v3 = m*exp(-s2/4),m*exp(-s3/6)
    z = np.array([(s_h+s_b)/2,(s_h-s_b)/4])
    if min(z) <= 0:
        raise ValueError("outside the positive kinetic cone")
    metric_scale = 2.435e18
    j = (np.diag([v2**2/sqrt(2),v3**2/sqrt(3)])
         @np.array(vacuum.angle_matrix(),float)@np.diag(2*z/metric_scale))
    singular = np.linalg.svd(j,compute_uv=False)
    return {
        "static_curvature_scales_GeV":[float(format(x,".9g")) for x in sorted(singular)],
        "critical_negative_mass_squared_in_MS_units":float(format((min(singular)/ms)**2,".9g")),
        "passes_negative_MS_squared_stress":bool(min(singular)>ms),
    }


def gaugino_loop(ms,v2):
    """A finite one-loop diagnostic at the visible gauge-symmetric point."""
    if v2 <= ms:
        raise ValueError("the test requires hidden confinement above the soft threshold")
    start = np.r_[initial(DEFAULT),.97]
    weak = run_segment(start,log(ms/reference.MZ),False,"two_with_top")[:3]
    weak -= np.array([0,2,3])/6
    with mp.workdps(65):
        s0 = list(map(mp.mpf,weak))
        multiplicity = [1,3,8]
        scale = (mp.mpf(ms)/v2)**4/(32*mp.pi**2)

        # Potential divided by v2^4, using the V143 relaxed quadratic
        # response for the real S_b shift x. Derivatives are independent
        # of the arbitrary constant part.
        def potential(x):
            y = [1+x/s for s in s0]
            return x*x/2+scale*sum(n*(2*mp.log(z)+mp.mpf(3)/2)/z**4
                                    for n,z in zip(multiplicity,y,strict=True))

        def gradient(x):
            return x-scale*sum(n*(8*mp.log1p(x/s)+4)/(s*(1+x/s)**5)
                               for n,s in zip(multiplicity,s0,strict=True))

        linear = -gradient(mp.mpf(0))
        shift = mp.findroot(gradient,(mp.mpf(0),2*linear))
        curvature = mp.diff(potential,shift,2)
        if not (0 < shift <= linear and curvature > 1 and abs(mp.diff(potential,shift)) < mp.mpf("1e-55")):
            raise ValueError("gaugino loop stationary point failed")
        return {
            "visible_actions_at_MS":[mp.nstr(x,10) for x in s0],
            "delta_S_b":mp.nstr(shift,10),"curvature_change_fraction":mp.nstr(curvature-1,10),
            "assumptions":"As a separate example take the 12 visible gauginos to have common mass MS at the reference point and a modulus-independent numerator of their soft mass at that scale. Freeze all other masses and thresholds. At leading order S_i(MS) shifts by x=δS_b, so m_i(x)=MS/(1+x/S_i(MS)). Keep only the finite Weyl determinant at subtraction scale MS with no extra local potential in this test.",
            "calculation":"The real S_b restoring term from the relaxed driver energy is v₂⁴ x²/2. Add MS⁴/(32π²) times the sum of n_i (2 log y_i+3/2)/y_i⁴, where n_i=(1,3,8) and y_i=1+x/S_i(MS). Solve the derivative equation at 65 digits and check the curvature by differentiating the energy. The determinant depends only on this real action in the trial. The other three real directions retain positive local curvature. The shift is far smaller than the precision of the underlying model. It only measures this particular loop in the stated subtraction convention.",
        }


def stability_certificate(actions,base,wall):
    # With no extra wall term the original action of the separate group
    # cannot give t>1 once the visible common action exceeds it.
    b = base["visible_common_action"]
    if b <= actions[1]:
        raise ValueError("the reference chamber exclusion changed")
    # A refit without new kinetic terms keeps t=2 by changing the area
    # and both hidden targets. The separate group's action is a free input.
    h = b*actions[1]/actions[0]
    args = (base["M_GeV"],base["MS_GeV"],base["hidden2_light_action_no_new_terms"],h,b,h)
    refit = hierarchy(*args)
    refit["soft_test"] = soft_test(*args)
    wall_tests = []
    for row in wall["trials"]:
        args = (row["M_GeV"],row["MS_GeV"],*actions,*actions)
        test = hierarchy(*args)
        wall_tests.append({**test,"soft_test":soft_test(*args),
                           "visible_gaugino_loop":gaugino_loop(row["MS_GeV"],test["v2_GeV"])})
    q = np.array(vacuum.angle_matrix(),float)
    floor = min(np.linalg.svd(q,compute_uv=False))
    if abs(floor-sqrt(2)) > 1e-12:
        raise ValueError("incorrect holomorphic slope tolerance")
    return {
        "no_wall_new_targets":refit,"with_new_visible_wall_term":wall_tests,
        "rank_sufficient_slope_bound":"sqrt(2)",
        "no_wall":"The reference fitted S_b exceeds 80, so keeping S_h=80 gives no V143 interior solution. A different example keeps t=2 by taking S_h=5 S_b/3 and changing the area and both target scales. The hidden supersymmetric QCD description would require hidden-sector soft terms well below its much lower strong scales. The visible spectrum alone supplies no such protection.",
        "rank":"At fixed vanishing visible fields the supersymmetric potential has zero gauge D terms along the two neutral moduli. A positive visible kinetic term alone does not lift or destabilize them. For constant holomorphic matching factors or wall-only variations as in V143, the 34-field and 46-field rank arguments survive at any interior solution. For additional direct moduli dependence, write the constraint slope as q+∂_Z log C. The smallest singular value of q is sqrt(2). A spectral norm smaller than that for the correction suffices for invertibility when the wall superpotential is independent of Z. The actual slope is unknown.",
        "soft_assumptions":"To test sensitivity, freeze the massive walls and set the meson driver couplings and driver kinetic metric to one. Use the trial logarithmic metric K_iibar=F²/[4(Re Z_i)²] with F=2.435e18 GeV as an illustrative normalization. Minimizing over the other composites gives the quadratic potential sum_i v_i⁴ |q_i·δZ|²/N_i, N_i=2,3. The reported curvature scales are singular values of diag(v_i²/sqrt(N_i)) q diag(2 Re Z_i/F). These static curvatures do not determine pole masses. The actual normalization, thresholds, supersymmetry-breaking mediation and Kähler potential are unspecified.",
        "stress":"For a hypothetical negative contribution −ε MS² times the canonical modulus norm squared, the first flat direction appears at ε=(smallest curvature scale/MS)². The sign and magnitude are chosen for a stress test only. No such term is inferred from running the visible couplings. Without a derived soft potential there is no physical stability verdict.",
    }
