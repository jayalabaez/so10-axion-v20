"""V152. Finite-temperature selection tests for the V151 messenger vacuum."""

import argparse
import json
from pathlib import Path

import numpy as np

import susy_v151_messenger_escape_audit as previous
import v152_hot_messengers as messenger
import v152_thermal_escape as escape
import v152_thermal_functions as functions
import v152_thermal_history as history


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V152_THERMAL_SELECTION_AUDIT"
OUT_JSON = ROOT / (STEM+".json")
OUT_MD = ROOT / (STEM+".md")
OUT_SVG = ROOT / (STEM+".svg")
PARENT_CORE = "ff4d7c0326643a44c4eabddf6db616940d96948c707f6dcf0fd5efe0dbb8d6ae"
common = previous.common


def inputs():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name)!=digest:
            raise ValueError("changed V151 artifact "+name)
    if previous.render_markdown(parent)!=previous.OUT_MD.read_text(encoding="utf-8"):
        raise ValueError("changed V151 report")
    data,_ = previous.inputs()
    if (parent["terminal_decision"]["thermal_selection_established"]
            or data["top_stop_joint"]["active_winding_index"]!=86.4):
        raise ValueError("unexpected thermal inputs")
    return parent,data


def build_report():
    parent,data = inputs()
    m = messenger.Bath(data)
    plasma = history.Plasma(m,data)
    trace = plasma.history()
    cold = escape.cold_window(m)
    drift = [escape.drift(plasma,n) for n in (23,60)]
    response = trace["response_at_075"]
    if (abs(m.landmarks["peak_r"]-parent["reduced"]["landmarks"]["peak_r"])>1.e-6
            or not response["with_gauge_rings"]<0<response["leading"]
            or [len(row["folds"]) for row in trace["gaps"]]!=[2,2,0,0,2]
            or abs(drift[0]["mesh_minimum"]/drift[1]["mesh_minimum"]-1)>.001):
        raise ValueError("thermal diagnostics changed")
    x = np.arange(50.,201.)
    plot = dict(start=50,step=1,t=.75)
    for name,c in (("ideal",0.),("leading",response["leading"]),
                   ("rings",response["with_gauge_rings"])):
        plot[name] = np.round(1.e6*m.potential(x,.75,True,log_coeff=c),6)
    trace["roots_with_rings_at_075"] = m.roots(.75,log_coeff=response["with_gauge_rings"])
    paths = [Path(mod.__file__) for mod in (messenger,escape,functions,history)]+[Path(__file__)]
    paths += [ROOT/("test_"+p.name) for p in paths]
    report = previous.previous.printable({
        "version":"V152","schema":"susy_v152_thermal_selection_v1",
        "parent_core_sha256":PARENT_CORE,"V150_reference":parent["V150_reference"],
        "inputs":dict(sqrt_f_GeV=m.scale,b=m.b,h=m.h,m=m.m,k=m.k,zero=m.zero,
                      cold_saddle=m.landmarks["peak_r"],gstar=history.GSTAR,
                      reduced_planck_GeV=history.MPL,actions_at_10_TeV=plasma.initial,
                      first_YM_GeV=min(v["YM_GeV"] for v in data["top_stop_joint"]["hidden_hierarchy"])),
        "history":trace,"slope_plot":plot,"drift":drift,"cold_window":cold,
        "terminal_decision":{
            "conditional_cold_local_minimum":True,"conditional_reduced_O3_lower_bound":True,
            "leading_pressure_removes_inner_minimum_in_band":True,
            "pressure_response_sign_controlled":False,"singlet_equilibrium_established":False,
            "thermal_selection_established":False,"reheat_limit_established":False,
            "full_lifetime_established":False,"radiatively_protected_vacuum_energy":False,
            "full_compact_vacuum_verified":False,"closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],
        "artifact_hashes":{p.name:common.file_sha(p) for p in paths},
    })
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_figure(report):
    """Slope, not force. A crossing from negative to positive marks a minimum."""
    series = report["slope_plot"]
    x0,dx = series["start"],series["step"]
    def tx(x):
        return 90+5*(x-50)
    def ty(y):
        return 242-10*y
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 600" width="1080" height="600">',
        '<title>Thermal pressure and the messenger minimum at T = 0.75 √f</title>',
        '<desc>The leading pressure leaves a negative free energy slope. Adding gauge rings '
        'restores a zero near x = 54 in this approximation.</desc>',
        '<rect width="1080" height="600" fill="#fafbf9"/>',
        '<g font-family="Arial, sans-serif" fill="#193047">',
        '<text x="40" y="48" font-size="29" font-weight="bold">Does the plasma erase the minimum?</text>',
        '<text x="40" y="81" font-size="18">T = 0.75 √f    ·    A rising crossing of zero marks a local minimum.</text>',
        '<text x="90" y="110" font-size="15" fill="#486075">Free energy slope   10⁶ dU/dx</text>']
    for tick in range(-25,11,5):
        y = ty(tick)
        color = "#7890a0" if tick==0 else "#d8e1e5"
        svg += [f'<path d="M90 {y} H840" stroke="{color}"/>',
                f'<text x="74" y="{y+5}" font-size="15" text-anchor="end">{tick}</text>']
    for tick in range(50,201,25):
        svg.append(f'<text x="{tx(tick)}" y="518" font-size="15" text-anchor="middle">{tick}</text>')
    for key,color,label in [("ideal","#406599","Ideal gas"),("leading","#ba4d20","Leading pressure"),
                            ("rings","#047963","With gauge rings")]:
        vals = series[key]
        points = " ".join(f"{tx(x0+i*dx):g},{ty(v):.2f}" for i,v in enumerate(vals))
        svg += [f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="3.5"/>',
                f'<text x="855" y="{ty(vals[-1])+6:.2f}" font-size="18" fill="{color}" '
                f'font-weight="bold">{label}</text>']
        for i in range(1,len(vals)):
            if vals[i-1]<0<vals[i]:
                x = x0+dx*(i-vals[i]/(vals[i]-vals[i-1]))
                svg.append(f'<circle cx="{tx(x):.2f}" cy="242" r="6" fill="{color}" stroke="white" stroke-width="2"/>')
    svg += ['<text x="465" y="551" font-size="18" text-anchor="middle">Field coordinate x = −Re X / √f</text>',
            '<text x="40" y="582" font-size="15" fill="#486075">V152    ·    Equilibrium singlets, fixed geometry. The pressure expansion has an uncertain sign.</text>',
            '</g></svg>']
    return "\n".join(svg)+"\n"


