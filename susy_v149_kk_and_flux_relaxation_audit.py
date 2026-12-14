"""V149. Hexagonal KK vacuum energy from wall messengers and flux discharge."""

import argparse
import json
from pathlib import Path

import susy_v148_vacuum_energy_protection_audit as previous
import v149_corrected_vacuum as vacuum
import v149_flux_relaxation as flux
import v149_hexagonal_sum as lattice
import v149_matching as matching


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V149_KK_AND_FLUX_RELAXATION_AUDIT"
OUT_JSON = ROOT / (STEM+".json")
OUT_MD = ROOT / (STEM+".md")
PARENT_CORE = "6d374d06dce114db7058a7804858b1de9b0bddadde36729b2cb9fc58d076dc64"
common = previous.common


def inputs():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name)!=digest:
            raise ValueError("changed V148 artifact "+name)
    if previous.render_markdown(parent)!=previous.OUT_MD.read_text(encoding="utf-8"):
        raise ValueError("changed V148 report")
    if (parent["terminal_decision"]["radiatively_protected_vacuum_energy"]
            or parent["equal_flux"]["positive_zero_negative"]!=[64,0,0]):
        raise ValueError("unexpected V148 decision")
    return parent


def build_report():
    parent = inputs()
    old = parent["refitted_inputs"]
    same = matching.check(old)
    inp = matching.fit(old)
    kernel = lattice.check_integral(inp)
    selected = matching.check(inp,detail=True)
    if (selected["gauge"]["max_visible_action_residual"]>=1.e-7
            or selected["index_sum"]!=110.4 or selected["winding_in_f_squared"]>=0):
        raise ValueError("failed the V149 gauge or sign check")
    paths = [Path(mod.__file__) for mod in (lattice,vacuum,matching,flux)]+[Path(__file__)]
    paths += [ROOT/("test_"+p.name) for p in paths]
    report = {
        "version":"V149","schema":"susy_v149_KK_and_flux_relaxation_v1",
        "parent_core_sha256":PARENT_CORE,"kernel":kernel,
        "fixed_parent_inputs":same,"refitted_inputs":inp,"equal_flux":selected,
        "bare_mass_change_GeV":inp["breaking"]["bare_mass_GeV"]-old["breaking"]["bare_mass_GeV"],
        "relative_f_change":inp["breaking"]["f_GeV2"]/old["breaking"]["f_GeV2"]-1,
        "no_winding":matching.check(inp,strength=0),
        "running_proxy":matching.check(inp,strength=kernel["gauge_interpolation_ratio"]),
        "UV_proxy":matching.check(inp,strength=1-kernel["above_wall_fraction"]),
        "enhanced":matching.check(inp,strength="1.5"),
        "independent_contact":matching.contact_control(inp),
        "discharge":flux.flux_trial(inp,depth=parent["equal_flux"]["compact"]["sufficient_chain_length_per_volume"]),
        "terminal_decision":{
            "all_windings_of_leading_visible_gauge_diagram":True,
            "complete_interacting_KK_vacuum_energy_fixed":False,
            "conditional_projected_minimum":True,
            "automatic_flux_selection_established":False,
            "radiatively_protected_vacuum_energy":False,
            "full_compact_vacuum_verified":False,"closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],
        "artifact_hashes":{p.name:common.file_sha(p) for p in paths},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    r = report["equal_flux"]
    k = report["kernel"]
    f = report["discharge"]
    c = report["independent_contact"]
    old = report["fixed_parent_inputs"]
    fast,braked = f["samples"]
    runs = [("Absent",report["no_winding"]),("Running proxy",report["running_proxy"]),
            ("UV proxy",report["UV_proxy"]),("Reference",r),("Enhanced",report["enhanced"])]
    rows = "\n".join(
        f'| {name} | {v["strength"]:.5f} | {v["winding_in_f_squared"]:.6g} | '
        f'{v["X_GeV"]:.5g} | {v["lightest_mass_GeV"]:.5f} | '
        f'{v["gauge"]["max_visible_action_residual"]:.3g} |' for name,v in runs)
    compact = "\n".join(
        f'| {v["wall"]:.5g} | {v["energy_GeV4"]:.5g} | {v["lightest_mass_GeV"]:.5f} |'
        for v in f["coarse"])
    return f"""# V149. Vacuum energy from a Kaluza–Klein tower and membrane transitions

**All 64 retained scalar directions stay positive after including the leading visible messenger contribution.** The first complete winding sum for this diagram gives {r["winding_GeV4"]:.5g} GeV⁴ in the reference model. It moves the flux needed for a low-energy state. The tested membrane transitions do not explain why the system should reach that state and stop. Other bulk interactions still prevent a unique prediction for the total vacuum energy.

## What is calculable

The [V148 trial](SUSY_V148_VACUUM_ENERGY_PROTECTION_AUDIT.md) varied a common mass splitting by hand. Here the splitting comes from the [V145 messenger action](SUSY_V145_RADIATIVE_WALL_AND_BREAKING_AUDIT.md). Assume free invariant bulk propagation, the original hexagonal geometry, trivial translations, no extra hard wall propagator terms, and degenerate supersymmetric partners before coupling to the breaking wall. Paired free determinants then cancel, including the partners of the isolated V140 tensor contribution. The V145 messenger spectrum supplies a calculable current insertion in a bulk gauge loop. It is two-loop order overall.

We retain the first term in the bulk gauge interaction and the leading squared messenger splitting. The nonlocal part includes all winding lengths and the full momentum dependence of the messenger current. Local terms are defined by the zero-winding subtraction. The resulting observable includes propagation of the gauge zero mode in the compact theory. The previous frozen Coleman-Weinberg term contained no such gauge diagram.

### Split messenger current

Use Euclidean gauge momentum p, common physical messenger mass m, scalar masses squared m²±Δ, u=x(1−x) for a Feynman parameter x and y=p/m. For messenger index n_i the current combination is

    Ω_i = 3 C₁ − 4 C₁/₂ + C₀
        = −n_i Δ²/(8π²) ∫₀¹ u dx / (m²+u p²)² + higher split powers.

Expanding the symmetrized logarithms gives the coefficient

    W_j(x)=(1−2x)^(2j)+3(1−2x)²−4[x^(2j+1)+(1−x)^(2j+1)]

multiplying n_i [Δ/(m²+u p²)]^(2j)/(32π² j). The linear-in-Δ² coefficient is −4u and the next is −4u². For j≥2 the endpoint zeros and |W'_j|≤12j+16 give |W_j|/(4ju)≤10. The full higher-order tail relative to the leading integrand is bounded by 10 s²/(1−s²) for s=|Δ|/m². At the gauge target s={k["nominal_fractional_split"]:.5g}, this is below {1.01*k["split_tail_relative_bound"]:.3g}. This bound only concerns the split expansion. The current convention also reproduces the V145 leading four-dimensional scalar soft mass integral. [General gauge mediation, Appendix A](https://arxiv.org/abs/0801.3278)

The kernel F(y)=∫₀¹ y⁴ u dx/(1+y²u)² has a useful closed form

    F(y) = 4 y (y²+2) asinh(y/2)/(y²+4)^(3/2) − 2 y²/(y²+4).

The normalization obeys ∫₀^∞ 2 F(y) d log y / y² = 1. In particular a constant gaugino mass applied to all KK states would miss the large-momentum behavior.

### Summing the hexagonal tower

Let L be the side in four-dimensional Einstein mass units, z=p L, Q=i²−ij+j² and β=16π²/3. At a fixed point, the one invariant wavefunction in a nonzero rotation orbit has three times the constant mode's overlap squared. This factor exactly restores the three lattice momenta in the orbit. The wall-to-wall propagator times p², normalized to the four-dimensional zero mode, has nonlocal part

    K(z) = [Σ z²/(z²+β Q)]_nonlocal
         = √3 z²/(4π) Σ' K₀(z √Q).

The prime excludes the zero winding, and K₀ is the modified Bessel function. This follows by Poisson summation, with the coefficient from the area √3 L²/2 of the covering torus. The small-z limit is one. See the [V140 spectrum](SUSY_V140_DYNAMICAL_TENSOR_QUANTIZATION_AUDIT.md), [orbifold determinants](https://arxiv.org/abs/hep-th/0506164) and the analogous [bulk gauge vacuum diagram in five dimensions, §3.4](https://arxiv.org/abs/1004.3305). The kernel here is for two internal dimensions.

At the one-insertion order the vacuum correction is ½ Σ_i dim(G_i) g_i² ∫ d⁴p/(2π)⁴ Ω_i K. Hence

    J(t) = ∫₀^∞ d log z K(z) F(z/t),       t=m L
    δV = −Δ² J(t) Σ_i dim(G_i) n_i g_i² / (128 π⁴).

The V145 indices (8.4,10,9) and group dimensions (1,3,8) give the weighted sum {r["index_sum"]:.5g}. Use the tree coupling 8π²/(48+Re z₁−2 Re z₂) in the main insertion. The z_i are V147 offsets, distinct from the momentum variable z. This coupling choice is a reference prescription.

### Two numerical methods

The proper-time calculation splits the integral at two different points, summing short times in the winding basis and long times in the original momentum basis. An independent Mellin calculation uses a=2π/√3, ℓ=log(4a/t²) and the integrand

    exp(u ℓ) Γ(1+u)⁴ Γ(2−u) / [u² Γ(1+2u)]
       × [1/u − 1/(1+u) + Σ' ∫₁^∞ dv exp(−a Q v)(v^u + v^(−1−u))].

This is the completed hexagonal Epstein transform multiplied by the transform of F, integrated on 0<Re u<2 with measure du/(2πi). For small t use the poles at 0 and −1, retaining the logarithms through order t². Derivatives with respect to log t are taken on this expression before solving for the fields. The O(t⁴) terms with logarithms are omitted. The numerical check uses the original momentum-dependent integral.

At t={k["messenger_times_side"]:.6g}, J={k["J"]:.9f}. The two direct checks agree with the residue result to absolute tolerance {k["absolute_crosscheck_tolerance"]:.0e}. The first two log derivatives are {k["d_log_mass"][0]:.7f} and {k["d_log_mass"][1]:.7f}. About {100*k["above_wall_fraction"]:.2f}% of this diagram comes from momenta above the assumed V145 wall matching scale, and {100*k["above_first_KK_fraction"]:.3f}% above the first KK mass. These fractions diagnose extrapolation. They do not bound unknown threshold effects.

## Coupled stability

Use the [V147 logarithmic metric and singlet repair](SUSY_V147_KAHLER_SYMMETRY_AND_STABILITY_AUDIT.md) with the V148 fixed coefficient c=1/2. In terms of the first log argument r₁, wall field N₀, normalized X coordinate x and bare mass m₀, use

    m = exp(k/2) r₁ |m₀+κ √f N₀ x|,
    |Δ| = exp(k) r₁² κ f |N₀|,    L = L₀ exp(−k/2).

The split uses the leading X auxiliary in the V147 gauge threshold convention. The much smaller N₀ auxiliary, gravitational changes to the messenger multiplet, gauge corrections beyond one insertion, and other finite counterterms are omitted. Include all derivatives of the displayed expression in the real and imaginary mass matrices. In particular m L still depends on r₁, so the correction is not simply an area power. The transverse calculation differentiates the partner kinetic terms as well.

For comparison with V148 first allow its two continuous volume coefficients to respond at equal normalized fluxes. The observed raw shift in the maximum gauge-action residual at the old inputs gives {old["gauge"]["max_visible_action_residual"]:.4g}. Restoring the previous messenger and soft targets changes the bare messenger mass by {report["bare_mass_change_GeV"]:.5g} GeV and the breaking parameter f by {report["relative_f_change"]:.3g} relative. No adjustment of c is made.

| Winding model | Relative amplitude | δV / f² | X (GeV) | Lightest mass (GeV) | Gauge residual |
| --- | ---: | ---: | ---: | ---: | ---: |
{rows}

Every row has 64 positive local scalar masses squared. The extra rows keep the reference fit fixed. The running proxy interpolates each V145 action linearly in log momentum between its messenger, matching and upper-wall values and freezes it outside that interval. It uses the ratio of the resulting integral to the tree integral as a constant rescaling. The UV proxy removes a fraction equal to the calculated above-wall contribution, also as a constant rescaling. These probe normalization sensitivity only. The full running and field-dependent threshold derivatives remain unknown.

For the corrected reference Hessian the V148 rank-one test gives D_crit={r["critical_D_power_2"]:.6g} for a further term f² D exp(2k). It gives D_crit={r["critical_D_power_1p5"]:.6g} for power 3/2. These are limits on additional perturbations of those particular shapes.

### Why the total is not unique

For instance, an even bulk scalar H can have an independent wall interaction with the supersymmetry-breaking source proportional to X†X H†H/Λ⁴ under the wall superspace integral. Its neutral bilinears respect the listed charges. In the free, massless reference propagator, a unit insertion gives a proper constant-mode mass squared f²/(Λ⁴ A₀), with A₀=√3 L₀²/6. The first-order winding response per real scalar is three times V148's uniform quotient result because of the fixed-point overlap. At Λ equal to the assumed upper wall scale the change is {c["energy_per_unit_coefficient_GeV4"]:.4g} GeV⁴ per unit coefficient at the reference geometry. This diagnostic illustrates an independent input, without assigning that shift to a physical hypermultiplet.

The theory does not fix the complete quadratic operators for the broken gauge fields, hypers, tensor, gravity and their partners with wall mixing. It also leaves localized kinetic terms, the regulator and matching of the finite contact operators unspecified. The calculation covers the whole tower of one defined gauge diagram. A unique complete interacting KK determinant cannot be inferred from the anomalies, projected masses and running couplings alone.

## Can membrane nucleation select the flux?

Drop the continuous volume constraints for this second calculation. Fix the compact bulk and Euler momenta to zero and allow charged membranes to lower the wall momentum. This is an additional physical hypothesis. The parent theory has no specified membrane charge spectrum or tension law. The following stationary points solve ∂V=0 in each fixed sector, without subtracting the resulting energy.

| Wall coefficient | Relaxed V (GeV⁴) | Lightest mass (GeV) |
| ---: | ---: | ---: |
{compact}

All three are scalar minima. A unit discharge from zero overshoots into negative energy. Even the first third-step overshoots. For a continuous wall coefficient the flat point shifts from {f["no_winding_wall"]:.8f} to {f["continuous_wall"]:.8f} when the winding contribution is included at identical input couplings. Keeping the old cancellation coefficient gives V={f["old_wall_with_winding_GeV4"]:.5g} GeV⁴ after relaxation.

As a resolution test use V148's hypothetical {f["depth"]}-form triangular lattice. The end step is f²/3^{f["depth"]}≈{f["wall_step_GeV4"]:.4g} GeV⁴. The correction moves the continuous target by approximately {f["displacement_steps"]:.3g} such steps. For the implemented numerical function the code finds the adjacent grid points around the zero and solves all scalar equations there. All 64 masses stay positive on each side. The flux index is chosen by a ceiling operation only to define the transition test. The actual position within the final cell is unknowable at the accuracy of the couplings and the loop calculation. The tiny formal energies in the certificate are not physical predictions.

### Test of gravitational stopping

Consider a thin membrane with constant tension T, a positive parent energy ρ, and a downward energy jump ε. Assume a thin-wall Euclidean saddle with Einstein gravity and neglect variation of other fields across the wall. Define F as the reduced Planck mass, s=3T²/(4F² ε), x=ρ/ε and d=√[(1−s)²+4sx]. The signed caps and action are

    R = 3 T/(ε d),     β_out=(1−s)/d,     β_in=(1+s)/d,
    B = 2 π² R³ T / [(1+β_out)(1+β_in)].

The semiclassical rate contains exp(−B). An independent test recovers this expression from the two Euclidean cap actions and checks the junction condition. The weak gravity limit gives 27π² T⁴/(2 ε³). [Brown–Teitelboim instantons](https://arxiv.org/abs/1804.09985) and [flux discharge, equations 27–29](https://arxiv.org/abs/2309.07223) motivate this test.

| Same wall tension on both jumps | B arriving at the smallest positive cell | B leaving for negative energy |
| --- | ---: | ---: |
| T=ε^(3/4) | {fast["arrival"]["B"]:.5g} | {fast["departure"]["B"]:.5g} |
| T chosen for s=2 on arrival | {braked["arrival"]["B"]:.5g} | {braked["departure"]["B"]:.5g} |

In the first trial gravity gives essentially no preference for stopping in the target cell. In the second it suppresses arrival as well as onward decay. The large exponents depend on the illustrative cell position, but a bound applies throughout the last cell.

For a repeatable channel landing within one positive step of zero, 1≤x≤2. The action equals 96π² F⁴ s² divided by ε d(d+1+s)(d+1−s). For s≤1 the three factors in the denominator have product below 96. For s≥1 use d≤s+3, so their product is at most 4s × 6s × 4. Therefore

    B ≥ π² F⁴ min(s²,1)/ε.

At ε≤f² the supercritical branch has B≥{f["supercritical_B_lower_bound"]:.3g}. Even an illustrative requirement B≤1000 forces s≤{f["s_upper_at_B_1000"]:.3g}. At such small s the same gap and tension give effectively the same exponent for a further downward step, including the step to negative energy. This is an obstruction for a repeatable nearly equal-gap channel. It does not exclude a terminal charge sector, changes of membrane tension, multiple interacting fluxes or a separate state-selection principle. No absolute decay time follows without the wall solution, prefactor and cosmological history.

## Decision

**G1–G8 remain open.** The specific winding correction preserves the conditional scalar minimum and moves the vacuum energy by roughly 10³⁵ GeV⁴. The membrane calculation finds no automatic stopping rule in the tested model. The next missing microscopic inputs are the localized quadratic operators for the bulk supermultiplets and a membrane sector deriving charges, tensions and allowed endpoints. The stability of the full compact vacuum and radiative protection of its energy remain unproved.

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
