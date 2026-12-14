"""V161. Test continuous flavor protection including the charged-lepton source."""

import argparse
import json
from math import log10
from pathlib import Path

import mpmath as mp

import susy_v160_pairing_and_inflation_audit as previous
from susy_v150_visible_and_hidden_stability_audit import printable
import v161_determinant as determinant
import v161_orbit as orbit
import v161_running as running
import v161_symmetry as symmetry


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V161_FLAVOR_ROTATION_AUDIT"
OUT_JSON = ROOT/(STEM+".json")
OUT_MD = ROOT/(STEM+".md")
OUT_SVG = ROOT/(STEM+".svg")
PARENT = "dcc974863169fd3c5d29d05f4b72309087db4d620bfedb7cdc8efdd411fa3a40"
common = previous.common


def inputs():
    parent = common.load_bound(previous.OUT_JSON,PARENT)
    for name,sha in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name)!=sha:
            raise ValueError("changed V160 component "+name)
    if (previous.render_markdown(parent)!=previous.OUT_MD.read_text(encoding="utf-8")
            or previous.render_figure(parent)!=previous.OUT_SVG.read_text(encoding="utf-8")):
        raise ValueError("changed V160 document")
    return parent,*previous.inputs()


def build_report():
    v160,v159,v158,v156,data = inputs()
    with mp.workdps(108):
        p = orbit.setup(v159,v158,v156,data)
        target = mp.mpf(str(v160["reference_Lambda_GeV4"]))
        angles = orbit.check(p)
        det = determinant.audit(p,target)
        flow = running.audit(p,data)
        protection = symmetry.audit(p,v160,det["variance_GeV4"])
        if (v160["pairing"]["positive"]!=76 or not v160["terminal_decision"]["isolated_pairing_solution"]
                or det["with_mu_fraction"]<=1 or det["fraction"]>=1
                or min(r["necessary_right_GeV"] for r in flow["rows"])<=10000
                or min(r["paired"]["minimum_scalar_GeV"] for r in det["cases"])<=0):
            raise ArithmeticError("review V161 decision")
        paths = [Path(__file__)]+[Path(mod.__file__) for mod in (orbit,determinant,running,symmetry)]
        paths += [ROOT/("test_"+path.name) for path in paths]
        report = printable(dict(
            version="V161",schema="susy_v161_flavor_rotation_v1",
            parent_core_sha256=PARENT,gate_ledger=v160["gate_ledger"],
            artifact_hashes={path.name:common.file_sha(path) for path in paths},
            scales_GeV=[5000,10000,20000],reference_Lambda_GeV4=target,
            orbit=angles,determinant=det,running=flow,protection=protection,
            terminal_decision=dict(isolated_orientation_below_reference=True,
                positive_matched_scalar_spectrum=True,continuous_rotation_obstructed_in_projection=True,
                initial_tau_assignments_excluded_up_to_10TeV_in_projection=True,
                joint_symmetry_derived=False,absolute_energy_protected=False,
                radiative_stability_verified=False,full_vacuum_verified=False,
                standalone_mechanism_viable=False,closed_gates=[])))
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_figure(report):
    d = report["determinant"]
    row = d["cases"][2]
    target = report["reference_Lambda_GeV4"]
    rows = [("Original soft terms",abs(row["unmodified"]["finite"][1])/target),
            ("Complementary masses",d["with_mu_fraction"]),
            ("Aligned, 10⁻¹⁰ mass² offset",abs(d["tolerance"]["probe_shift"])/target),
            ("Aligned and matched",d["fraction"])]
    def x(power):
        return 345+19*power
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="504" viewBox="0 0 1120 504">',
           '<title>V161 sensitivity of the neutrino mixing contribution</title>',
           '<desc>Only the matched masses with left-right mixing canceled give an orientation change below the dark energy reference.</desc>',
           '<rect width="1120" height="504" fill="#f6f9fa"/>',
           '<g font-family="Arial, sans-serif" fill="#193347" font-size="16">',
           '<text x="36" y="48" font-size="28" font-weight="bold">How much energy does turning on neutrino mixing change?</text>',
           '<text x="36" y="83">Absolute one-loop change divided by the dark energy reference at a 10 TeV matching scale. Initial tau state 3.</text>',
           '<rect x="250" y="139" width="95" height="218" fill="#ddefe9"/>',
           '<text x="345" y="125" text-anchor="middle" font-weight="bold" fill="#126861">Reference</text>']
    for power in range(-5,31,5):
        color = "#126861" if power==0 else "#cdd9df"
        out += [f'<path d="M{x(power)} 139 V357" stroke="{color}"/>',
                f'<text x="{x(power)}" y="382" text-anchor="middle">{power}</text>']
    for i,(name,value) in enumerate(rows):
        y = 166+54*i
        color = "#126861" if value<1 else "#ae472b"
        end = x(log10(value))
        out += [f'<text x="36" y="{y+6}">{name}</text>',
                f'<path d="M345 {y} H{end:.2f}" stroke="{color}" stroke-width="4"/>',
                f'<circle cx="{end:.2f}" cy="{y}" r="7" fill="{color}"/>',
                f'<text x="1067" y="{y+6}" text-anchor="end" font-weight="bold" fill="{color}">{value:.3g} ×</text>']
    out += ['<text x="582" y="414" text-anchor="middle">Base-10 logarithm of the ratio</text>',
            '<text x="36" y="460">Alignment cancels the left–right scalar mixing. The tau interaction spoils it under scale evolution.</text>',
            '<text x="36" y="484">The comparison removes the common energy cost of the new heavy scalars.</text>',
            '</g></svg>']
    return "\n".join(out)+"\n"


