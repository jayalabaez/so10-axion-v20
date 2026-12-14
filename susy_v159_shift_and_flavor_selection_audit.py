"""V159. Shift-symmetric matter current, supergravity thresholds and cold selection."""

import argparse
import json
from itertools import groupby
from pathlib import Path

from scipy.optimize import brentq

import susy_v158_parity_flavor_vacuum_audit as previous
import v159_cold as cold
import v159_domains as domains
import v159_heat as heat
import v159_rules as rules
import v159_shift as shift


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V159_SHIFT_AND_FLAVOR_SELECTION_AUDIT"
OUT_JSON = ROOT/(STEM+".json")
OUT_MD = ROOT/(STEM+".md")
OUT_SVG = ROOT/(STEM+".svg")
PARENT = "a40cb0efb34f2d710dc9317257629a4ac1d215b2de82a9aa8ffca7867add2040"
common = previous.common


def inputs():
    parent = common.load_bound(previous.OUT_JSON,PARENT)
    for name,sha in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name)!=sha:
            raise ValueError("changed V158 component "+name)
    if (previous.render_markdown(parent)!=previous.OUT_MD.read_text(encoding="utf-8")
            or previous.render_figure(parent)!=previous.OUT_SVG.read_text(encoding="utf-8")):
        raise ValueError("changed V158 document")
    _,v156,_,data = previous.inputs()
    return parent,v156,data


def build_report():
    parent,v156,data = inputs()
    result = shift.calculate()
    selected = result["trial"]
    delta = float(selected["values"][1]["shift_GeV4"])
    bath = heat.Bath(heat.Spectrum(data))
    eq = brentq(lambda x:bath.eos(x)[0]*x**4-abs(delta),1.,200.)
    # Flat Lambda-CDM reference, neglecting the small radiation correction.
    h_today = 67.4/(3.08567758149e19)*6.582119569e-25
    reference = 3*(heat.MPL*h_today)**2*(1-.315)
    comparison = dict(equality_GeV=eq,Lambda_reference_GeV4=reference,
                      over_Lambda=delta/reference,over_old=delta/parent["vacuum"]["central"]["energy_GeV4"],
                      over_radiation=delta/parent["vacuum"]["radiation_GeV4"])
    heating = heat.calculate(parent,v156,data,delta)
    spatial = domains.investigate(parent)
    if (not result["bare"]["ray"][1]["delta_GeV4"]<0<selected["ray"][1]["delta_GeV4"]
            or not delta<0 or selected["common_GeV2"]<=0 or selected["supertrace4_GeV4"]<=0
            or heating["injection_deficit"]<1.e14 or max(r["drift"] for r in spatial["runs"])>5.e-6
            or min(r["rows"][3][k] for r in spatial["runs"][:5] for k in ("positive","negative"))<.25):
        raise ArithmeticError("reassess the thermal or vacuum conclusions")
    paths = [Path(__file__)]+[Path(p.__file__) for p in (shift,cold,domains,heat,rules)]
    paths += [ROOT/("test_"+p.name) for p in paths]
    report = previous.v158_vacuum.ref.printable(dict(
        version="V159",schema="susy_v159_shift_selection_v1",
        parent_core_sha256=PARENT,gate_ledger=parent["gate_ledger"],
        artifact_hashes={p.name:common.file_sha(p) for p in paths},
        charges=rules.ledger(),gravity=result,comparison=comparison,heating=heating,
        cold=cold.cold(parent),spatial=spatial,
        terminal_decision=dict(added_tree_energy_zero=True,local_tree_curvature_positive=True,
            universal_splitting_obstruction=True,reference_portal_insufficient=True,
            both_signs_in_cold_trial=True,loop_cancellation=False,
            complete_vacuum_energy=False,physical_vacuum_selection=False,
            thermal_equilibrium_established=False,stable_wall_network_established=False,
            global_minimum=False,finite_symmetry_certified=False,closed_gates=[])))
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_figure(report):
    run = report["spatial"]["runs"][1]
    colors = ["#174d81","#3e739e","#7fa5bd","#c2d6dd","#f6f5ef",
              "#f6dabb","#eea564","#d36b36","#9d3d1c"]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1110" height="615" viewBox="0 0 1110 615">',
           '<title>Both signs emerge in a cold flavor-field quench</title>',
           '<desc>Three slices through the same periodic cube at times 2, 6 and 12. '
           'Blue regions have negative field and orange regions have positive field.</desc>',
           '<rect width="1110" height="615" fill="#f8faf9"/>',
           '<g font-family="Arial, sans-serif" font-size="16" fill="#173348">',
           '<text x="42" y="49" font-size="28" font-weight="bold">Both signs appear as the flavor field rolls away from zero</text>',
           '<text x="42" y="82">Same slice of the 48³ cold simulation. The percentages below each map use the full volume.</text>']
    for i,plane in enumerate(run["slices"]):
        s = plane["s"]
        point = next(v for v in run["rows"] if v["s"]==s)
        left = 42+i*357
        out.append(f'<text x="{left}" y="130" font-weight="bold" font-size="19">μt = {s:g}</text>')
        paths = [[] for _ in colors]
        for j,row in enumerate(plane["rows"]):
            k = 0
            for c,pixels in groupby(row):
                width = len(list(pixels))
                paths[int(c)].append(f"M{k} {j}h{width}v1h-{width}Z")
                k += width
        out.append(f'<g transform="translate({left} 148) scale(3.25)" shape-rendering="crispEdges">')
        for color,line in zip(colors,paths):
            if line:
                out.append(f'<path d="{"".join(line)}" fill="{color}"/>')
        out += ["</g>",f'<text x="{left}" y="490" fill="#174d81">Below −0.5u   {point["negative"]:.1%}</text>',
                f'<text x="{left+166}" y="490" fill="#9d3d1c">Above 0.5u   {point["positive"]:.1%}</text>']
    for i,color in enumerate(colors):
        out.append(f'<rect x="{42+i*52}" y="529" width="52" height="15" fill="{color}"/>')
    out += ['<text x="42" y="568">−u</text><text x="274" y="568">0</text><text x="490" y="568">+u</text>',
            '<text x="554" y="544">The color scale clips at ±u. The seed has zero mean.</text>',
            '<text x="554" y="570">These early regions may evolve or disappear later.</text></g></svg>']
    return "\n".join(out)+"\n"

