"""V157. Nonlinear inflaton return and the energy cost of the flavor wall."""

import argparse
import json
from pathlib import Path

import v157_currents as currents
import v157_exchange as exchange
import v157_simulate as sim


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V157_NONLINEAR_RETURN_AND_WALL_AUDIT"
OUT_JSON = ROOT/(STEM+".json")
OUT_MD = ROOT/(STEM+".md")
OUT_SVG = ROOT/(STEM+".svg")
TRACE_SHA = "02f05b03e54df23f8aadc227241a278805da3a9ed35a7fd61f096d6a2d614a6b"
common = sim.common


def checked_trace():
    data = common.load_bound(sim.TRACE,TRACE_SHA)
    if data["parent_core_sha256"]!=sim.PARENT:
        raise ValueError("mixed inflation branches")
    for filename,sha in data["sources"].items():
        if common.file_sha(ROOT/filename)!=sha:
            raise ValueError("changed lattice solver "+filename)
    return data


def summarize(trace):
    runs = trace["runs"]
    ref = runs["reference"]
    end = trace["pulses"][-1]
    peak = max(end["rows"],key=lambda row:row["K_fluct"])
    idx = end["rows"].index(peak)
    if trace["offsets"][idx]!=120:
        raise ValueError("review sampled peak")
    def response(v):
        mid = v["early"][-2]
        return dict(n=v["n"],b=v["fundamental"],minimum_mean=mid["mean"],
                    s_turn=mid["s"],waves=mid["K_fluct"]+mid["G"],
                    friction=mid["loss"],delay=v["delay_estimate"],deficit=v["deficit"],
                    drift=v["drift"],**v["leg"])
    cases = {k:response(v) for k,v in runs.items()}
    profile = [dict(offset=o,mean=v["mean"],sigma=v["sigma"],K_fluct=v["K_fluct"])
               for o,v in zip(trace["offsets"],end["rows"],strict=True)]
    pulses = [dict(n=w["n"],drift=w["drift"],outer=w["rows"][idx]["outer_K"],
                   motion=w["rows"][idx]["K_fluct"],gradient=w["rows"][idx]["G"],
                   **w["pulse"]) for w in trace["pulses"]]
    late = [dict(n=v["n"],outer=v["rows"][-1]["outer_K"],sigma=v["rows"][-1]["sigma"],
                 G=v["rows"][-1]["G"],K=v["rows"][-1]["K"],drift=v["drift"]) for v in trace["late"]]
    if (not .20<peak["K_fluct"]<.23 or abs(pulses[-1]["motion"]-pulses[-2]["motion"])>.001
            or not all(row["outer"]>.3 for row in late)
            or not cases["proxy16"]["duration"]<cases["reference"]["duration"]<cases["unseeded"]["duration"]):
        raise ArithmeticError("reassess the nonlinear return")
    return dict(cases=cases,pulses=pulses,late=late,profile=profile,peak=peak,
                start=ref["early"][-1]["s"],history=end["first_to_end"],
                spectrum=trace["spectrum"],initial=ref["early"][0],
                earlier_fraction=1-ref["leg"]["duration"]/runs["unseeded"]["leg"]["duration"])


