"""V163. A two-field vacuum adjustment test and a limit on conventional expansion."""

import argparse
import json
from pathlib import Path

import susy_v162_vacuum_clock_audit as previous
from susy_v150_visible_and_hidden_stability_audit import printable
import v163_action as action
import v163_era as era
import v163_evolution as evolution
import v163_vacuum as vacuum


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V163_TWO_FIELD_SCREENING_AUDIT"
OUT_JSON = ROOT/(STEM+".json")
OUT_MD = ROOT/(STEM+".md")
OUT_SVG = ROOT/(STEM+".svg")
PARENT = "7ef5a7b89abd065ec6905dcb25956366a7493ff5aca1964e810b9a08a1f2c08a"
common = previous.common


def inputs():
    parent = common.load_bound(previous.OUT_JSON,PARENT)
    for name,sha in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name)!=sha:
            raise ValueError("changed V162 component "+name)
    if (previous.render_markdown(parent)!=previous.OUT_MD.read_text(encoding="utf-8")
            or previous.render_figure(parent)!=previous.OUT_SVG.read_text(encoding="utf-8")):
        raise ValueError("changed V162 report")
    earlier = previous.inputs()[0]
    return parent,earlier


def build_report():
    parent,earlier = inputs()
    checks = action.audit()
    late = vacuum.audit(parent)
    histories = evolution.audit()
    bound = era.audit()
    paths = [Path(__file__)]+[Path(m.__file__) for m in (action,era,evolution,vacuum)]
    paths += [ROOT/("test_"+p.name) for p in paths]
    paths.append(ROOT/"v163_paper.py")
    report = printable(dict(
        version="V163",schema="susy_v163_two_field_v1",
        parent_core_sha256=PARENT,gate_ledger=parent["gate_ledger"],
        artifact_hashes={p.name:common.file_sha(p) for p in paths},
        previous_results=dict(V161_fraction=earlier["determinant"]["fraction"],
            V161_common_GeV4=earlier["protection"]["common_cost_GeV4"][1],
            V162_span=parent["extension"]["benchmark"]["maximum_span"]),
        checks=checks,vacuum=late,evolution=histories,era=bound,
        terminal_decision=dict(constant_translation_identity=True,local_late_checks_pass=True,
            conventional_duration_excluded_in_class=True,close_tested_research_direction=True,
            natural_scale_derived=False,full_radiative_protection=False,
            complete_theory=False,all_multiple_field_theories_excluded=False,closed_gates=[])))
    report["core_sha256"] = common.canonical_sha(report)
    return report


def bars(r):
    b = r["era"]["bounds"]
    m,d = r["era"]["examples"]
    return [("Nonpositive charge",b["nonpositive_N"]),("Positive charge, small z",b["positive_small_N"]),
            ("Positive charge, large z",b["positive_large_N"]),
            ("Dust comparison",m["duration_N"]),("Radiation comparison",d["duration_N"])]


def render_figure(r):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="440" viewBox="0 0 960 440">',
           '<title>Upper bounds on duration in e-folds and two comparison histories</title>',
           '<rect width="960" height="440" fill="#f6f9fa"/>',
           '<g font-family="Arial, sans-serif" fill="#143449" font-size="17">',
           '<text x="34" y="48" font-size="26" font-weight="bold">Can either field sustain ordinary expansion?</text>',
           '<text x="34" y="82">The first three bars are upper limits. The last two show the duration required in each example.</text>']
    for i,(name,length) in enumerate(bars(r)):
        y = 125+52*i
        color = "#a24c2c" if i<3 else "#096964"
        out.extend([f'<text x="34" y="{y+6}">{name}</text>',
                    f'<rect x="281" y="{y-12}" width="{243*length:.2f}" height="24" fill="{color}"/>',
                    f'<text x="{294+243*length:.2f}" y="{y+6}">{length:.3f}</text>'])
    out += ['<text x="34" y="405">Duration in e-folds, ln(a_end/a_start). The bound assumes a regular two-field model with bounded coupling slope.</text>',
            '</g></svg>']
    return "\n".join(out)+"\n"