def render_markdown(report):
    model = report["inputs"]
    trace = report["history"]
    response = trace["response_at_075"]
    pop = trace["population"]
    cold = report["cold_window"]
    drift = report["drift"][-1]
    low,high = trace["gaps"][0]["folds"]
    def roots(points):
        return ", ".join(f"{x:.5g} ({kind})" for x,kind in points) or "none"
    def folds(row):
        return " to ".join(f'{v["t"]:.6f}' for v in row["folds"]) or "none found"
    def zeros(row):
        return ", ".join(f"{r:.5g}" for r in row["restoring_zeros"]) or "none"
    snapshots = "\n".join(
        f'| {s["t"]:.2f} | {roots(s["ideal"])} | {roots(s["tilted"])} | '
        f'{s["critical"]:.5g} | {s["leading"]:.5g} |' for s in trace["snapshots"])
    gaps = "\n".join(
        f'| {r["weight"]:.2f} | {r["occupation"]} | {r["screen"]} | {folds(r)} |'
        for r in trace["gaps"])
    masses = "\n".join(
        f'| {r["field"]} | {r["t"]:.4f} | {r["T_GeV"]:.5g} | {r["vector_only_t"]:.4f} |'
        for r in trace["messenger_crossings"])
    singlets = "\n".join(
        f'| {r["x"]} | {r["light_fermion_over_T"]:.5g} | {r["y"]:.5g} | '
        f'{r["scattering_proxy_over_H"]:.5g} |' for r in pop["singlets"])
    streams = "\n".join(
        f'| {r["xd"]} | {zeros(r["comparisons"][0])} | {zeros(r["comparisons"][1])} | '
        f'{r["vacuum_width_min_over_H"]:.4g} |' for r in trace["decoupling"])
    distances = ", ".join(f'{r["comparison_distance"]:.4g}' for r in drift["friction"])
    return f"""# V152. Can the universe cool into the messenger vacuum?

**A cold start near the V150 minimum remains viable in a reduced model. Hot selection is unresolved.** For T up to {cold["T_max_GeV"]:.4g} GeV the projected minimum survives the specified range of thermal corrections. At higher temperatures the leading visible pressure correction removes the nearby minimum for a finite interval. The next gauge contributions reverse the pressure response in this expansion. This prevents a reliable hot exclusion or a reheating bound.

## Which fields were tested?

Start from the rigid model in [V151](SUSY_V151_MESSENGER_ESCAPE_AUDIT.md), with the [V150 spectrum](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md). On the uncondensed ray define x=−Re X/√f, t=T/√f, p=b−κx and U=F/f² where F is the free energy density. Here √f={model["sqrt_f_GeV"]:.7g} GeV, b={model["b"]:.6g}, κ=0.2, h=0.6 and m=2. The cold rigid barrier is at x={model["cold_saddle"]:.4f}. The messenger mass vanishes at x={model["zero"]:.4f}.

Hold the geometry, wall, flux and ultraviolet couplings fixed. Use the V151 zero-temperature potential Z(x,p) without refitting. Treat the visible plasma as the relativistic MSSM in its gauge-symmetric phase. The broken-phase V150 Higgs mass matrix is not a finite-temperature spectrum. The following additions depend on the background X.

- For the O’Raifeartaigh singlets A,B take the eigenvalues of the two real mass matrices with diagonal entries m²+h²x²±h and m² and off-diagonal magnitude mhx. Drop ±h for the two Weyl masses. The optional screening test adds h²t²/4 to the first scalar entry, a high-temperature sensitivity check only.
- For each real degree use the signed [thermal free energy](https://arxiv.org/abs/hep-ph/9901312) t⁴ J(s), s=mass²/T². Integrate y² log(1−exp(−√(y²+s)))/(2π²) for bosons and −y² log(1+exp(−√(y²+s)))/(2π²) for fermions. The implementation uses a small-s expansion through s¹³ and a Bessel sum elsewhere. Tests integrate the original functions and their mass derivatives.
- The seven charged singlet pairs, five weak adjoints and two active color adjoints give 45 complex components. Use the leading degenerate messenger gas 90 t⁴[J_B(p²/t²)+J_F(p²/t²)]. In the main search 0≤x≤200, p/t exceeds 490 throughout 0.55≤t≤0.95. The small split has negligible effect there. The third color adjoint is independent of X. No determinant with a tachyonic mass is used.

At asymptotically high temperature the ideal gas contributes t²(h²x²+45p²)/8 up to constants. Its minimum tends to x={trace["asymptotic_x"]:.3f}, far beyond the cold barrier. That limit would cross a hidden Yang–Mills scale of {model["first_YM_GeV"]:.4g} GeV. It checks the multiplicities but cannot specify an initial condition for this compactification.

## Visible pressure from heavy messengers

Even when real messengers are absent, their threshold changes the coupling of the light plasma. In gauge order U(1), SU(2), SU(3), use S_i=8π²/g_i² and evolve the V150 10 TeV values at one loop with b_i=(6.6,1,−3). For fixed ultraviolet couplings, ∂S_i(T)/∂ln p=−n_i where n=(8.4,10,6). The inactive color adjoint contributes no derivative. Expand locally about the V150 mass and drop field-independent constants. The additional term is c t⁴ ln(p/b).

For adjoint dimensions d=(1,3,8), adjoint Casimirs C=(0,2,3) and matter indices R=(6.6,7,6), the order g² [supersymmetric gauge pressure](https://arxiv.org/pdf/hep-th/9510045#page=4) gives

    F₂/T⁴ = Σ d_i (C_i+3R_i) g_i² /64
    c₂ = Σ d_i (C_i+3R_i) n_i g_i⁴ /(512π²).

A positive c pulls X toward lighter messengers. Test the perturbative order by differentiating the gauge part of the ring free energy, with the [supersymmetric thermal masses](https://arxiv.org/pdf/hep-ph/9606438). For each MSSM chiral species j let d_j count complex components and C_ji denote its quadratic Casimirs, including 3Y²/5 for hypercharge.

    F₃/T⁴ = −[Σ d_i ((C_i+R_i) g_i²/2)^(3/2)
               + 2 Σ d_j (Σ C_ji g_i²/2)^(3/2)] /(12π)

At t=0.75, **c₂={response["leading"]:.6f}**. Adding just the electric modes gives {response["with_electric"]:.6f}. Including the gauge contribution to scalar screening gives **{response["with_gauge_rings"]:.6f}**. These are successive truncations. The sign change shows that the leading result is sensitive to screening. The expansion omits Yukawa contributions, higher orders, finite matching, and other background dependence of the plasma. The negative value is insufficient evidence to infer a reversed cosmological trajectory.

![Free energy slope for three pressure approximations at t=0.75](SUSY_V152_THERMAL_SELECTION_AUDIT.svg)

At this temperature the ideal gas has a local minimum near x=61. The order g² pressure removes it. Including gauge rings gives {roots(trace["roots_with_rings_at_075"])} in the same search interval. The plot shows the slope, so negative values drive x toward larger values in the absence of other forces.

## Where the local minimum disappears

Let U₀ contain the cold potential and the two gases. At fixed t the derivative of the added log is −ct⁴/(b/κ−x). Therefore U decreases throughout 0≤x≤200 if

    c > c_crit(t) = max [(b/κ−x) ∂U₀/∂x] / t⁴.

Refine the local peaks numerically, including the endpoints, and locate the two crossings with c₂. For fully populated singlets the leading-pressure model has **no stationary point in this interval between {low["T_GeV"]:.4g} and {high["T_GeV"]:.4g} GeV**. The low-temperature pair of extrema merges at x={low["x"]:.4g}, the upper pair at x={high["x"]:.4g}. The table lists stationary points on this ray. Following a changing minimum requires a separate dynamics calculation.

| t | Ideal gas x | With c₂ x | c_crit | c₂ |
| ---: | --- | --- | ---: | ---: |
{snapshots}

Search for a missing minimum over 0.55≤t≤0.95. A singlet weight of zero removes the A,B thermal population while keeping its cold determinant. The screening column switches on the extra scalar mass described above.

| Scale multiplying c₂ | Singlet weight | Screening | Interval in t with downhill slope throughout |
| ---: | ---: | ---: | --- |
{gaps}

## Messenger instability and population

The heavy log is never applied at p=0. There, estimate the sign of the lightest messenger scalar mass at tree level plus leading thermal screening. Run the active messengers down to T by adding n_i ln(p_ref/t) to the reference S_i, with p_ref evaluated at the cold minimum. Use

    m_light²/f ≈ −κ + [C_i(r) g_i²/2 + κ²/4] t².

The fundamental hypercharge factor is 3/5 for |Y|=1, and the two adjoints have Casimirs 2 and 3. For comparison retain only the vector contribution C_i(r)g_i²/4 in the gauge term. These high-temperature estimates assume thermal superpartners for the full coefficient. See [thermal gauge mediation](https://arxiv.org/abs/1012.3157) for the competing messenger phase.

| Field | Sign change t | T (GeV) | Vector-only gauge term t |
| --- | ---: | ---: | ---: |
{masses}

On cooling, hypercharge would become unstable first at this endpoint. The later entries are independent mass tests on the same unsolved background. The calculation does not continue the uncondensed gas through that instability or locate a final charge-breaking phase.

Use H=√(π²g★/90) T²/M_Pl with reduced M_Pl={model["reduced_planck_GeV"]:.5g} GeV and fixed g★={model["gstar"]:.0f} as a [radiation-era estimate](https://pdg.lbl.gov/2024/reviews/rpp2024-rev-bbang-cosmology.pdf). This illustrative count neglects changes in the number of light species. At p=0 and t=5, the proxy α_Y² T/H is {pop["hypercharge_proxy_over_H"]:.4g}. In the inner interval at t=0.75, p/t≥{pop["p_over_t_min"]:.4g} makes real equilibrium messengers exponentially rare.

For the light A,B fermion the magnitude of the derivative of its mass is y=h(1−hx/√(h²x²+4m²))/2. Use y⁴ T/(16π) as a dimensional scattering estimate. It tests one coupling and omits other channels and threshold effects.

| x at t=0.75 | Light mass/T | y | Scattering estimate/H |
| ---: | ---: | ---: | ---: |
{singlets}

### What if the singlets decouple?

Prescribe equilibrium up to t_d=0.80 and x_d, then conserve comoving occupations of either the light eigenstates or both sets. Assume constant entropy degrees and adiabatic eigenvectors. With s_i the current mass squared over T² and s_id its value at decoupling, the derivative of the energy at fixed occupations per degree is

    t² (∂m_i²/∂x) ∫ dy y² n_i(√(y²+s_id)) / [4π² √(y²+s_i)],

where m_i² is in units of f. This reproduces the equilibrium derivative at decoupling. At t=0.75 and leading pressure, look for zeros that change the derivative from negative to positive on x_d≤x≤200.

| x_d | Light states frozen, heavy in equilibrium | Both frozen | Smallest tested heavy width/H at decoupling |
| ---: | ---: | ---: | ---: |
{streams}

A conserved heavy population can oppose the tilt. Its persistence is suspect. The rigid vertex −h A ψ_X ψ_A permits decays to the massless goldstino and a lighter state. Rotate to mass eigenstates. For a real scalar and fermion the squared coupling is h² times their two A probabilities divided by two. For one helicity take the squared coupling times M(1−m_light²/M²)² divided by 16π for a scalar parent and 32π for an unpolarized fermion. The table gives the minimum of three vacuum partial widths over H, one for each heavy real scalar and one for the heavy fermion. They exceed H by many orders, though they may compete with faster field motion. Inverse decays, expansion, plasma corrections and energy deposited in daughter particles require kinetic equations.

## Is there enough time to leave the neighborhood?

For a homogeneous canonical X starting with 0≤x≤200 and nonnegative velocity, let u be cosmic time in units of 1/√f. The factor of two follows from the canonical field √2 Re X. Assume radiation cooling, constant entropy degrees, no noise and 0≤Γ_X≤γT.

    x'' + (3H+Γ_X) x'/√f = −U_x/2
    Δu = (0.70⁻²−0.80⁻²) / [2H(t=1)/√f]

On the fully populated c₂ branch, the smallest sampled −U_x in the rectangle 0.70≤t≤0.80 and 0≤x≤200 is {drift["mesh_minimum"]:.5g}. Two meshes agree within 0.1%. Assume a uniform acceleration floor a equal to 90% of half this value. With D=3H(0.80)/√f+0.80γ the comparison distance while still inside is at least a[Δu−(1−exp(−DΔu))/D]/D.

For γ=0.1, 1 and 10 the distances are {distances}. The first two would force exit past the cold barrier under these assumptions. The last comparison is inconclusive. This calculation uses a numerical floor, a stipulated friction bound and one choice of pressure. It predicts neither a destination after exit nor a capture probability.

## A colder result insensitive to the pressure sign

Restrict to t≤0.08, |c|≤0.2 and a constant A,B gas weight between zero and one, without the optional screening term. This is a sufficient test for an initially cold basin. The coefficient bound is an assumption. At low temperatures the relativistic MSSM approximation eventually fails, so the inequality applies to the specified potential and any continuation satisfying its bounds.

1. At fixed r=|X|/√f the smallest p is on the negative real ray. The V151 messenger term has derivative with respect to ln p at least 45κ²/(16π²) in the ball, from its convergent mass-splitting series and positive winding slope. This dominates the worst negative c t⁴. The messenger gas only increases with p.
2. On 0≤r≤1 the A,B squared masses are at least 2.2 by the row bounds on their matrices. For y=√s the absolute first and second derivatives of J are bounded by y K₁(y)/(4π²(1−exp(−y))) and K₀(y)/(8π²(1−exp(−y))). These follow by bounding the Bessel sums by geometric series. For each trace use Tr M²″=0.72 and ‖(M²)′‖²_F≤3.4. Divided differences of J′ obey the same bound as J″. Counting four traces costs less than {(int(cold["or_curvature_cost"]*1.e12)+1)/1.e12:.3g} in curvature. Including the heavy gas and log leaves curvature above {cold["curvature_floor"]:.5g}, with negative slope at zero and positive slope at one.
3. Use [V151 monotonicity](SUSY_V151_MESSENGER_ESCAPE_AUDIT.md) on {cold["intervals"]} intervals spanning 1≤r≤200. Compare to the cold minimum evaluated at the same T. The cold excess exceeds {int(cold["annulus_cold_floor"]*1.e7)/1.e7:.3g} f². The two chiral singlets can lower it by at most π²t⁴/12 in f² units. The messenger gas has p/t>{int(cold["min_messenger_over_T"])}. The log costs less than {(int(cold["log_drop_upper"]*1.e9)+1)/1.e9:.3g}. **The annulus stays above the inner minimum by more than {int(cold["annulus_margin"]*1.e6)/1.e6:.3g} f².** Numerical endpoint bounds use a small pad and do not enclose omitted operators.

### Thermal nucleation

Take a static canonical O(3) bounce in this projection, or an extension where the other fields cannot lower the inner bound. Assume every exterior point lies at most D f² below the thermal minimum. A lower center needs a canonical excursion of at least √(2f) × 199. The [three-dimensional action inequality](https://arxiv.org/pdf/1707.01099#page=3) gives

    S₃/T ≥ (4π/3)(√3/π)^(3/2) (√2 × 199)³ / (√D t).

To see the normalization, write J=∫ρ²‖Φ′‖² dρ and E=2∫‖Φ′‖² dρ/ρ for a radial bounce. Its energy loss E equals the potential drop at the center. Cauchy–Schwarz with weight ρ²+J/(Eρ) gives ‖ΔΦ‖²≤(π/√3) J^(2/3) E^(1/3). Dilation gives S₃=4πJ/3.

For **D=10 the conditional bound exceeds {int(cold["action_bounds"][0]["S3_over_T"]/1.e6)*1.e6:.3g}**. For D=1000 it exceeds {int(cold["action_bounds"][1]["S3_over_T"]/1.e5)*1.e5:.3g}. The exterior depth, the projection and the static bounce assumption matter. No all-field rate, prefactor, time-dependent bounce or gravity correction was computed.

## Decision

All eight gates remain open. The cold result protects an already occupied local minimum against this reduced thermal channel. It does not explain how the initial field was placed there. The hot result identifies a sensitive threshold in the plasma response. A useful next test is to determine the pressure derivative with the actual coupled gauge and Yukawa plasma, assess perturbative uncertainty against c_crit and evolve the singlet occupations with decays and inverse decays. Reheating, the spectator relic, hidden transitions, compact flux selection and radiative vacuum energy remain independent inputs or open problems.

Certificate SHA-256 core `{report["core_sha256"]}`.
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    report = build_report()
    if args.write:
        OUT_JSON.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n",encoding="utf-8",newline="\n")
        OUT_SVG.write_text(render_figure(report),encoding="utf-8",newline="\n")
        OUT_MD.write_text(render_markdown(report),encoding="utf-8",newline="\n")
    print(json.dumps({"version":report["version"],"core_sha256":report["core_sha256"],
                      "closed_gates":report["terminal_decision"]["closed_gates"]}))
