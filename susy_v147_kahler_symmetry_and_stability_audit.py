"""V147. Kähler geometry, heavy hidden quarks and a test of no-scale breaking."""

import argparse
import json
from itertools import product
from pathlib import Path

import susy_v146_supergravity_cancellation_audit as previous
import v147_massive_flavors as massive
import v147_vacuum_checks as checks
import v147_wall_geometry as geometry


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V147_KAHLER_SYMMETRY_AND_STABILITY_AUDIT"
OUT_JSON = ROOT / (STEM+".json")
OUT_MD = ROOT / (STEM+".md")
PARENT_CORE = "66bfb2086d755e3d471e99eb56eb58836e2b46af91acf1d262cbb72f27eeb8bf"
common = previous.common


def inputs():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name)!=digest:
            raise ValueError("changed V146 artifact "+name)
    if previous.render_markdown(parent)!=previous.OUT_MD.read_text(encoding="utf-8"):
        raise ValueError("changed V146 report")
    if not parent["terminal_decision"]["conditional_zero_energy_and_positive_projected_hessian"]:
        raise ValueError("the parent cancellation changed")
    return parent,previous.inputs()["solution"]


def symmetries():
    q = massive.CHARGES
    det = q[0][0]*q[1][1]-q[0][1]*q[1][0]
    d = abs(det)
    shifts = [[i,j] for i,j in product(range(d),repeat=2)
              if all((a*i+b*j)%d==0 for a,b in q)]
    # D and Dtilde are the baryon drivers, H and Htilde their partners.
    driver,partner,wall = 2,0,2
    weights = [driver+partner,wall+2*partner,2*driver-wall]
    if (det!=4 or len(shifts)!=4 or set(weights)!={2}
            or any((driver-1)**p+(partner-1)**p for p in (1,3))):
        raise ValueError("unexpected instanton lattice or partner operator weight")
    return dict(determinant=det,translation_numerators=shifts,denominator=d,
                bulk_log_gradient_norm_squared=2,partner_operator_weights=weights)


def example(original,quark_loop):
    solution,change = checks.refit(original["fit"],"0.20",quark_loop)
    selected = checks.check(solution,quark_loop=quark_loop,detail=True)
    if selected["gauge"]["max_visible_action_residual"]>=1.e-7:
        raise ValueError("gauge tolerance lost")
    return solution,dict(fit=solution["fit"],breaking={key:solution["breaking"][key] for key in
        ("kappa","bare_mass_GeV","X_GeV","h","m_over_sqrt_f","f_GeV2")},
        refit=change,vacuum=selected)