def render_markdown(report):
    o,d = report["orbit"],report["determinant"]
    case,t = d["cases"][2],d["tolerance"]
    flow = report["running"]
    h,s = flow["history"],flow["local"]
    neutral = flow["neutral"]
    neutral_coeff = ", ".join(f'{r["numeric_cos4_GeV4"]:.5g}' for r in neutral)
    y = report["protection"]
    a,_,b = d["left_squared"]
    chi = y["singlet_metrics"]
    controls = "\n".join(
        f'| {r["tau_state"]} | {r["angle"]:.6g} | {r["even_constant_max"]:.5g} | '
        f'{r["odd_linear_max"]:.5g} | {q["unmodified"]["finite"][1]:.5g} |'
        for r,q in zip(o["angles"],d["cases"],strict=True))
    betas = "\n".join(
        f'| {r["tau_state"]} | {r["tau_change_GeV2"]:.5g} | {r["delta_st4_beta_GeV4"]:.5g} | '
        f'{r["abs_beta_bound_10TeV_GeV4"]:.5g} | {r["necessary_right_GeV"]/1000:.5g} | '
        f'{k["required_beta_cos4_GeV4"]:.5g} |'
        for r,k in zip(flow["rows"],flow["harmonics"],strict=True))
    return f"""# V161. Can a common flavor symmetry protect the vacuum?

**Retire this rotation as a standalone solution to the vacuum energy problem.** It solves a narrower problem. With the measured mixing pattern used in the fit, the change in the neutral one-loop energy can be as small as {case["paired"]["euclidean"]:.6g} GeV⁴. That requires two new relations among soft terms. The charged tau interaction spoils both. An angular identity below excludes continuous protection in the tested class even with arbitrarily heavy singlet scalars.

The small number is the **difference when a mixing interaction is switched on**. It excludes the energy common to both settings. The matched neutral scalars have positive squared masses. The full vacuum energy and the stability of the complete quantum vacuum remain undetermined. All eight gates stay open.

![Change from switching on mixing at the same background]({OUT_SVG.name})

## 1. Change the mass matrix while retaining the masses

Start from [V160](SUSY_V160_PAIRING_AND_INFLATION_AUDIT.md). Grant its fitted cancellation for C,T,D,E, with W_fl = λD(C²−u²)+κECT, u=10⁴ GeV and the same omitted operators, including ζXC². Use C=u, D=E=T=0 and zero slepton backgrounds. The new Dirac operator is bilinear in matter at fixed Higgs expectation. It leaves the old tree Hessian block intact there. This grants the previous cancellation the most favorable starting point. It does not derive its kinetic terms.

An additive odd mass in V160 increased the sum of squared masses. Instead try a rotation. The motivation is to test a [pseudo-Goldstone flavor idea](https://arxiv.org/abs/hep-ph/0505124) with more than one source of symmetry breaking, as in [collective breaking](https://arxiv.org/abs/hep-ph/0502182). The ansatz and the following determinant test are specific to this calculation.

Use P=diag(−1,−1,1), t=(0,0,1)ᵀ and Tτ=tt†. Work with conjugated left rows and a new choice of singlet basis. Put U equal to the complex conjugate of the [V156](SUSY_V156_INFLATION_AND_FLAVOR_AUDIT.md) mixing matrix. With Mν=diag(mᵢ), take m★=U Mν U†. Its left Gram matrix agrees with the rounded V159 target to {o["gram_error"]:.3g} in relative Frobenius norm. The masses, mixing angles and phase are inputs.

For each initial tau eigenstate j, rephase column j of U to w with t†w positive. Set θ=acos(t†w), e=(w−t cos θ)/sin θ and J=e t†−t e†. Then J³=−J and PJP=−J. Define

    V₀ = exp(−θJ) U,    m₀ = V₀ Mν V₀†,    c = α C/u,
    m(c) = exp(θ c J) m₀ exp(−θ c J),    Wν = Lᵀ [m(c)/v_u] Nᶜ H_u.

The inverse on the right makes the operator holomorphic for complex C. For real c the singular values stay fixed. Also m(−c)=P m(c) P. At α=0, tau is unmixed. At α=1, m=m★. Both settings have C=u. Setting C=0 physically would change F_D. Comparing α values tests sensitivity to a coupling, without claiming a transition between vacua or an energy splitting of the parity partners.

The [V159](SUSY_V159_SHIFT_AND_FLAVOR_SELECTION_AUDIT.md) selection permits equal-sign entries proportional to η and opposite-sign entries proportional to C/M_wall, each multiplied by a function of ζC²/u² at ζ=1. The table divides out these factors for the constant and linear terms at α=1. The nonlinear coefficients and the scale u in the series are assumed. This gives a local interaction without establishing a cutoff at M_wall.

| Initial tau state | θ in radians | Largest even coefficient | Largest odd coefficient | ΔV with original soft terms in GeV⁴ |
| ---: | ---: | ---: | ---: | ---: |
{controls}

A real shift c→c+s with G=exp(θsJ), L→G⁻ᵀL and Nᶜ→G Nᶜ preserves the isolated Dirac interaction. Two tests prevent its promotion to a symmetry of this action.

* W_fl fixes C²=u². The shift changes the hidden constraint. The V160 kinetic fit does not repair the superpotential.
* The charged-lepton coupling distinguishes the tau projector. For H=m m†, the basis invariant ‖[Tτ,H]‖²_F is initially zero and ends at {y["final_commutator_GeV4"]:.6g} GeV⁴, twice the tau-weighted variance of mᵢ². A common unitary basis change preserves this invariant. Rotating the charged sector along with the neutrinos would remove the physical change of mixing.

## 2. A cancellation with heavy scalar partners

In the [Dirac sneutrino limit](https://arxiv.org/pdf/1304.6103#page=11) use the V160 scalar mass squared matrix. Take real z=Aν−μ cot β, and denote the soft blocks by L and R. L includes the electroweak D shift from [V150](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md). For real c, H=m².

    S = [ L+H   z m ]       L = a I + (b−a) Tτ
        [ z m   R+H ]       R = b I + (a−b) Tτ   (new choice)
    a = {a:.10g} GeV²,     b = {b:.10g} GeV².

The new singlet masses complement the doublet splitting. Δ denotes subtraction of the α=0 result at fixed soft terms. ΔStr M²=0. Direct expansion gives ΔStr M⁴=4 tr[(L+R+z²I) ΔH]=0 for any common z. This cancels the explicit subtraction-scale dependence in this difference. A finite term can still survive.

### Independent determinant calculation

Write x=k² in Euclidean signature, pᵢ=|(exp(θcJ)V₀)τᵢ|², and dᵢ=(x+a+mᵢ²)(x+b+mᵢ²)−z²mᵢ². The fermion eigenvalues cancel. For the complex scalars the exact determinant ratio is

    D(x) = det(x I+S(c))/det(x I+S(0))
         = 1 + (a−b)² Σᵢ<ⱼ pᵢ pⱼ (mᵢ−mⱼ)² [(mᵢ+mⱼ)²−z²] / (dᵢ dⱼ).
    ΔV = ∫₀^∞ x log D(x) dx / (16π²).

To see this, take the unperturbed 2×2 blocks Gᵢ with diagonal entries x+a+mᵢ², x+b+mᵢ² and off-diagonal entry z mᵢ. The tau projector gives a rank-two update. Dividing out ∏ dᵢ leaves det(I+diag(b−a,a−b) Σ pᵢ Gᵢ⁻¹). Each single-state result is one because exchanging the two diagonal entries preserves dᵢ. Expanding the quadratic determinant of the weighted sum gives the displayed pair terms.

For z=0, log(1+y)≤y and dᵢ≥(x+b)² give the bound

    0 ≤ ΔV ≤ (a−b)² Var_p(mᵢ²)/(96π² b²) = {d["upper_bound_GeV4"]:.6g} GeV⁴ at c=1.

The variance changes with the angle. For example, state 3 gives {d["samples"][-1]["euclidean"]:.6g} GeV⁴ at c=7/8, above the endpoint bound. For any probability row p, the variance is at most the mean squared displacement from the midpoint of the squared-mass interval. This is bounded by (max mᵢ²−min mᵢ²)²/4. Thus **every real angle** satisfies ΔV≤{d["all_angle_bound_GeV4"]:.6g} GeV⁴ under exact alignment and complementary masses.

The second implementation diagonalizes the full complex matrices at 108 decimal digits and uses the [one-loop effective potential](https://arxiv.org/abs/hep-ph/0111209) with kernel s²[log(s/Q²)−3/2] for mass squared s. The Euclidean integral and this spectral sum agree within 10⁻⁷⁶ GeV⁴ for the matched checks. Numerical precision resolves cancellations inside the assumed model. It does not increase the precision of the inputs.

| With complementary masses | z in GeV | ΔV in GeV⁴ | Magnitude / reference |
| --- | ---: | ---: | ---: |
| Aν=0 | {case["with_mu"]["z_GeV"]:.7g} | {case["with_mu"]["euclidean"]:.6g} | {d["with_mu_fraction"]:.5g} |
| Aν=μ cot β | 0 | {case["paired"]["euclidean"]:.6g} | {d["fraction"]:.5g} |

Both rows apply to all three initial states at Q=5,10,20 TeV with parameters held fixed. The lightest matched neutral scalar mass is {case["paired"]["minimum_scalar_GeV"]:.6g} GeV. The [reference density](https://arxiv.org/abs/1807.06209) inherited from V159 is {report["reference_Lambda_GeV4"]:.6g} GeV⁴. The aligned result is below it. Its sign is positive and p is mixed, so this point is not an exact zero.

For state 3, |z| reaches one reference in magnitude at {t["z_limit_eV"]:.6g} eV, only {t["relative_z_limit"]:.4g} of the original |μ cot β|. At z=0 vary Rττ alone by 10⁻¹⁰ a. The shift from switching on mixing becomes {t["probe_shift"]:.5g} GeV⁴. A symmetric finite difference at Q=10 TeV gives a local fractional variation of {t["local_relative_R_for_one_reference"]:.4g} per reference. The tests also evaluate that much smaller step directly. This last sensitivity depends on the subtraction prescription.

## 3. What it costs to put the singlet scalars there

The gauge doublets and singlets are inequivalent representations. An internal linear symmetry commuting with the present gauge group cannot simply exchange them. The neutral contact X†X Nᶜ†Nᶜ can have an independent coefficient from the doublet contact. As a trial, use the V160 first-log matter response for Nᶜ with no holomorphic mass in the zero-portal limit. To obtain a soft entry d use

    ln Z = −χ (|X|²−x₀²)/M_wall²,    k=(d₀−d)/ρ,    χ=−k(M_wall/F)².

Here F is the reduced Planck mass, x₀ is the reference X and ρ,d₀ are V160's local curvature data. This requires χ≈{chi[0]["chi"]:.6g} and {chi[1]["chi"]:.6g}, equivalent to suppression scales M_wall/√χ near {chi[0]["scale_GeV"]:.3g} GeV. This inverts the mass formula. It does not produce a messenger theory, correlate the trilinears or forbid the omitted operators.

At α=z=0, switching R from zero to the complement changes Str M⁴ by 2 tr(R²)+4 tr(R m₀†m₀) = {y["common_st4_change_GeV4"]:.6g} GeV⁴ for state 3. The common one-loop threshold changes by {y["common_cost_GeV4"][1]:.6g} GeV⁴ at 10 TeV before any new matching counterterm. Even the neutral sector alone has Str M⁴≥2 tr L²={y["neutral_st4_lower_bound_GeV4"]:.6g} GeV⁴ for positive semidefinite soft blocks. The portal subtraction removes common terms like these. Other fields and the vacuum counterterm can contribute with either sign. These thresholds by themselves do not determine the cosmological constant.

## 4. Does the cancellation survive scale evolution?

Use the charged-lepton part of the [one-loop supersymmetric equations, Appendix A](https://arxiv.org/pdf/hep-ph/9510309#page=23) in the Dirac limit. The dot means d/d ln Q. Keep only the tau Yukawa among charged leptons as in V150. At alignment the flavor-dependent sources at leading order in the tiny neutrino Yukawas are

    ε = yτ²/(16π²),     Σ = m²_L3,soft + m²_E3 + m²_Hd + Aτ²,
    L̇ = 2 ε Σ Tτ,       Ṙ = 0,      ṁ = ε Tτ m,
    d(Aν,τ − Aν,12)/d ln Q = 2 ε Aτ.

Aν here denotes the trilinear coefficient divided by its row Yukawa. A common μ cot β cannot cancel different rows. At 10 TeV, yτ={s["y_tau"]:.6g} and Σ={s["sigma_GeV2"]:.7g} GeV². The doublet splitting runs at {s["delta_beta"]:.6g} GeV² per unit ln Q. The trilinear difference runs at {s["z_beta"]:.6g} GeV per unit ln Q. Integrating the former source from the universal boundary at {h["start_GeV"]:.6g} GeV reproduces the V150 splitting of {h["integrated_GeV2"]:.8g} GeV². The formal integrated trilinear difference is {h["integrated_A_difference_GeV"]:.5g} GeV if the same Dirac equations apply throughout. The local test requires no such extrapolation.

This is a necessary tangency test for the **portal part** of Str M⁴. Subtract the pure soft term at each background before taking its running. Terms proportional to Yν² in soft beta functions then enter that part at order Yν⁴ and are omitted. Universal mass shifts multiply Δ tr H=0. Universal rescalings of m multiply the initially vanishing difference. The mixed scalar block enters quadratically at z=0. This truncation does not include the running of the common energy, counterterms, extra mediators or a complete two-loop potential.

### At the target angle

Let Dτ=H★,ττ−mⱼ² and K=tr[R(m★†Tτ m★−m₀†Tτ m₀)]. Even granting ΔStr M⁴=0 at matching, differentiation gives

    d ΔStr M⁴ / d ln Q = 8 ε [(Σ+b) Dτ + K].

For any 0≤R≤r² I, the positive quadratic forms give −r² mⱼ² ≤ K ≤ r² H★,ττ. For Dτ>0 cancellation therefore requires r²≥(Σ+b)Dτ/mⱼ². For Dτ<0 it requires r²≥(Σ+b)|Dτ|/H★,ττ. This bound allows independent right orientations at the two endpoints. A mass above the bound is only a necessary condition.

| Initial state | Dτ in GeV² | Derivative for complement | Lower bound on magnitude for r≤10 TeV | Necessary r in TeV | Required cos(4φ) coefficient |
| ---: | ---: | ---: | ---: | ---: | ---: |
{betas}

The derivative, its lower bound and the last column are in GeV⁴. Direct symmetric differences of the six scalar and three Dirac eigenvalues reproduce the derivatives. No positive semidefinite R with eigenmasses up to 10 TeV can cancel this source in any of the three assignments.

### For the entire continuous rotation

There is a stronger obstruction when the whole one-parameter family is to be protected. Fix the rotation of section 1 and allow an arbitrary constant Hermitian R, with no upper mass bound. In the rotating plane put φ=θc, d=t†m₀t=mⱼ, A=e†m₀e, q=e†m₀²e−d² and g=t†Rt−e†Re. The coefficient of cos(2φ) in the initial ΔStr M⁴ is

    −2 q [g−(a−b)].

Indeed Hττ=d²+q sin²φ and the ee entry has the opposite variation. Off-diagonal entries give first harmonics and sin(2φ). For every fitted state q≠0, so invariance forces g=a−b.

Now consider the tau derivative. The term proportional to Dτ has at most frequency two. In K, the vector m(φ)t has plane components (d−A) sin φ cos φ and d cos²φ+A sin²φ along e and t. Its transverse component is linear in sin φ. Only the two diagonal plane terms can produce cos(4φ). The coefficient in the derivative is therefore

    ε g (d−A)² = ε (a−b) (d−A)² > 0.

The last column gives this coefficient. The code checks both harmonics by a 16-point Fourier sum of the unexpanded matrix traces, including a control with complex off-diagonal R. These trigonometric polynomials have degree at most four. Constancy on any open angle interval would force the coefficients to vanish identically. The contradiction survives increasing the singlet masses. It is specific to this rotation, angle-independent soft matrices, z=0 at matching and the stated running. It leaves room for additional interactions that modify the source.

### Restoring the soft mass response

The preceding derivative isolates the portal. A potential loophole is that the two choices of angle also induce different running of the soft terms themselves. Restore this effect in the neutral scalar and Dirac supertrace at fixed Higgs background, using [equations 67–69](https://arxiv.org/pdf/hep-ph/9510309#page=23). Set fν=1/(16π²v_u²), ℓ=L−D_EW I, G=m†m and γ=m²_Hu+|Aν|². At the aligned point, add the following sources to the first calculation. The braces denote an anticommutator.

    δL̇ = fν ( {{ℓ,H}} + 2 m R m† + 2 γ H )
    δṘ = 2 fν ( {{R,G}} + 2 m† ℓ m + 2 γ G )
    δṁ = 3 fν H m.

The extra contribution to the fourth harmonic comes from 4 tr(L δL̇ + R δṘ). Its two mixed terms give 24 fν (b−a) K plus terms of frequency at most two. Other traces reduce by cyclicity to powers of H or G against a single fixed matrix and cannot supply a fourth harmonic. The neutral derivative now has coefficient

    [ε − 3 fν (a−b)] g (d−A)².

**The correction reverses the sign and leaves the obstruction in place.** Direct differentiation of the neutral trace followed by the Fourier sum gives {neutral_coeff} GeV⁴ for states 1, 2 and 3. At g=a−b≠0, canceling just this harmonic would require a−b=yτ² v_u²/3={neutral[0]["required_gap_GeV2"]:.6g} GeV². The inherited splitting is {h["integrated_GeV2"]*-1:.7g} GeV². A control with the hypothetical critical splitting recovers zero for this harmonic alone. It does not solve for the other coefficients.

This second calculation keeps the neutral mass response within the Dirac effective theory. The earlier 10 TeV endpoint inequality applies only to the subtracted portal test. Neither derivative computes the scale dependence of a physical cosmological constant. A complete test would include all charged fields, the rest of the coupled spectrum, matching, vacuum shifts and the running counterterm.

## Decision and reproducibility

Keep the finite determinant identity, the small conditional threshold and the two tests of scale evolution. **Stop tuning constant singlet masses in this branch.** A new model would need to derive the mass and trilinear relations, contribute an opposing fourth harmonic or change the rotation, and account for the common vacuum energy. A fit at one angle cannot accomplish those tasks. The hidden ζ operators, compactification, flux selection and cosmological history remain unresolved. No G1–G8 gate closes.

Regenerate the [numerical record]({OUT_JSON.name}) and figure with `python -B susy_v161_flavor_rotation_audit.py --write`. Run `python -B -m pytest -q test_v161_orbit.py test_v161_determinant.py test_v161_running.py test_v161_symmetry.py test_susy_v161_flavor_rotation_audit.py`. Each run binds the V160 report and the source and test files. Values in the record are rounded after the high-precision calculations.

Certificate SHA-256 core `{report["core_sha256"]}`.
"""


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    report = build_report()
    if args.write:
        OUT_JSON.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n",encoding="utf-8",newline="\n")
        OUT_MD.write_text(render_markdown(report),encoding="utf-8",newline="\n")
        OUT_SVG.write_text(render_figure(report),encoding="utf-8",newline="\n")
    print(json.dumps({"version":report["version"],"core_sha256":report["core_sha256"],
                      "closed_gates":report["terminal_decision"]["closed_gates"]}))
