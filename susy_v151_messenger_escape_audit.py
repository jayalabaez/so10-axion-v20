"""V151. Messenger escape, a coupled saddle and conditional decay bounds."""

import argparse
import json
from math import ceil, floor
from pathlib import Path

import mpmath as mp

import susy_v150_visible_and_hidden_stability_audit as previous
import v151_action_bounds as actions
import v151_messenger_escape as messenger
import v151_supergravity_path as gravity
import v151_visible_path as higgs


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V151_MESSENGER_ESCAPE_AUDIT"
OUT_JSON = ROOT / (STEM+".json")
OUT_MD = ROOT / (STEM+".md")
PARENT_CORE = "7cf695d915762bcfcc5ff6a9f7d9c7b15fa07892af906b370f7baf792357f122"
common = previous.common


def inputs():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name)!=digest:
            raise ValueError("changed V150 artifact "+name)
    if previous.render_markdown(parent)!=previous.OUT_MD.read_text(encoding="utf-8"):
        raise ValueError("changed V150 report")
    if (parent["top_stop_joint"]["total_positive_zero_negative"]!=[159,3,0]
            or parent["top_stop_joint"]["active_chiral_components"]!=45):
        raise ValueError("unexpected parent branch")
    return parent,previous.inputs()


def experiment(parent,strength,cutoff):
    with mp.workdps(64):
        model = messenger.Escape(parent,strength,cutoff)
        marks = model.landmarks()
        bound = actions.bounds(model)
        return dict(winding_strength=model.strength,split_limit=model.cutoff,
                    false_energy_in_f2=model.vf,landmarks=marks,bounds=bound)