def build_report():
    parent,original = inputs()
    trial,tree = example(original,False)
    _,loop = example(original,True)
    paths = [Path(module.__file__) for module in (geometry,massive,checks)]+[Path(__file__)]
    paths += [ROOT/("test_"+p.name) for p in paths]
    report = {
        "version":"V147","schema":"susy_v147_kahler_symmetry_and_stability_v1",
        "parent_core_sha256":PARENT_CORE,"symmetries":symmetries(),
        "V146_small_source_alpha_crossings":parent["slope_control"]["alpha_at_unit_SU3_mass_ratio"],
        "old_messenger_parameters_on_new_branch":checks.check(original),
        "geometric":tree,"quark_threshold":loop,
        "quark_threshold_at_fixed_inputs":checks.check(trial,quark_loop=True),
        "alternate_wall_log":checks.check(trial,site=1),
        "independent_slope_tests":[checks.check(trial,slopes)
                                   for slopes in product((-.5,.5),repeat=2)],
        "no_scale":checks.no_scale_trial(trial),
        "terminal_decision":{
            "bulk_metric_conditional_on_reduction":True,
            "unique_wall_kahler_potential_derived":False,
            "V146_small_source_centering_protected":False,
            "massive_branch_needs_centering":False,
            "positive_projected_hessian_after_partner_mixing":True,
            "quartic_no_scale_positive_only_verified_at_tree_level":True,
            "radiatively_protected_vacuum_energy":False,
            "derived_cosmological_constant":False,"full_compact_vacuum_verified":False,
            "closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],
        "artifact_hashes":{p.name:common.file_sha(p) for p in paths},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    tree = report["geometric"]
    r = tree["vacuum"]
    loop = report["quark_threshold"]["vacuum"]
    fixed = report["quark_threshold_at_fixed_inputs"]
    raw = report["old_messenger_parameters_on_new_branch"]
    alt = report["alternate_wall_log"]
    trial = report["no_scale"]
    low,high = r["mixing"]["crossings_over_v3"]
    masses = "\n".join(
        f'| SU({q["n"]:.0f}) | {q["strong_GeV"]:.4g} | {q["YM_GeV"]:.4g} | '
        f'{q["quark_GeV"]:.4g} | {q["quark_over_M"]:.4g} | {q["auxiliary_over_quark_squared"]:.2g} |'
        for q in r["hierarchy"])
    mix = "\n".join(
        f'| {x["mixing_over_v3"]:g} | {x["masses_squared_GeV2"][0]:.6g} | '
        f'{x["masses_squared_GeV2"][1]:.6g} | {x["negative_real_modes"]} |'
        for x in r["mixing"]["samples"])
    slopes = "\n".join(
        f'| {x["slopes"][0]:g} | {x["slopes"][1]:g} | {x["hierarchy"][0]["quark_over_YM"]:.3g} | '
        f'{x["hierarchy"][1]["quark_over_M"]:.4f} | {x["minimum_mass_GeV"]:.2f} |'
        for x in [r]+report["independent_slope_tests"])
    return f"""# V147. Kähler geometry, massive hidden quarks and the vacuum energy

**The ordinary logarithms work on a different hidden branch.** After a singlet mixing is added, all 64 retained real modes have positive mass squared. The lightest mass changes from {r["minimum_mass_GeV"]:.2f} to {loop["minimum_mass_GeV"]:.2f} GeV when the heavy-quark kinetic correction is included and the model is refitted. The cancellation of vacuum energy remains extremely sensitive. A separate no-scale trial cancels the energy classically and fails the radiative protection test.

## What the geometry fixes

Take the unwarped product with fixed hexagonal shape, four-dimensional Einstein metric, a reference internal metric and a single volume field. Absorb constant reference volumes into the reduced Planck mass F. With area ratio A the metric ansatz and retained kinetic action are

    ds₆² = A⁻¹ ds₄,E² + A ds²_ref
    S₄ = F²/2 ∫ √g [R − (∂ log A)² − (∂ log t)²].

The Einstein volume coefficient for two internal dimensions is 2(2+4−2)/(4(4−2))=1 in front of (∂ log A)². Use the standard unit tensor kinetic normalization. With [V140's tensor vector](SUSY_V140_DYNAMICAL_TENSOR_QUANTIZATION_AUDIT.md) j=(−t,−1/(2t)) in the hyperbolic plane, −dj·dj=(d log t)². The [V143 holomorphic identification](SUSY_V143_TWO_HIDDEN_SECTOR_STABILIZATION_AUDIT.md) takes R₁=2πAt and R₂=πA/t in the bulk. Thus

    Σ (dR_i)²/(4 R_i²) = [(d log A)²+(d log t)²]/2.

Assuming the periodic imaginary partners and the chiral normalization of V143, a shift-invariant k=K/F² integrates to −Σ log R_i up to a constant and real linear terms. This fixes the two-derivative bulk metric under the stated assumptions. At fixed w=W/(f F), a linear term changes the physics. A Kähler transformation requires a compensating change of w. The gravitino coupling depends on the invariant combination k+log|w|².

The two distinct instanton rows q₂=(−1,2), q₃=(−1,−2) have determinant {report["symmetries"]["determinant"]}. A linear lattice map preserving each row must be the identity. The residual translations of the two instanton factors are generated by (2,1)/4 on the unit torus. They act on phases only. An inversion Z→Z₀²/Z fails to respect the imaginary periods and the linear gauge functions. These tests find no reflection enforcing the [V146 centered slope](SUSY_V146_SUPERGRAVITY_CANCELLATION_AUDIT.md). They do not exclude a larger duality with new transforming sectors.

### Localized matter

Use offsets z around B=(64,8), dimensionless matter y and one selected log j. Define b_i=2B_i, C=Σ g_p |y_p|²−6(M/F)² and

    r_i = 1 + 2 Re z_i / b_i − δ_ij C
    k = −Σ log r_i + Σ 2 α_i Re z_i / b_i.

Normalize the constant shift so the six wall expectations give C=0 before turning on other fields. The weights g_p are one for Planck-normalized singlet drivers, f/F² for x=X/√f and (M/F)² for each of the twelve wall fields. The reference subtraction fixes a coordinate convention. Use j=1 and α₁=α₂=0 for the main calculation. The gauge functions use the chiral coordinates B+z. The geometric A,t use B_i r_i after accounting for the matter shift.

There is a local Heisenberg isometry of the logarithm at α=0. For a matter field y of weight g the translation y→y+δ must be accompanied by z_j→z_j+b_j g(conjugate(δ)y+|δ|²/2). This preserves the real argument and produces a current coupling to the axion. The general construction has a precedent in the [six-dimensional brane reduction, equations 21–23](https://arxiv.org/pdf/hep-th/0504091#page=11). That compactification uses a different quotient. Here the current normalization, placement, common weights and absence of other contact interactions are hypotheses. The superpotential breaks the translation. Its use specifies a candidate kinetic action without imposing an exact symmetry on the interacting theory.

For a_i=b_i ∂_i w+α_i w, exact inversion of this non-diagonal metric gives

    exp(−k) V/f² = Σ |r_i a_i−w|² − 3 |w|²
                  + r_j [Σ |∂_p w+g_p conjugate(y_p) a_j|²/g_p + ΔCW].

Keep the [V146 loop prescription](SUSY_V146_SUPERGRAVITY_CANCELLATION_AUDIT.md) with the breaking-source factor r_j and the same reference subtraction. Use the wall superpotential, X source, wall-dependent threshold monomials and adjustable coefficient c P₀ of V146. All derivatives of the log arguments, the inverse metric and P₀ are retained. F=2.435×10¹⁸ GeV. The frozen heavy spectrum inside the loop, the finite subtraction and the neglect of other local and gravitational corrections limit this calculation.

## Change of hidden regime

Return to S_b=48 and S_h=80 at the reference point. Use the original SU(3) baryon operators suppressed by M. Omit the [V145 extra triplet pairs](SUSY_V145_RADIATIVE_WALL_AND_BREAKING_AUDIT.md) at 20 v₃. Their threshold would be inconsistent with this choice of hidden action. Keep the seven-pair visible spectrum. With the old κ=0.04 the larger quark mass reaches {raw["hierarchy"][1]["quark_over_M"]:.3f} M. Use κ=0.20 to improve the separation, maintaining the target gauge-mediation scale of 400 TeV. This changes f, an independent input. The new calculation makes no claim about the original small-mass vacuum.

For N_f=N_c=n, let D be the dimensionless singlet mass matrix, with physical quark mass matrix F D. Write ρ_nⁿ=C_n exp(q_n·z) using V146's wall monomials, c_n=v_n²/f, v₂=M exp(−12), v₃=M exp(−40/3). Integrating out massive quarks gives

    Λ_YM^(3n) = v_n^(2n) ρ_nⁿ det(F D)
    w_n = c_n [n ρ_n (det D)^(1/n) − tr D].

This is the [massive SQCD matching relation, equation 4.10](https://arxiv.org/pdf/hep-th/9509066#page=16) with the chosen target term. On D=d_n I/√n choose the root locally equal to d_n/√n, including its sign. This gives precisely the V146 trace superpotential √n c_n d_n(ρ_n−1). It justifies keeping the coupled equations while changing which transverse degrees of freedom propagate at low energies. A separated confining scale and a gapped supersymmetric pure gauge sector are assumed.

| Sector | Strong scale (GeV) | Pure-gauge scale (GeV) | Quark mass (GeV) | Quark mass / M | Driver auxiliary / quark mass² |
| --- | ---: | ---: | ---: | ---: | ---: |
{masses}

The masses and scales here are holomorphic matching estimates. The one-loop inverse gauge couplings at quark decoupling are {r["hierarchy"][0]["inverse_alpha_one_loop"]:.3g} and {r["hierarchy"][1]["inverse_alpha_one_loop"]:.3g}. In particular SU(2) has appreciable interaction strength. No precise confinement spectrum is inferred. Some wall eigenvalues lie above the hidden thresholds. Testing the local curvature of the retained potential in those directions is a static check, without computing their pole masses or diagonalizing the full high-energy theory.

### Instability and a singlet repair

For unit trace-norm fluctuations, expand the determinant on a traceless generator or eliminate the massive composite baryons by their holomorphic equations. With W/(f F) containing m_eff T²/2, this yields

    m_traceless = −√n c_n ρ_n / d_n
    m_baryon = −√n c_n ρ_n^(n−1) ε_n² / d_n,   ε₂=1, ε₃=v₃/M.

For baryons the quadratic composite entry is c_n d_n ρ_n^(1−n)/√n, with off-diagonal mixing c_n ε_n. Eliminating the composite gives the negative mixing squared divided by its diagonal entry. The opposite baryon combination interchanges the real and imaginary spectra. This uses holomorphy for the superpotential only. Unknown strong corrections to the singlet metric remain possible.

The common logarithm with X gives the weakly lifted SU(3) baryon drivers a negative contribution. In the limit of pure X breaking and negligible holomorphic spectator mass, the mixed curvature gives m²≈m₃/₂²−3m₃/₂². The unmixed calculation has **60 positive and four negative real modes**. The earlier diagonal Kähler metric missed this particular effect.

Use the existing V143 partners H and Htilde of the two singlet baryon drivers D_B and D_Btilde. Their scalar normal weights are zero, while both drivers have weight two. In physical field units with P₀ dimensionless add

    W_pair = M P₀ H Htilde + μ (D_B H + D_Btilde Htilde).

The two mixed bilinears and the partner mass have weight two. Opposite partner baryon numbers conserve the vector charge. No new multiplet is required. Eliminating H,Htilde gives −μ² D_B D_Btilde/(M P₀), and the induced metric adds |μ/(M P₀)|² to each driver weight inside C. Both P₀ derivatives of this pullback enter the curvature. This is a new mixing assumption. Choose μ=v₃ for the benchmark. In the limit μ→0 an independent simultaneous sign flip of H,Htilde is restored in these interactions.

| μ / v₃ | First m² (GeV²) | Second m² (GeV²) | Negative real modes |
| ---: | ---: | ---: | ---: |
{mix}

The two mass crossings are at {low:.6g} and {high:.6g} in units of v₃. The mixing acts quadratically on zero-background fields, leaving the coupled stationary solution unchanged. The table tests a wide range without a precise relation between μ and v₃.

## Stability, gauge matching and sensitivity

The 17 coupled complex coordinates consist of two moduli, two trace drivers, X and twelve wall fields. There are 3+8 traceless drivers and 2+2 baryon drivers. The **32 complex coordinates give 64 real modes**. The 30 real composite coordinates counted in V146 have been integrated out. The O'Raifeartaigh partners and visible messengers pass their leading rigid threshold checks separately. No positive eigenvalue is assigned to an omitted sector.

The coupled solve imposes stationarity and zero energy simultaneously. The mass matrix is transformed by the inverse vielbein before diagonalization. Independent tests differentiate the complex potential along eigenvectors and directly invert the Hermitian metric with the partner pullback. The zero-energy fit is repeated for each slope pair. The slope tests hold the other inputs fixed.

| α₁ | α₂ | SU(2) quark / pure-gauge scale | SU(3) quark / M | Minimum mass (GeV) |
| ---: | ---: | ---: | ---: | ---: |
{slopes}

All sampled points have 64 positive modes. Placing the current in the other logarithm gives {alt["minimum_mass_GeV"]:.2f} GeV for the lightest mode. These finite tests establish local examples. They do not bound every Kähler correction between the samples. The main geometric solution has A={r["geometric_area"]:.8g}, t={r["geometric_t"]:.8g}, gravitino mass {r["gravitino_GeV"]:.5g} GeV and f={tree["breaking"]["f_GeV2"]:.5g} GeV².

Refit the three V145 running scales and adjust the bare messenger mass and f to restore the physical threshold and leading gauge-mediation scale. With a common messenger metric 1/r_j, the mass is exp(k/2) r_j times the holomorphic mass. The splitting uses the auxiliary derivative of the holomorphic mass divided by that mass. Small gravity-mediated soft terms, other wavefunction thresholds, messenger Yukawa running and unknown ultraviolet boundary terms are omitted. The fit gives M={tree["fit"]["M_GeV"]:.6g} GeV, Λw/M={tree["fit"]["wall_over_M"]:.4g} and a maximum visible action residual {r["gauge"]["max_visible_action_residual"]:.3g}. The alternate geometry and slope probes are stability tests at fixed gauge inputs. Their matching residuals are stored separately.

### A calculable kinetic correction

For unit quark Yukawas and rigid canonical quarks, the chiral determinant has two sets of n color copies. For a signed diagonal mass eigenvalue d in Planck units the induced change of C in a scheme normalized at L=M/F is

    ΔC = a |d|² [2 − log(|d|²/L²)],   a=n/(16π²).

The logarithm follows from the [one-loop chiral Kähler determinant](https://arxiv.org/abs/1205.3492). The finite kinetic constant is a convention. Putting the correction inside the same log is a modeling choice. The leading diagonal metric factors are {fixed["driver_metric_leading_log"][0]:.5f} and {fixed["driver_metric_leading_log"][1]:.5f}. SU(2) uses the equivalent four-doublet Pfaffian description. There is no analogous renormalizable SU(3) baryon-driver Yukawa below M.

Use the local holomorphic coordinate Y=s d (s d/L)^(−a)/(1−a), s the sign at the background. Its squared norm reproduces |d|²+ΔC through first order in a. Apply the map to diagonal entries before taking the traceless derivative, including the induced second-order trace shift. At a scalar matrix the flavor symmetry relates these to the other traceless directions. Transform the trace superpotential and its first three derivatives consistently. The trace reference length is √n L. The powers beyond linear order in a specify a local completion, with no two-loop accuracy claimed. Strong Kähler thresholds, finite contact terms, and derivatives of the ultraviolet matching data remain uncertain.

At the old point, applying this correction before adjusting any coefficient gives **V={fixed["energy_before_readjustment_GeV4"]:.4g} GeV⁴** in the specified scheme. The relative readjustment of c needed after relaxing the fields is {fixed["relative_c_change"]:.4g}. With fixed gauge inputs the action residual becomes {fixed["gauge"]["max_visible_action_residual"]:.3g}. Repeating the gauge fit brings it to {loop["gauge"]["max_visible_action_residual"]:.3g}. All 64 eigenvalues remain positive.

The main cancellation has |dV/d log c|={r["dV_dlog_c_abs_GeV4"]:.4g} GeV⁴. At the illustrative 10⁻⁴⁷ GeV⁴ tolerance this requires relative precision **{r["precision_for_1e_minus_47"]:.3g}**. A numerical root with 145-digit arithmetic provides no physical protection against the correction just computed.

## Can a symmetry cancel the energy?

At zero matter the two geometric logarithms give a squared Kähler gradient of two. The usual no-scale cancellation requires three and a superpotential independent of the cancelling direction. The shape field is fixed by the hexagonal quotient, and both geometric moduli enter the condensates. Appending a separate no-scale spectator to the existing breaking model would still leave its positive X contribution.

Test a different breaking mechanism. Replace the linear f X source and its kinetic term by an independent neutral coordinate U in Planck units. Locally this can be parameterized by X N₀ after wall breaking. Keep the other superpotential terms, including c P₀, with no U dependence at zero messenger and O'Raifeartaigh fields. Use an additive term in k

    −3 log h,   h = 1 − (U+conjugate(U))/√3 + ζ |U|⁴.

This changes the breaking sector. For ζ=0, k_U k^(U bar U) k_barU=3 everywhere on the chart. Solve D_base W=0 for the remaining fields. The energy cancels independently of the magnitude of W along this branch, with F_U nonzero. The example chooses c=1/√3 to set the scale. The classical spectrum has 62 positive modes and two exactly flat modes, as expected for [no-scale supergravity](https://arxiv.org/abs/2504.06190).

For ζ>0 the excess of that norm over three is 36 ζ |U|² to quadratic order. At ζ=1 both neutral real fields have mass 6 m₃/₂, and the 64-mode classical minimum has lightest mass {trial["quartic_minimum_mass_GeV"]:.4g} GeV. This deformation is an additional assumption. Related quartic stabilization mechanisms are reviewed in [Ellis et al., pp. 33–34](https://arxiv.org/pdf/2009.01709#page=33).

Two checks expose the missing protection.

1. A metric correction ε(U+conjugate(U))²/2 respects even the imaginary shift of the undeformed kinetic term. At U=0 the exact energy change is −3 ε m₃/₂² F²/(1+ε). For ε=10⁻⁶ this gives {trial["allowed_metric_change_1e_minus_6_GeV4"]:.4g} GeV⁴. The quartic term alone supplies no rule excluding that operator.
2. In the frozen canonical background couple the neutral field to messengers through m₀+κ F U and to A through h_Y F U P₀ A²/2, keeping the wall weights. Use the V145 rigid supertrace at the O'Raifeartaigh mass renormalization scale, with the new auxiliary scale and no constant subtraction. It gives a real-axis derivative {trial["rigid_loop_gradient_at_origin_GeV3"]:.4g} GeV³ at the origin. The loop alone has its local minimum near F Re U={trial["rigid_loop_stationary_U_GeV"]:.4g} GeV and contributes {trial["rigid_loop_at_stationary_GeV4"]:.4g} GeV⁴ there. Its absolute value is scheme dependent. The nonzero tadpole and allowed kinetic operator show why classical cancellation cannot be presumed to survive. This is a radiative diagnostic with fixed heavy backgrounds, without a coupled quantum minimum for the alternative model.

## Decision

**G1–G8 remain open.** The massive-flavor construction avoids the narrow Kähler centering in V146 and passes a projected local stability test after the singlet repair. A unique wall action and a radiatively protected energy cancellation have not been obtained. The visible matter vacuum, heavy-sector backreaction, compact equations, anomalies of the complete theory and tunnelling lifetime remain unresolved. The most discriminating next calculation is to match the localized kinetic and vacuum operators with a common supersymmetric regulator and test whether the interactions that generate gauge mediation enforce any relation between their finite parts.

Certificate SHA-256 core `{report["core_sha256"]}`.
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    report = build_report()
    if args.write:
        OUT_JSON.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n",encoding="utf-8",newline="\n")
        OUT_MD.write_text(render_markdown(report),encoding="utf-8",newline="\n")
    print(json.dumps({"version":report["version"],"core_sha256":report["core_sha256"],
                      "closed_gates":report["terminal_decision"]["closed_gates"]}))