def build_report():
    parent = sim.inputs()
    trace = checked_trace()
    dynamics = summarize(trace)
    wall = currents.currents(parent)
    mediator = exchange.exchange(parent,wall)
    if (not all(-1<v["over_radiation"]<0 for v in wall["placements"])
            or wall["heavy"]["over_radiation"]>=-1.e16):
        raise ArithmeticError("reassess flavor currents")
    paths = [Path(__file__)]+[Path(p.__file__) for p in (currents,exchange,sim,sim.lattice,sim.transfer)]
    paths += [ROOT/("test_"+p.name) for p in paths]
    report = currents.ref.printable(dict(version="V157",schema="susy_v157_return_wall_v1",
                  parent_core_sha256=sim.PARENT,trace_core_sha256=TRACE_SHA,
                  gate_ledger=parent["gate_ledger"],dynamics=dynamics,wall=wall,mediator=mediator,
                  artifact_hashes={p.name:common.file_sha(p) for p in paths},
                  terminal_decision=dict(early_nonlinear_return=True,
                    restricted_band_dephasing=True,light_current_below_bath_in_projection=True,
                    heavy_current_requires_matching=True,late_equation_of_state_known=False,
                    complete_quantum_spectrum=False,thermal_history_verified=False,
                    full_gravitino_yield=False,domain_walls_established=False,
                    geometric_sequestering_established=False,microscopic_matching=False,
                    full_vacuum_stable=False,vacuum_energy_protected=False,closed_gates=[])))
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_figure(report):
    data = report["dynamics"]
    rows = data["cases"]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="524" viewBox="0 0 1120 524">',
           '<title>Nonlinear return in the V156 potential</title>',
           '<desc>Time to rise back to a quarter of the minimum field value, and '
           'mean field with spatial standard deviation during the next pulse.</desc>',
           '<rect width="1120" height="524" fill="#f8faf9"/>',
           '<g font-family="Arial, sans-serif" fill="#193349" font-size="16">',
           '<text x="38" y="45" font-size="28" font-weight="bold">How fluctuations change the first return</text>',
           '<text x="38" y="78">Left, elapsed time from the first crossing. Right, the reference run after the mean field returns to 0.25.</text>',
           '<text x="38" y="130" font-size="19" font-weight="bold">Time to return, in units of 1/m</text>',
           '<text x="610" y="130" font-size="19" font-weight="bold">Mean field and spatial spread</text>']
    for j,(k,name) in enumerate([("unseeded","Uniform"),("half","Half amplitude"),
                                ("reference","Reference band"),("wider","Wider band"),
                                ("proxy16","Short-wave trial")]):
        color = "#a84622" if k=="proxy16" else ("#087965" if k=="reference" else "#577691")
        value = rows[k]["duration"]
        width = value*297/11000
        y = 173+51*j
        out += [f'<text x="38" y="{y+6}">{name}</text>',
                f'<rect x="181" y="{y-10}" width="{width:.2f}" height="22" rx="3" fill="{color}"/>',
                f'<text x="{191+width:.2f}" y="{y+6}" font-weight="bold">{value:,.0f}</text>']
    subset = [r for r in data["profile"] if r["offset"]>=80]
    def x(t):
        return 666+6.6*(t-80)
    def y(v):
        return 392-246*v
    for tick in (0,.25,.5,.75,1):
        out.extend([f'<path d="M666 {y(tick)} H1062" stroke="#d3dfe5"/>',
                    f'<text x="654" y="{y(tick)+5}" text-anchor="end">{tick:g}</text>'])
    for tick in range(80,141,10):
        out.append(f'<text x="{x(tick)}" y="416" text-anchor="middle">{tick}</text>')
    def line(items,sign):
        return " ".join(f'{x(r["offset"]):.1f},{y(r["mean"]+sign*r["sigma"]):.2f}' for r in items)
    out += [f'<polygon points="{line(subset,1)} {line(subset[::-1],-1)}" fill="#bbe4db"/>',
            f'<polyline points="{line(subset,0)}" stroke="#087965" fill="none" stroke-width="3"/>',
            '<text x="864" y="444" text-anchor="middle">Time since return, in units of 1/m</text>',
            '<text x="38" y="490" fill="#495e70">Orange uses an estimated short-wave energy transfer. The shaded region shows one spatial standard deviation.</text>',
            '</g></svg>']
    return "\n".join(out)+"\n"