def render_markdown(report):
    g = report["gravity"]
    naked,boundary,trial = g["bare"],g["zero_common"],g["trial"]
    delta = trial["values"][1]["shift_GeV4"]
    compare = report["comparison"]
    heating = report["heating"]
    thermal = heating["thermal"]
    portal = heating["portal"]
    bath = heating["primary"]
    runs = report["spatial"]["runs"]
    cold = report["cold"]
    grav = "\n".join(f'| {v["xi"]:.8g} | {v["common_GeV2"]:.5g} | {v["ray"][1]["delta_GeV4"]:.5g} | '
                     f'{v["supertrace2_GeV2"]:.5g} | {v["supertrace4_GeV4"]:.5g} | {v["values"][1]["shift_GeV4"]:.6g} |'
                     for v in (naked,boundary,trial))
    outcomes = "\n".join(f'| {r["n"]}³ | {r["b"]:.2f} | {r["seed"]} | {r["offset"]:g} | {r["step"]:.2f} | '
                        f'{r["rows"][3]["negative"]:.3%} | {r["rows"][3]["positive"]:.3%} | {r["drift"]:.3g} |'
                        for r in runs)
    return f"""# V159. Can flavor breaking leave the vacuum energy unchanged?

**At tree level, yes in a restricted redesign. The cancellation fails at one loop.** A different flavor constraint and kinetic term leave the [V150 background](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) unchanged at two parity-related solutions. All {g["total_positive"]} retained real modes are locally positive in the tree test of the new sector. Supersymmetry breaking still splits its scalar and fermion masses. A sum rule below rules out simultaneous cancellation of two mass supertraces using this one universal kinetic factor.

**The reference bath cannot choose between the signs through the calculated portal.** The visible temperature reaches {bath["vis_peak_GeV"]:.0f} GeV. Even assigning all the calculated outgoing energy to the flavor sector gives only {bath["equivalent_GeV"]:.2f} GeV of equivalent radiation temperature. A cold quench generates both signs in the unbiased samples. The model has no established cosmological selection mechanism.

![Early cold evolution of C]({OUT_SVG.name})

## Replacing the old flavor constraint

Keep the low-energy sign and wall weights of [V158](SUSY_V158_PARITY_FLAVOR_VACUUM_AUDIT.md). Give T and E opposite unit charges under a new trial global number. All other fields have charge zero under it. This forbids D T² and η M E C. Drop the Y,Z exchange pair and its kinetic term. Assume this new sector is described by

    W_fl = λ D(C²−u²) + κ E C T,     λ=0.30, κ=0.40, u=10⁴ GeV.
    J_fl = Z(X) [ |C|² − Re(ζ C²) + |T|² + |D|² + |E|² ],
    Z(X) = 1 − ξ |X|²/F²,          ζ=1, F=2.435×10¹⁸ GeV.

Subtract J_fl/F² from the first logarithm argument. The other couplings, old loops and frozen volume coefficients are those of the V158 reference before adding the four new fields. This is a four-dimensional trial. The [shift symmetry of a Kähler potential](https://arxiv.org/abs/hep-ph/0004243) motivates the combination 2(Im C)². It is a symmetry of the current only. The superpotential breaks real translations of C. With W fixed this is a physical change to the logarithm.

The mod-six bookkeeping requires an additional orientation spurion ζ of charge +2 to write this current. A fixed unit value weakens the old rule. In particular ζ X C², ζ η B C and M² ζ² D are allowed superpotential terms. Their coefficients and additional local terms are set to zero here. These choices are unprotected. The new global number, finite anomalies, its possible relics and the ultraviolet origin of the current require independent tests.

F_D=0 now requires C=±u. Then F_T=F_E=F_C=0 gives E=T=D=0. At either root W_fl, its first derivatives, J_fl and the first derivatives of J_fl vanish identically. Thus the contribution to the old potential, its old-field gradients and the mixed quadratic block vanish. The old stationary solution carries over without a change of the volume coefficients. This proves **zero added tree energy**, independent of the numerical accuracy of the old zero. The old cancellation already assumed continuous volume coefficients. No quantized solution follows.

Use C/M for opposite-sign Dirac entries and the original η=3×10⁻¹³ for equal-sign entries. The largest magnitudes of the fitted coefficients are {portal["coefficient_max"][1]:.4f} and {portal["coefficient_max"][0]:.4f}, respectively. These inputs reconstruct the [V156](SUSY_V156_INFLATION_AND_FLAVOR_AUDIT.md) target in the diagonal charged-lepton convention. The fitted matrix and charge checks are in the data.

## Gravity spoils the rigid cancellation

Use the [V147 matter metric](SUSY_V147_KAHLER_SYMMETRY_AND_STABILITY_AUDIT.md) and the usual [chiral supergravity mass terms](https://arxiv.org/abs/hep-ph/9707209). Write the two background logarithm arguments as r,b. Define w=W/(f F) and V̂=V/f², where f is the V150 breaking source. At the old real solution define

    R₀ = −(f/F)² ∂V̂/∂r,          S = (f/2F) ∂V̂/∂Re w,
    A₀ = (f/F) b₁ ∂w/∂z₁,       U = f + A₀ X.

Here b₁ is the old coordinate length, distinct from b. The derivatives are independent insertions with other W derivatives held fixed. The old volume terms and V149 winding correction enter the response. Write Z_X=−ξ X/F² on the real solution. Inverting the coupled X and flavor metric gives

    A = A₀ − Z_X U/Z,    R = R₀ + (2 A₀ Z_X U + ξ U²/F²)/(b Z).

For the real mixed solution C=u, let M be the symmetric holomorphic flavor mass matrix divided by Z. Its only nonzero pairs are C,D and T,E with entries 2λu/Z and κu/Z. In this section M denotes that matrix. Let L=diag(1,0,0,0) in the order C,T,D,E. The C holomorphic second derivative of the current produces a connection term −A L in the covariant mass. The new fields have zero auxiliary fields, so a goldstino projection along them vanishes. The canonical fermion squared matrix and the two real scalar blocks are

    H = (r/b) (M−A L)²,
    H± = H + d I ± B,
    d = r (R + A²/b),    B = r [(S + 2A/b) M − (R + 2A²/b) L].

At C=−u the paired entries reverse sign and the eigenvalues agree. The old 68 directions include the two A,B multiplets and 30 transverse modes. The other eight come from H±. A separate calculation directly inverts the five-field kinetic matrix and differentiates the potential along real and imaginary paths. This checks the scalar blocks. The full visible fields remain fixed.

### A second stability test

At C=D=E=0 the rigid energy is λ²u⁴ along T. The leading large-T quadratic cost on this direction is controlled by d for |T|≪F. With ξ=0 a direct evaluation at T=10⁸ GeV gives energy **below** the proposed solution, even though its local Hessian is positive. The trial ξ=1 lifts that direction at both 10⁸ and 2×10⁸ GeV. This is a fixed-background tree test. It leaves the global minimum and lifetime open.

| ξ | d in GeV² | ΔV at T=10⁸ GeV in GeV⁴ | Str m² in GeV² | Str m⁴ in GeV⁴ | One-loop ΔV in GeV⁴ |
| ---: | ---: | ---: | ---: | ---: | ---: |
{grav}

### Why one universal coefficient cannot protect this spectrum

With one weight per real scalar and minus two per Weyl fermion, the matrix identities give

    Str m² = 8d,
    Str m⁴ = 4d tr H + 8d² + 2 tr(B²).

For d≥0 all terms in the second line are nonnegative. At d=0 the diagonal C component of B is −r A²/b. Vanishing B would force A=0 and then S=0 since M is nonzero. But the old fixed action gives S={g["background"]["S"]:.8g} GeV. Thus **Str m⁴ is strictly positive throughout d≥0**, including the value of ξ that cancels Str m². The independent eigenvalue sums agree with both identities. Turning off A,R,S gives the rigid cancellation exactly. This obstruction concerns this field content and coupling ansatz. Additional multiplets, running local operators or a different kinetic geometry could change it.

At the stationary background use the [one-loop potential](https://arxiv.org/abs/hep-ph/0111209)

    ΔV₁(Q) = Str [ m⁴ (ln(m²/Q²)−3/2) ] / (64π²),
    ∂ΔV₁/∂ln Q = −Str m⁴/(32π²)    at fixed inputs.

This is the new four-multiplet supergravity threshold with no added finite vacuum counterterm. At ξ=1 it is {delta:.6g} GeV⁴ at Q=10 TeV, ranging from {trial["values"][0]["shift_GeV4"]:.5g} to {trial["values"][2]["shift_GeV4"]:.5g} GeV⁴ for Q=5 to 20 TeV. The background has no new tree tadpole, so re-minimization affects the energy beyond first order in this loop expansion. A full loop-corrected Hessian has not been established. Physical scale independence requires the rest of the matched action and its running. This isolated scale dependence diagnoses a missing protection mechanism.

The magnitude at 10 TeV is {abs(compare["over_old"]):.4g} times V158's selected residual with the opposite sign. If left uncompensated it equals the reference radiation density in magnitude at about {compare["equality_GeV"]:.2f} GeV. This comparison is not a prediction of a turnaround. For scale, 3 F² H_today² (1−Ω_m) with [Planck base ΛCDM](https://arxiv.org/abs/1807.06209) H_today=67.4 km/s/Mpc and Ω_m=0.315 gives {compare["Lambda_reference_GeV4"]:.4g} GeV⁴. The isolated correction is about {abs(compare["over_Lambda"]):.3g} times that magnitude. The allowed perturbation δW=εζ X C² changes the stationary tree energy at first order by {g["dV_d_XC2_GeV4"]:.5g} ε GeV⁴. Even ε of order {g["change_for_loop"]:.3g} matters at the calculated loop scale.

## Does cooling select the desired solution?

### If the flavor fields equilibrate

Use Θ for the flavor temperature and T for the scalar. Retain the [leading high-temperature free energy](https://arxiv.org/abs/hep-ph/9901312) of four chiral multiplets, Θ² tr(W″†W″)/8 up to constants. Work on the real slice C=c, T=t with D=E=0. This approximation excludes resummation, tunneling and low-temperature decoupling.

In V158 set a=ηM, h=λ²+κ²/4, q=κ²/4 and mᵢ²=−dᵢ f²/M². Here M again denotes the old heavy scale. The reduced free energy is

    λ²(c²+t²−u²)² + κ²c²(t+a)² + m_C²c² + m_T²t²
    + Θ² [h(c²+t²) + 2q a t] + constants.

The last term biases t toward negative values. On the path c=0, t=−x the stationary and real C curvature equations are

    Θ² = x[2λ²(u²−x²)−m_T²]/(h x−q a),
    m_C,eff² = m_C²−m_T² + κ²(x−a)² + q a Θ²/x.

For q a/h < x ≤ √(u²−m_T²/(2λ²)) the last expression is strictly convex in x. Dividing the rational term gives a linear function plus a positive multiple of 1/(x−q a/h). Its minimum is {thermal["minimum_mass2_GeV2"]:.5g} GeV² near Θ={thermal["temperature_at_min_GeV"]:.1f} GeV. The old path has no forced loss of stability in this channel in the polynomial model. Changing which branch has lower free energy would still require dynamics.

For the redesign the leading potential becomes

    λ²(c²−u²)² + κ²c²t² + Θ² [h c² + q t²].

The origin loses stability along real C at Θ_c=√2 λu/√h={thermal["critical_GeV"]:.2f} GeV. Below it, t=0 and |c|²=u²−hΘ²/(2λ²) minimize the polynomial at positive temperature. Both signs have identical energy. Gravity-scale masses are negligible near this temperature. The leading calculation alone cannot choose a sign.

### Is there such a bath?

Start with an empty flavor sector in the conditional pressureless [V155 reheating history](SUSY_V155_COLD_REHEATING_AUDIT.md). The [V157 nonlinear result](SUSY_V157_NONLINEAR_RETURN_AND_WALL_AUDIT.md) limits this extrapolation. A large **visible** temperature does not enforce a common temperature for weakly coupled sectors. See [ultraviolet freeze-in](https://arxiv.org/abs/1909.07992) and [separate-temperature relics](https://arxiv.org/abs/0808.2318).

For the dimension-five interaction g Φ L H_u Nᶜ/M, include the massless two-fermion contact channels with L,H_u components initially populated. Two same-spin initial choices contribute |g|²/(16πM²) each and four mixed assignments contribute half that each. Include two weak components and conjugates. With Maxwell–Boltzmann density T_v³/π² per degree of freedom and visible temperature T_v, the reaction density is

    γ = ||g||² T_v⁶/(π⁵ M²),       Q_out = 6 T_v γ.

Here ||g||² is the sum of squared coefficients on dynamical entries, {portal["old_norm2"]:.5g} in V158 and {portal["new_norm2"]:.5g} here. Each massless incoming particle has mean energy 3 T_v. Assign both outgoing energies to the radiation estimate even though one particle is a singlet neutrino. Treating all these particles as massless overstates the available channels near thresholds. Additional independent portals, initial condensates and hard nonthermal parents are excluded.

Integrate the V155 radiation equation of state with total source Γρ_φ, subtract Q_out from the visible bath, and follow outgoing energy with radiation redshift. Include the candidate constant in the Friedmann equation through cooling to 1 TeV. The injected energy is converted to an **equivalent** temperature with 15 relativistic degrees of freedom. This is an energy diagnostic and does not assume actual equilibration.

| Case | Visible peak in GeV | Peak assigned energy in GeV⁴ | Equivalent temperature in GeV |
| --- | ---: | ---: | ---: |
| V158 portal | {heating["old"]["vis_peak_GeV"]:.1f} | {heating["old"]["portal_peak_GeV4"]:.4g} | {heating["old"]["equivalent_GeV"]:.4f} |
| New portal | {bath["vis_peak_GeV"]:.1f} | {bath["portal_peak_GeV4"]:.4g} | {bath["equivalent_GeV"]:.4f} |
| Rate multiplied by 1,000 | {heating["enhanced"]["vis_peak_GeV"]:.1f} | {heating["enhanced"]["portal_peak_GeV4"]:.4g} | {heating["enhanced"]["equivalent_GeV"]:.4f} |

The nominal peak falls short of the required energy by a factor {heating["injection_deficit"]:.3g}. The integrated filling measure ∫γ dt/(16 T_v³/π²) is {bath["exposure"]:.4g}. Halving the time-step cap reproduces the peak. In a separate test divert a fraction B of the inflaton decay energy directly to relativistic flavor products. Reaching the critical density requires B≈{heating["required_branch"]:.5g} in this history. An independent early-time check uses ρ_rad/ρ_initial≈(2Γ/5H_initial)(a⁻³ᐟ²−a⁻⁴), maximal at a=(8/3)^(2/5), giving {heating["analytic_branch"]:.5g}. This is an energy requirement. Such a decay and rapid internal thermalization remain assumptions.

## When the fields start cold

At T=D=E=0, the origin has tachyonic real C with μ=√2 λu={cold["mu_GeV"]:.3f} GeV. An initial |T| above {cold["T_to_remove_instability_GeV"]:.1f} GeV would remove that instability at the origin with the other backgrounds fixed. The starting fields matter.

For a sudden change from positive mass μ to squared mass −μ², integrate the growing modes of the canonical field √2 Re C. Use only 0<q=k/μ<1. The initial frequency in units of μ is ω=√(q²+1). The squared mode amplitude grows relative to its initial value by the additive amount (1−q²+ω²) sinh²(s√(1−q²))/(1−q²), s=μt. Subtract the initial variance. Linear evolution reaches an added variance 0.01 u² in Re C at s={cold["quench"][1]["mu_t"]:.3f}. This quench is an imposed initial condition. The calculated portal did not generate it.

Follow the real invariant subspace in a periodic cube. For c=Re C/u and space in units 1/μ the rigid equation and conserved dimensionless energy are

    c″ = ∇²c + c − c³,
    E = 2⟨c′² + |∇c|²⟩ + ⟨(1−c²)²⟩.

Use Gaussian Fourier amplitudes with variance λ²/(2ω L³), L=2π/Δq, and independent velocities with ω² times that variance. The solver uses a spectral Laplacian and fourth-order symmetric time stepping. This is a [classical lattice trial](https://arxiv.org/abs/2006.15122). Gravity, thermal noise, quantum scattering and fluctuations in the other fields are omitted. H_initial Δt is only {report["spatial"]["H0_t"]:.3g} by the end. The figure interpolates the central grid slice for display. All volume fractions use the original grid.

| Grid | Δq | Seed | Initial mean | Step | c < −0.5 at s=6 | c > 0.5 at s=6 | Max sampled drift |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{outcomes}

In the fine reference run the kinetic and gradient power above two thirds of the grid limit in at least one direction is {runs[1]["rows"][-1]["outer"]:.2%} at s=12. Both signs are present in the unbiased trials. A mean displacement of 0.25u favors one sign early. These observations establish neither permanent domains nor the sign in a cosmological volume.

If the sign is global, the real kink C=u tanh(λu x) has rigid tension 8λu³/3={cold["kink_tension_GeV3"]:.4g} GeV³. Motion into another field cannot avoid the |F_D|² cost at Re C=0 in this rigid model. A discrete gauge identification would change the defect question and requires an independent construction.

## Decision

Keep the zero tree contribution and the restricted supertrace obstruction. Do not accept the candidate as a radiatively stable cosmology. The next targeted test is a microscopic completion that controls the ζ-dependent operators and the unequal supergravity splittings, followed by a calculation of flavor initial conditions during inflation. The compact vacuum, full late energy, global symmetry realization and G1–G8 remain open.

Run `python -B susy_v159_shift_and_flavor_selection_audit.py --write` to rebuild the [audit data]({OUT_JSON.name}) and figure.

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