def build_report():
    parent,ancestor = inputs()
    path = gravity.check_path(ancestor["refitted_inputs"])
    central = experiment(parent,1,".01")
    trials = [experiment(parent,a,c) for a,c in
              [(0,".01"),(ancestor["kernel"]["gauge_interpolation_ratio"],".01"),
               ("1.5",".01"),(1,".001"),(1,".05")]]
    if (abs(path["saddle"]["r"]-central["landmarks"]["peak_r"])>.1
            or min(x["bounds"]["action_lower"] for x in trials+[central])<1.e14):
        raise ValueError("unexpected saddle location or action bound")
    paths = [Path(mod.__file__) for mod in (actions,messenger,gravity,higgs)]+[Path(__file__)]
    paths += [ROOT/("test_"+p.name) for p in paths]
    report = previous.printable({
        "version":"V151","schema":"susy_v151_messenger_escape_v1",
        "parent_core_sha256":PARENT_CORE,
        "V150_reference":{k:parent["top_stop_joint"][k] for k in
             ("X_GeV","f_GeV2","bare_mass_GeV","active_chiral_components","active_winding_index")},
        "coupled_path":path,"reduced":central,"sensitivity":trials,
        "terminal_decision":{
            "lower_energy_point_in_heavy_messenger_chart":True,
            "single_negative_direction_at_coupled_saddle":True,
            "conditional_reduced_action_bounds":True,
            "all_field_decay_lower_bound":False,"full_lifetime_established":False,
            "thermal_selection_established":False,
            "radiatively_protected_vacuum_energy":False,
            "full_compact_vacuum_verified":False,"closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],
        "artifact_hashes":{p.name:common.file_sha(p) for p in paths},
    })
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    p = report["coupled_path"]
    saddle = p["saddle"]
    sample = report["reduced"]
    marks,limits = sample["landmarks"],sample["bounds"]
    inner = limits["partition"]
    trial = limits["restored_trial"]
    ref = report["V150_reference"]
    rows = "\n".join(
        f'| {v["r"]:.0f} | {v["relative_energy_in_f2"]:.6g} | '
        f'{v["fractional_messenger_split"]:.4g} | {v["visible_vev_TeV"]:.4g} | '
        f'{"/".join(map(str,v["positive_zero_negative"]))} |' for v in p["constrained_points"])
    runs = "\n".join(
        f'| {v["winding_strength"]:.4g} | {v["split_limit"]:.3g} | '
        f'{v["landmarks"]["peak_r"]:.3f} | {v["landmarks"]["first_sampled_return_r"]:.3f} | '
        f'{floor(v["bounds"]["action_lower"]/1e12)*1e12:.4g} | '
        f'{ceil(v["bounds"]["restored_trial"]["action_upper"]/1e12)*1e12:.4g} |'
        for v in [sample]+report["sensitivity"])
    return f"""# V151. Is there an escape from the messenger vacuum?

**There is a lower-energy region in the V150 model.** It is accessible in field space before the messenger mass approaches zero. A stationary saddle has one unstable direction. In a separate canonical model with explicit messenger scalars, this channel has a very large zero-temperature tunneling action. The lower bound applies to that reduced model. The lifetime of the full vacuum is still unknown.

## Following the V150 fields

Take the [V150 top and stop fit](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) with its continuous equal-volume coefficients. Keep the coefficients fixed as the fields move. The previous global bound held for a frozen hidden background and a visible tree polynomial. Moving the supersymmetry-breaking field X is a different test.

Use r=−Re X/√f on the real path. At the V150 point f={ref["f_GeV2"]:.6g} GeV², X={ref["X_GeV"]:.6g} GeV and r={p["false_r"]:.7f}. Use the same messenger mass m₀+κ N₀ X, κ=0.20 and fixed runnings at the 10 TeV pivot. Normalize the visible soft spurion N₀/(m₀+κ N₀ X) once at the initial vacuum. Hold the geometry of the action, the superpotential coefficient c=1/2 and all Lagrangian inputs fixed. No flux change or gauge refit occurs along the path.

For each constrained point hold Re X fixed, relax the other real hidden coordinates and the neutral Higgs backgrounds, and evaluate both CP curvature blocks including the imaginary X direction. The visible mass matrix includes the V150 top/stop determinant. A Schur complement includes mixing with the hidden coordinates. The positive, zero and negative counts refer to the 161 unconstrained real coordinates. The locally stable Higgs branch was followed at selected points. No global minimization between points is assumed.

| r | (V−V_false)/f² | Messenger fractional splitting | Higgs norm (TeV) | Positive/zero/negative |
| ---: | ---: | ---: | ---: | ---: |
{rows}

Releasing Re X as well gives a stationary point at **r={saddle["r"]:.5f}**, |X|={p["peak_X_abs_GeV"]:.5g} GeV. Its barrier height is {saddle["relative_energy_in_f2"]:.7g} f². The inertia is **158 positive, 3 gauge zeros, 1 negative**. A homogeneous saddle of the potential is different from a spacetime bounce. The two are not used interchangeably.

The energy crosses below the reference between r=830 and 850. The fractional split at r=850 is {p["constrained_points"][3]["fractional_messenger_split"]:.3g}. The [V149 heavy-messenger expansion](SUSY_V149_KK_AND_FLUX_RELAXATION_AUDIT.md) is still far from the tachyonic threshold of one. An explicit fixed-background path also reaches ΔV/f²={p["fixed_at_2300"]:.6g} at r=2300. This independently excludes a global minimum of the extrapolated V150 potential at the starting point.

At large r the soft terms change markedly. The symmetric Higgs curvature changes sign near spurion magnitude {p["restoration_z_probe"]:.4g}, corresponding to r≈{p["restoration_r_at_fixed_N"]:.2f} at fixed N₀. At r=2300 the sampled symmetric point has no broken electroweak gauge directions. The fixed renormalization scale is then poorly adapted to the field-dependent masses. This feature needs running and threshold matching away from the reference point. It is not evidence of a thermal transition.

## Restoring the messenger fields

The heavy loop becomes inapplicable as m₀+κ N₀ X tends to zero. For a separate flat-spacetime scalar calculation freeze N₀=1, take canonical kinetic terms, and neglect gravity, hidden backreaction and the visible sector. Use dimensionless complex fields in units of √f, energies in f², b=m₀/√f and x=X/√f. The two O'Raifeartaigh fields are A and B. The 45 active complex messenger components ψ_j include both members of charged pairs. A unitary change of basis diagonalizes their symmetric mass bilinear. Gauge D squares are nonnegative.

    p = |b+κ x|,    r = |x|,    T = κ Σ ψ_j² / 2
    U = Z(r,p) |1+h A²/2+T|² + |h x A+m B|² + m² |A|²
        + p² Σ |ψ_j|² + D squares,       h=0.60, m=2.

For the frozen-wall cost probe also add f r² |T|²/M² from the N₀ derivative of the messenger coupling with canonical wall normalization. It is only one auxiliary contribution. It cannot reproduce the relaxation of the entire wall.

Z=1+C_OR(r)+G(p_eff). The two functions reproduce the [V145 rigid supertrace](SUSY_V145_RADIATIVE_WALL_AND_BREAKING_AUDIT.md) and V149 winding correction at ψ=A=B=0 in their common domain. Specifically G is the split-messenger supertrace minus 86.4 κ² J(p_eff L₀ √f)/(16π²·48). No second copy of the determinant is added. Promoting the origin correction to a multiplier of the F square is a matching hypothesis. The true loop functional on a messenger condensate is not known.

For the reference calculation stop the heavy formula at p_c=√(κ/0.01). For smaller p use p_eff=(p_c²+p²)/(2p_c) inside the logarithmic thresholds only. Above 2b take p_eff=b[3−exp(2−p/b)] to keep the numerical winding approximation in range. Both continuations have continuous first derivative. The actual mass term retains p and can vanish. The small-p continuation is an explicit infrared model, not a derivation. We also give tests that avoid using it.

### A charge-breaking path and a bound on other directions

Use one oppositely charged pair with both amplitudes i q/2. This is D-flat, has T=−κ q²/4 and has kinetic density (∂q)²/2. On x=−r with A=B=0 the potential becomes

    U_pair = Z(r,|b−κr|) (1−κ q²/4)² + (b−κr)² q²/2.

For the unmodified F square the first tree tachyon is at r={marks["tree_tachyon_r"]:.4f}. The matched model gives {marks["continued_tachyon_r"]:.4f}, inside the uncertain infrared region. At r=b/κ={marks["mass_zero_r"]:.4f}, q=2/√κ, the mass and the X auxiliary vanish. The field displacement is large, with X={marks["mass_zero_X_GeV"]:.5g} GeV. The relative energy there is {marks["endpoint_relaxed_in_f2"]:.6g} f². The optional wall cost raises it by {marks["frozen_wall_cost_in_f2"]:.3g} f².

The inner bound covers arbitrary messenger mixtures and phases. For |x|≤r_g=(b−p_c)/κ one has p≥p_c. Use |1+w|²≥1−2|w| and |T|≤κ Σ|ψ_j|²/2. Hence

    U ≥ Z + (m²−h Z)|A|² + (p²−κ Z) Σ|ψ_j|².

The signs are positive on this ball. The angular minimum of Z at fixed r is on the negative real axis since G increases with p. Thus adding charged or O'Raifeartaigh fields cannot lower the inner bound. The exterior bound uses only nonnegativity of U, or a separately specified maximum depth.

## Bounding the zero-temperature action

All action bounds below assume an ordinary four-dimensional O(4) scalar bounce, canonical kinetic terms in the rigid model and no gravitational or thermal correction. The action B enters the semiclassical factor exp(−B). A prefactor and the competing channels would be required for a lifetime.

### Lower bound

For canonical real displacement Φ from the false vacuum put λ_cr=sup[−4 ΔV/‖Φ‖⁴]. Use the [Sato–Takimoto action bound](https://arxiv.org/abs/1707.01099) B≥24/λ_cr. The complex field X alone gives ‖Φ‖²≥2f(r−r_f)². The reduced false point is r_f={marks["false_r"]:.7g}. The remaining fields only increase the norm.

The numerical bracketing uses monotonicity rather than the lowest value on a sampled grid. Write D=(t+m²)²+h²r²t and Y=h²(t+m²)²/D² for Euclidean momentum squared t. The O'Raifeartaigh difference from r=0 is the integral of t log[(1−Y(r))/(1−Y(0))]/(32π²) over t≥0. It increases with r. On 0≤r≤1 its second derivative is at least {limits["monotone"]["OR_curvature_floor"]:.4g}. The messenger and winding curvature there has magnitude below {limits["monotone"]["other_curvature_bound"]:.4g}. This isolates the false minimum on that interval. The code checks the bounds by differentiating the determinant integrand, using t/(t+m²)²≤1/(4m²) and the V149 Mellin polynomial. A separate test integrates the determinant directly.

On each interval [a,b'] in [1,r_g], bound the potential below by 1+C_OR(a)+G(b−κ b') and above by the opposite endpoint combination. Divide a possible energy deficit by (a−r_f)⁴. Across {inner["interval_count"]} intervals the upper estimate for the inner contribution to λ_cr is {inner["inner_lambda_upper"]:.5g}. Beyond r_g use U≥0, giving a second candidate U_false/(r_g−r_f)⁴. Taking the larger one yields the lower action bound. The analytic inequalities use high-precision numerical endpoint evaluations with a small pad. They are not interval arithmetic for the complete effective theory.

### Upper trials

For a trial shape with integrated kinetic energy K and integrated potential difference P<0, dilation by R gives R² K+R⁴ P. Maximizing in R gives K²/(−4P), an upper trial for the least action under the [reduced-action variational principle](https://arxiv.org/abs/hep-ph/9610403). This is a bound from a shape, not an assertion that the shape solves the bounce equations.

Take a constant core up to dimensionless radius s=1. The X displacement then follows the radial harmonic interpolant proportional to (s⁻²−L⁻²) until it reaches zero at s=L. For the restored trial use the mass-zero point and ramp q linearly to zero between s=0.999 and 1. The frozen-wall cost is included in the upper estimate. With D the core depth, H the upper wall height and a the constant core radius, we use

    K/(2π²) = 2(r_center−r_f)²/(1−L⁻²) + q_center² (1−a⁴)/[8(1−a)²],
    −P/(2π²) ≥ [D a⁴ − H (L⁴−a⁴)]/4.

The q term is absent in the heavy-only trial. Convexity in q² bounds the ramp by its endpoint values. Direct quadrature of the trial profiles checks both estimates.

**The reference reduced model gives {floor(limits["action_lower"]/1e12)*1e12:.4g} ≤ B ≤ {ceil(trial["action_upper"]/1e12)*1e12:.4g}.** This bracket also tolerates the positive frozen-wall cost. Three separate checks delimit what can be inferred.

- A core at r=2300 with q=0 stays entirely in the heavy chart. Its upper estimate is {limits["heavy_only_trial"]["action_upper"]:.4g}. It needs no continuation to p=0.
- If the unknown exterior can instead lie as much as 10 or 1000 f² below the false vacuum, the corresponding conditional lower estimates become {limits["action_lower_depth_10"]:.4g} and {limits["action_lower_depth_1000"]:.4g}. The matched inner inequality must still hold in the entire ball.
- On the original V150 path with fixed visible and hidden backgrounds the Kähler kinetic metric is retained. The harmonic trial with outer radius 1.6 gives a numerical scale maximum of {p["trial_profiles"][-1]["action"]:.5g} at a core radius {p["trial_profiles"][-1]["radius_inverse_GeV"]:.4g} GeV⁻¹. This is a distinct fixed-path diagnostic. The rigid lower bound does not extend to all V150 fields.

### Sensitivity

The winding strength rescales the V149 insertion. The intermediate strength uses the V149 running-coupling proxy. The split limit is where the infrared continuation starts. These variations keep the V150 input masses fixed.

| Winding strength | Split limit | Barrier r | Equal-energy return r | Lower action estimate | Restored upper estimate |
| ---: | ---: | ---: | ---: | ---: | ---: |
{runs}

## Decision

**The V150 vacuum is locally stable and has a lower-energy competitor in the extrapolated action.** The explicit reduced calculation strongly suppresses zero-temperature tunneling through this messenger sector. It does not exclude faster paths involving changing moduli, additional wall operators, gauge fields or gravity. The estimates near the messenger threshold require an infrared completion. The continuous-volume prescription is still an assumption and does not select a compact flux.

All eight gates remain open. The next physical question is whether a hot early universe would reach the desired local vacuum in the first place. That requires thermal masses and messenger populations, the reheating history and a separate finite-temperature transition calculation. A large zero-temperature action does not determine the answer.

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