def render_markdown(report):
    d = report["dynamics"]
    cases = d["cases"]
    r = cases["reference"]
    history = d["history"]
    peak = d["peak"]
    spec = d["spectrum"][-1]
    wall = report["wall"]
    first,second = wall["placements"]
    exchange_rows = report["mediator"]["cases"]
    names = [("unseeded","Uniform control"),("half","Half amplitude"),("coarse","16³"),
             ("tighter","16³, tighter time tolerance"),("reference","24³ reference"),
             ("second","16³, second seed"),("larger","30³, twice the side length"),
             ("wider","24³, extend through q=0.020"),("proxy16","16³, transfer at 0.16"),
             ("proxy20","16³, transfer at 0.20")]
    runs = "\n".join(
        f'| {name} | {c["minimum_mean"]:.6f} | {c["waves"]:.4g} | {c["duration"]:.2f} | {c["w"]:.6f} |'
        for key,name in names for c in [cases[key]])
    pulses = "\n".join(
        f'| {v["n"]}³ | {v["motion"]:.6f} | {v["gradient"]:.5g} | {v["outer"]:.2%} | {v["w"]:.6f} | {v["drift"]:.2g} |'
        for v in d["pulses"])
    modes = "\n".join(
        f'| {v["lo"]:g}–{v["hi"]:g} | {v["energy"]:.5g} | {v["n_lo"]:.4g} | {v["n_hi"]:.4g} |'
        for v in spec["intervals"])
    limits = "\n".join(
        f'| {v["log"]} | {v["slope"]:.6f} | {v["light"]["shift_GeV4"]:.5g} | {v["over_radiation"]:.5f} | '
        f'{v["contact_interval"][0]:.4g} to {v["contact_interval"][1]:.4g} |'
        for v in wall["placements"])
    images = "\n".join(
        f'| {v["mu_over_cutoff"]:g} | {v["sum"]:.6g} | {v["d"]:.5g} | {v["absolute_over_isolated_limit"]:.3g} |'
        for v in exchange_rows)
    return f"""# V157. What happens when the inflaton returns?

**The selected waves change the timing and spread out the return.** During the first return in the [V156 trial](SUSY_V156_INFLATION_AND_FLAVOR_AUDIT.md), the sampled kinetic energy in spatially varying motion reaches {peak["K_fluct"]:.1%} of the initial energy. In the simulated interval after the first crossing, expansion is still dominated by potential energy. The calculation spans less than a millionth of an e-fold after that crossing. It cannot establish the late equation of state or the gravitino yield in [V155](SUSY_V155_COLD_REHEATING_AUDIT.md).

**The flavor vacuum has a separate problem.** The lighter pair fits the 1 TeV energy allowance in two restricted Kähler models. Adding the original heavy flavor pair to the calibrated gravitational action overwhelms that allowance if the old cancellation coefficients stay fixed. No gate closes.

![Return times and spatial spread]({OUT_SVG.name})

## Nonlinear calculation

Use the V156 field and fitted potential without refitting. Set s=mt, u=φ/v, q=k/m, P=8 and W²=V(φ)/V₀. Coordinates measure comoving distances in units 1/m with a=1 at u=0.05. Use a periodic cube and a Fourier Laplacian. Products are local on the grid, so nonlinear aliasing must be checked by refining it. Follow the spatial average of the energy in a flat expanding metric, as in [Figueroa et al.](https://arxiv.org/abs/2006.15122). Scalar metric perturbations, gauge production, particle scattering and quantum rescattering are absent.

    K = P²⟨u′²⟩,  G = −P²⟨u ∇²u⟩/a²,  U = ⟨W²⟩,  K_fluct = P² Var(u′)
    E = K + G + U + R + B,     p = K − U + (R+B−G)/3
    h = (ln a)′ = (H₀/m) √E,   γ = Γ_target/m
    u″ = ∇²u/a² − (3h+γ)u′ − W W_u/P²
    R′ = 2γK − 4hR,    B′ = −4hB,    E′ = −2h(3K+G+2R+2B)

Primes here mean d/ds. Energy and pressure are in units of V₀. R starts empty and receives the local friction loss. Using the vacuum width as a constant friction coefficient is a modeling choice. R has radiation pressure by assumption and need not be thermal. B vanishes except in two sensitivity runs. The solver independently integrates the continuity loss and ∫K ds. It checks the radiated energy between the bounds obtained by emitting everything at either end of the interval.

### Initial data and observable

Draw two independent real Gaussian fields with unit white power. For the Fourier series of u, normalize each retained coefficient to variance (m/v)²/[2 q L³], L=2π/Δq. Set the velocity perturbation to q times the second draw with the same normalization, minus h times the field perturbation. Use only 0.002 ≤ q ≤ 0.012 by default. These are classical samples of the positive-frequency initial covariance. No claim of exact vacuum dynamics follows. The central seed is 157 and the second is 314. The initial gradient energy is {d["initial"]["G"]:.3g}. Retain the small seed energy in the classical energy balance.

Use Δq=0.002 except for the larger cube at 0.001. The same seed gives identical initial modes at 16³ and 24³ for fixed box and band. Changing the box or band also changes the draw. Use DOP853 at relative tolerance 2×10⁻¹², tightened to 5×10⁻¹³ in one control. The brief return pulse uses 2×10⁻¹¹. The unseeded control follows the homogeneous equations with the same friction.

Define the **return time** as the interval from the V156 first crossing at s=15083.25481 to the next upward crossing of ⟨u⟩=0.25 after the mean has turned around. This common threshold stays well resolved. It precedes the pulse and differs from V156's third crossing of u=1. The waves column gives K_fluct+G at the mean turnaround. The last column is the expansion-weighted pressure ratio over the stated interval.

| Run | Minimum mean u | Waves / V₀ | Return time | Mean w |
| --- | ---: | ---: | ---: | ---: |
{runs}

The reference interval is {d["earlier_fraction"]:.2%} shorter than the uniform control. At the turn, the wave energy {r["waves"]:.5g} is comparable to the accumulated expansion loss {r["friction"]:.5g}. Both are tiny relative to the total energy. What matters is the small energy deficit below the flat part of the potential.

There is an analytic check. Neglect further loss and the small odd terms on the flat part. With δ=1−W(⟨u⟩_turn)², approximate P² u′² by 2u⁸−δ. Integrating from (δ/2)^(1/8) to infinity and doubling gives

    T_flat = 2 P 2^(−1/8) δ^(−3/8) Beta(3/8,1/2) / 8.

This estimates the full time between near-minimum passages. The uniform and reference estimates are {cases["unseeded"]["delay"]:.1f} and {r["delay"]:.1f}, respectively. The sampled reference pulse peaks near s−15083.25481={peak["s"]-15083.25481:.1f}. This check uses the measured turning point.

### Energy during the pulse

Interpolate the same 24³ state at s={d["start"]:.2f} to finer grids by Fourier zero padding. Evolve all fields nonlinearly on each grid. This adds spatial resolution without adding independent initial short-wave fluctuations. At offset +120 the reference mean is {peak["mean"]:.5f} with spatial standard deviation {peak["sigma"]:.5f}. The uniform velocity is then small, even though different regions are moving rapidly. K_fluct is a positive contribution to the stress tensor. It excludes the potential energy and cannot measure an asymptotic particle fraction.

| Grid | K_fluct at +120 | G at +120 | Outer share of K | Mean w from +100 to +140 | Max sampled energy drift |
| --- | ---: | ---: | ---: | ---: | ---: |
{pulses}

The outer share counts modes above two thirds of the Nyquist momentum in at least one direction. The drift is the largest sampled absolute error in E plus integrated expansion loss, in units of V₀. The two finer grids agree on the main pulse. In independent extensions to +260 the outer shares on 24³ and 32³ are {d["late"][0]["outer"]:.1%} and {d["late"][1]["outer"]:.1%}. At that point spatial convergence is inadequate. In particular, a sign change on a coarse grid would not establish [hill crossing or domain formation](https://arxiv.org/abs/1503.06075).

From the first crossing through +140 the 64³ continuation gives Δln a={history["efolds"]:.6g}, mean w={history["w"]:.7f} and a net deposited R after redshift of {history["bath_gain"]:.4g}. The last quantity is {history["dust_ratio"]:.3%} of γ E_start Δs, the leading small-time pressureless estimate. Mean w uses −1−Δln E/(3Δln a) with the integrated continuity loss. The very short interval cannot determine the subsequent expansion or the final radiation abundance.

## What the initial band omits

A separate first-pass calculation estimates the energy in shorter waves. Use the undamped unit-energy orbit for W=1−u⁸. Write u=(√2/cosh z)^(1/4), ds/dz=u cosh z. Differentiation gives P² u′²=1−W². Evolve two independent modes C,S of frequency squared q²+(15u¹⁴−7u⁶)/8 from the symmetric turning point with initial pairs (1,0) and (0,1). By reflection, the two off-diagonal elements of the full transfer matrix are 2CS and 2C′S′. Matching to the same positive endpoint frequency ω at both ends gives

    n_q = (ωCS+C′S′/ω)²
    E_band/V₀ = m⁴/(2π²V₀) ∫ q³ ω n_q d ln q.

Use a common endpoint within each interval with 7u⁶/8 equal to 0.001 times its lowest q². Repeat with 0.00025 and increase 97 to 193 samples. The table uses the latter prescription. The test suite compares the symmetric transfer to an independently initialized complex mode. Endpoint occupations can differ slightly between adjoining intervals.

| q interval | Produced energy / V₀ | Occupation at lower end | Occupation at upper end |
| --- | ---: | ---: | ---: |
{modes}

The first interval gives {spec["intervals"][0]["energy"]:.5g}, within {abs(spec["intervals"][0]["energy"]/r["waves"]-1):.1%} of the reference wave energy at turnaround. The 0.012–6 integral gives {spec["short"]:.5g} versus {d["spectrum"][0]["short"]:.5g} in the first calculation. This is significant despite its small size. Some high-frequency occupation numbers are below unity. Populating those modes as classical particles with unsuppressed vacuum noise would require additional justification. The estimate omits expansion, backreaction and the tails outside the stated bands.

For a sensitivity test transfer the latter energy from the homogeneous kinetic term to B on the downward leg at ⟨u⟩=0.16 or 0.20. Keep the fluctuating velocities fixed. Use the negative root for the new mean velocity and then conserve a⁴B. This fixes the total energy at the transfer but approximates the timing, pressure and subsequent interactions of these modes. The return intervals change to {cases["proxy16"]["duration"]:.1f} and {cases["proxy20"]["duration"]:.1f}. **The absolute timing is sensitive to missing modes.** These rows are separate trials and do not determine a corrected late history.

## Can the wall geometry suppress the flavor correction?

Reconstruct the [V150 top and stop fit](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) and freeze its continuous wall and bulk coefficients ({wall["wall"]:.8g}, {wall["bulk"]:.8g}). This is the calibrated branch with its old zero energy. No coefficient is adjusted to cancel the new currents. Keep the [V147 logarithms](SUSY_V147_KAHLER_SYMMETRY_AND_STABILITY_AUDIT.md), the [V149 winding diagram](SUSY_V149_KK_AND_FLUX_RELAXATION_AUDIT.md) and its original loop prescription. A common logarithm has a [six-dimensional precedent](https://arxiv.org/abs/hep-th/0504091) in a different brane construction. Its placement and contact terms here are hypotheses.

Test pairs with real equal VEVs U. Add 2U²/F² to the matter current, replacing r_i by r_i−2U²/F² in one logarithm. F is the reduced Planck mass. In the heavy constraint limit the two F residuals of a pair have the same form at equal VEVs. A shift of its product driver cancels them to leading order. The alignment driver may remain zero. Keep only the induced constant current. This assumes gauge D flatness, frozen constraints, no other sources, no new loop thresholds and no change in the reference subtraction. It omits driver displacements in the logarithms, soft corrections to the heavy VEVs and explicit flavor dependence of the old couplings. This projection isolates the geometric contribution.

At fixed visible fields expand the V150 visible response to first order in the log of its messenger spurion. Relax all 17 real stationary equations with 92-digit arithmetic. Check both CP blocks and transverse directions. For an infinitesimal current δᵢ the envelope derivative at k=0 is

    (1/f²) dV_min/dδᵢ = (U₀ + λ_wall + λ_bulk/2)/rᵢ − ∂U₀/∂rᵢ,

where the old gravity potential divided by f² is exp(k) U₀ before the two volume terms. The derivative includes the change of the winding kernel. Direct differentiation of the physical energy and the relaxed shifts agree for the small pair. Normalize to radiation at 1 TeV. The last column varies a further term **inside** the first logarithm, multiplying the X weight by 1+d·2U²/M² at fixed loop matching.

| Log for the light pair | Envelope derivative | Energy change in GeV⁴ | Change / radiation | Allowed d for magnitude below radiation |
| --- | ---: | ---: | ---: | ---: |
{limits}

The extra contact changes the ratio by {wall["d_response_over_radiation"]:.5g} per unit d at leading order. The light pair alone at U=10⁷ GeV fits this limited test if the extra term is absent. Either uncompensated negative shift would still become important as the bath cools. This requirement is far weaker than a small late vacuum energy.

**The heavy pair is decisive for this trial.** [V155](SUSY_V155_COLD_REHEATING_AUDIT.md) also introduced S₊ and S₋ with U=M={wall["M_GeV"]:.6g} GeV. In the first logarithm their offset is {wall["heavy_offset"]:.6g}. It gives ΔV={wall["heavy"]["shift_GeV4"]:.6g} GeV⁴, or {wall["heavy"]["over_radiation"]:.5g} times the reference radiation. Its magnitude is {abs(wall["heavy"]["over_plateau"]):.2f} times V₀. If this constant persists during inflation with no other compensating energy, the sum is negative and the assumed flat expanding solution has no real H. With both pairs, the incremental light shifts are {first["increment_with_heavy_GeV4"]:.5g} and {second["increment_with_heavy_GeV4"]:.5g} GeV⁴. The high-precision calculation takes these differences before rounding.

The leading response also sets a scale for redesign. For one isolated pair, ΔV scales as U². With zero extra contact the 1 TeV radiation threshold is reached at U≈{first["single_pair_ceiling_GeV"]:.4g} GeV in log one or {second["single_pair_ceiling_GeV"]:.4g} GeV in log two. Keeping the light pair at 10⁷ GeV leaves room for a second pair in the same log up to about {first["second_pair_ceiling_GeV"]:.4g} or {second["second_pair_ceiling_GeV"]:.4g} GeV, respectively. These estimates hold all other couplings fixed. Lowering the heavy scale would also change the normalization of the S₋ X A² interaction and the flavor operators, which would require a new fit.

All five projected solves retain 64 positive hidden directions. The heavy-only minimum mass is {wall["heavy"]["minimum_mass_GeV"]:.3f} GeV. This checks local curvature of the retained block. The new fields, full visible response and compact gravity have not been diagonalized together. The expanding lattice trial assumes the old near-zero baseline. It cannot be combined unchanged with the uncompensated heavy current. Absorbing the heavy offset into a redefinition of the logarithm would change the matching to the old gauge and vacuum data.

### Testing geometric separation

As a separate redesign, couple the two currents to an even massive bulk mediator with static quadratic kernel −∇²+μ². Let its real source couplings be c_X/Λ and c_C/Λ, with Λ=30M as in [V154](SUSY_V154_HIGGS_PORTAL_AUDIT.md). For point supports at 0 and pL on the [hexagonal quotient](SUSY_V141_DYNAMICAL_STRING_AND_VACUUM_AUDIT.md), p=1/(1−ω), ω=exp(2πi/3), ΛL=4π/√3. Completing the mediator square gives a mixed coefficient

    d = −c_X c_C G/900,
    G = 3/(2π) Σ_(a,b) K₀(μ L |p+a+bω|).

The threefold factor converts the cover kernel to a delta function of unit integral on the quotient. The [integral for K₀](https://dlmf.nist.gov/10.32#E9) gives both positivity and K₀(x) ≤ exp(−x)√(π/(2x)). Beyond shell 24 use |p+a+bω| ≥ √3 max(|a|,|b|)/2−1/√3 to bound the tail. This bounds truncation of the chosen kernel only.

| μ/Λ | G | d for c_X c_C=1 | Magnitude / isolated V156 limit |
| ---: | ---: | ---: | ---: |
{images}

Even the three nearest images give |d|≥{exchange_rows[-1]["three_images"]/900:.5g} for unit product and μ≤Λ. Separation alone fails this test. For μ=Λ and log one, |c_X c_C| below about {exchange_rows[-1]["coupling_product_bound"][0]:.4g} would satisfy the light-pair bound for either sign in this channel. The mediator, signs, couplings and separated support are additional assumptions. Placing the fields on different sites also requires a mechanism for the local flavor operators. Near the cutoff, finite profiles and matching can change the result.

## Decision and reproducibility

Keep the early nonlinear result for the specified band. A physical post-inflation history requires a consistent treatment of the produced shorter modes and subsequent nonlinear energy transfer. Before using that history for the full action, match the heavy flavor current and the vacuum terms in the same compact model. The current projection neither selects a flux sector nor protects the energy against quantum corrections. **G1–G8 remain open.**

Run `python -B v157_simulate.py` for the full numerical trace, or add `--write` to regenerate it. Run `python -B susy_v157_nonlinear_return_and_wall_audit.py --write` to verify the pinned trace and rebuild the wall calculation and report. The trace stores sampled observables, solver inputs and hashes. It omits the large lattice arrays. Exact solver hashes may vary by numerical environment. Compare convergence and energy diagnostics before updating a pin.

[Sampled trace]({sim.TRACE.name}) · [Audit data]({OUT_JSON.name})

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