def render_markdown(report):
    v,ev,era = report["vacuum"],report["evolution"],report["era"]
    b = era["bounds"]
    old = report["previous_results"]
    rows = "\n".join(f'| {row["n"]} | {row["e"]:.4g} | {row["start"]:.7g} | {row["end"]:.7g} |' for row in ev["response"])
    return f"""# Can two scalar fields screen vacuum energy and preserve matter?

**Abstract.** We test whether a second, dynamical field can separate a constant vacuum contribution from ordinary matter in a four-dimensional theory of gravity. The example has a stable late solution and can absorb arbitrary additive constants at fixed couplings. The same solution screens the leading response to pressureless matter and responds with the wrong sign to radiation. Allowing a nonzero conserved charge can imitate dust locally. An analytic bound shows why the agreement cannot last in the class tested here.

### Results across the three investigations

| Model | Conditional success | Limitation |
| --- | --- | --- |
| V161. Flavor rotation | Small mixing contribution | Charged leptons break the fit |
| V162. One scalar | Constant sources absorbed | Expansion limited to H < 2h |
| V163. Two scalars | Locally stable late solution | Conventional era below 1.67 e-folds |

In [V161](SUSY_V161_FLAVOR_ROTATION_AUDIT.md) we rotated the neutrino matrix while preserving its masses. The aligned scalar partners reduced the change from turning on mixing to {100*old["V161_fraction"]:.4g}% of the reference dark energy. The subtraction left out a common matching cost of {old["V161_common_GeV4"]:.5g} GeV⁴ at 10 TeV. The tau interaction also spoiled the relations under scale evolution.

In [V162](SUSY_V162_VACUUM_CLOCK_AUDIT.md) we replaced cancellation among particles by a rolling scalar. The logarithmic model screened every constant in its late solution. For a wider one-field family, assuming a connected set of stable histories and a specified matter epoch, the range of screened energies was bounded by {old["V162_span"]:.0f} reference densities.

### Decision

Close this research direction. Neither the quantum protection nor a standard expansion history has been obtained without additional assumptions. The bound applies to a defined two-field class. It leaves other theories and the particle spectrum undecided. All eight project gates remain open.

This is a computational research note. The calculations have internal algebraic and numerical checks. They have not undergone independent peer review or an observational fit.

## 1. The second field controls the coupling to expansion

Consider a spatially flat expanding universe with reduced Planck mass M, signature (−,+,+,+), constant source V and minimally coupled matter. The rolling scalar φ has X=−(∂φ)²/2, positive speed x=√(2X) and s=ln(x/x₀). Its coupling C depends on a canonical field χ. Use the following action density per invariant volume, with B>0 and C>0.

    L = M² R/2 − V − B s + (C(χ)/x) □φ − (∂χ)²/2 − U(χ) + L_m

The derivative coupling mixes gravity with the scalar. This extends [kinetic gravity braiding](https://arxiv.org/abs/1008.0048) and the [single-field self-tuning construction](https://arxiv.org/abs/2101.00965). The specific C(χ) model is an exploratory effective theory. The project has no six-dimensional derivation of it.

Changing V by ΔV and multiplying φ by exp(−ΔV/B) leaves the action invariant. The variable s shifts by −ΔV/B. This compensates the constant and leaves □φ/x unchanged. At fixed matter fields even the [V150](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) winding contribution can be translated formally. Its required change in s is {v["shifts"][1]["delta_s"]:.5g}. A derivative of that energy with respect to another field survives.

### Background equations

Use D for the cosmic time derivative, H=D ln a, y=Dχ and Cχ=dC/dχ. Integration by parts replaces the scalar derivative coupling by (3HC+DC)s−3HC on the homogeneous background. Varying the lapse before setting it to unity gives the energy equation. Variation of the fields gives

    x J = 3H C + DC − B,        D(a³ J) = 0
    3 M² H² = V + ρ_m + U + y²/2 + B s + x J
    Dy + 3H y + Uχ + Cχ (Ds + 3H) = 0
    −2 M² DH = ρ_m + P_m + y² + DC + x J − C Ds

If C is constant and J vanishes, the first equation fixes H. When χ moves, DC can compensate a change of H. This is the proposed way to recover the response to ordinary matter. Throughout this note V stays constant along each trajectory. Rescaling the clock to compare solutions does not demonstrate relaxation after a physical phase transition.

## 2. Testing both scalar modes

Set N=ln a and use a prime for d/dN. Define dimensionless variables and the departure E from the ordinary acceleration equation by

    z = C/(M² H),    b = B/(M² H²),    λ = M Cχ/C,    Y = y/(M H)
    v = λY = (ln C)′,     q = x J/B,     γ = −H′/H
    T = (ρ_m + P_m)/(M² H²),    E = 2γ − T,    1+q = z(3+v)/b

Here z denotes a coupling ratio. Redshift will be written out. The sign of q is fixed while x>0. An ordinary matter history in Einstein gravity with constant vacuum energy has E=0.

### Eliminating the gravitational constraints

We use the [multi-field scalar perturbation method](https://arxiv.org/abs/1308.4798). Choose uniform φ slices and keep the lapse and longitudinal shift. In local units M=H=1, let the lapse be A, curvature ζ, field perturbation d=δχ and fluid displacement f normalized by the fluid velocity. Write S=s−ln A. The terms needed for the velocity Hessian, with D denoting local time derivatives, are

    −3(1+Dζ)²/A + 3z(1+Dζ)(S−1) + λz(Y+Dd)S − A b S
    + (Y+Dd)²/(2A) + T (Df−A+1)²/(2 c_m²).

For a barotropic fluid take c_m²>0, with pressureless matter obtained by a limit. The momentum constraint gives A−1=t[Dζ+((Y+λz)d+T f)/2], with t=1/(1−z/2). For the gradients retain the time derivative of a t/H when integrating the curvature term by parts. Before the change of basis the curvature diagonal for the gradients is 2[(1+γ)t+t′−1], with t′=zt²(γ+v)/2. The code verifies a common transformation of the two quadratic matrices with columns (1/t,Y+λz,1), (0,1,0), (0,0,1).

    K = (3/2−λ²) z² − b q
    F = z + E − Y² − z v − (1/2+λ²) z²

The transformed diagonal entries are (K,1,T/c_m²) and (F,1,T). Thus both K and F must be positive. The squared propagation speed of the clock fluctuation is F/K and the canonical mode has speed squared one. These are short-wavelength conditions on regular patches. We assume regular continuation of these necessary inequalities through isolated constraint crossings. A persistently degenerate system requires a separate analysis.

## 3. A stable late solution and its matter response

Use the inherited target h={v["h_GeV"]:.6g} GeV and fit the model scales to it. Let w=χ/M, u=H/h and τ=h t_cosmic. The specific example is

    B = 3 M² h²,    C = M² h exp[(w+1/2)/2],    U = 3 h² χ²/2.
    u = 1,    w = −1/2,    q = 0,    s + V/B = 7/8.

At this solution K=5/4 and F=1/4. The homogeneous exponents per e-fold are −3 and −1.5 ± {v["linear_modes"]["imaginary"]:.5g} i after removing the trivial scalar origin. Starting at w=−0.49 with zero χ velocity and q=0.001 in vacuum gives H/h={ev["vacuum"][-1]["u"]:.9g} after four e-folds. This checks local relaxation in the example.

### Source response near the solution

For a subdominant fluid e=ρ_m/(M²h²) proportional to exp(−nN), take λ=1/2. Linearization gives

    δu = q − λ(δw′ + 3δw)/3,      q′ = −3q
    (1−2λ²/3)(δw″+3δw′) + 3δw = −λ n e/3.

Select the forced solution proportional to e without free oscillations or charge. Define R=3(u²−1)/e. Ordinary expansion gives R=1. The linear response is zero for dust (n=3) and −2/19 for radiation (n=4). Direct integration uses the full nonlinear equations and checks both the energy constraint and charge dilution.

| n | Initial e | Initial R | R after 0.5 e-fold |
| ---: | ---: | ---: | ---: |
{rows}

An independently chosen q=e/6 initially gives R={ev["charge_control"]["response"]:.6g} after half an e-fold for dust at initial e=0.001. This fits the amount of charge by hand. Charge redshifts like dust to first order, so it cannot also track the radiation source. The following duration test allows either sign and arbitrary initial amplitude.

## 4. How long can ordinary expansion last?

Consider any smooth potential and positive C in the action of section 1. Require a regular late point with H=h, constant χ and x, and positive K and F. There 3hC=B and z<2. Hence B/(M² h²)<6. During the tested interval assume

    H ≥ 5h,    γ ≥ 1.4,    |E| ≤ 0.1,    λ² ≤ 3/2.

The last condition holds for the exponential example. Extending the late slope restriction across the whole interval is an explicit assumption. The bound below uses only E≤0.1. It assumes the two-derivative system applies and the ordinary fluid is separately conserved.

### Bounds on the two possible charge signs

From F>0, z+0.1−z²/2 exceeds Y²+zv+λ²z². The latter is at least 3Y²/4 by completing the square, and at least z(2|v|+v) by the arithmetic mean inequality. This gives z<2.1 and −1.1<v<0.7. For the lower v bound use the square at z≤0.4 and v>−1+z/2−0.1/z above it. For positive v use Y² at z≤0.15 and v<(1−z/2+0.1/z)/3 above it.

Put r=b/z. Then (ln r)′=γ−v>0.7 and r(1+q)=3+v. For q≤0, F>0 in the equivalent form z+bq−z s′−(1/2+λ²)z²>0 implies s′<1. Thus q′=q(s′−3)≥0. Since 1+q>0, r can grow by at most 3.7/1.9. The duration is bounded by ln(3.7/1.9)/0.7.

For q>0, K>0 gives r>1.9−1.5z and r<3.7. For z<0.5 this implies r>1.15. For z≥0.5, b<0.24 gives r<0.48, forcing z>0.94. These two regions are disconnected. In the large region v>−0.64, hence (ln z)′=γ+v>0.76. Growth from 0.94 to 2.1 bounds that duration.

| Continuous interval | Maximum length in e-folds |
| --- | ---: |
| Nonpositive charge | {b["nonpositive_N"]:.6f} |
| Positive charge, small z | {b["positive_small_N"]:.6f} |
| Positive charge, large z | {b["positive_large_N"]:.6f} |

These are strict upper bounds on duration. They do not assert that a trajectory saturates any of them.

## 5. Comparison, quantum sensitivity and conclusion

For dust take ρ_m/(3M²h²)=(0.315/0.685)(1+redshift)³ using the [Planck reference](https://arxiv.org/abs/1807.06209). Between redshifts 50 and 5 the ordinary dust plus constant model requires {era["examples"][0]["duration_N"]:.4g} e-folds. A separate radiation example takes a factor of ten in scale factor, ending at ρ_rad/(3M²h²)=10⁶. Both examples lie inside the expansion envelope of section 4. They are theoretical comparisons, without a fit to observational data.

![Duration limits and comparison intervals]({OUT_SVG.name})

### What quantum corrections can change

Pure constant matter thresholds can be translated if the functional measure, regulator and states preserve the change of variables. A full quantum identity has not been established. The fitted second-field mass is {v["mass_GeV"]:.5g} GeV. To test a term allowed by the clock transformation, give one real spectator a squared mass m²+g(χ−χ₀)². Differentiating its [one-loop potential](https://arxiv.org/abs/hep-ph/0111209) twice at χ₀ gives

    ΔU″ = g m² [ln(m²/Q²)−1]/(16π²).

At Q=m=10 TeV the magnitude reaches the input curvature 3h² for |g|={v["loop"]["equal_size_coupling"]:.4g}. This is a matching sensitivity for a hypothetical portal. The model does not predict g. Setting it to zero by an additional symmetry could remove this example. It would leave the duration bound intact.

### Scope and reproducibility

The calculations exclude this mechanism under the stated assumptions. They do not exclude all multiple-field theories. No additional parameter search is justified within this class. The origin of h, quantum gravity, the full compactification and the [G1-G8 objectives](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) remain unresolved.

Rebuild the [data]({OUT_JSON.name}) and figure with `python -B susy_v163_two_field_screening_audit.py --write`. From a shell supporting wildcard expansion run `python -B -m pytest -q test_*v163*.py`. The optional PDF renderer uses ReportLab and Windows fonts. The data bind the V162 parent and the V163 analysis and test sources.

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
