"""V153. Visible pressure, singlet kinetics and the late relic constraint."""

import argparse
import json
from pathlib import Path

import susy_v152_thermal_selection_audit as previous
import v153_cooling as histories
import v153_kinetics as kinetics
import v153_plasma as plasma
import v153_scalar_pairs as pairs


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V153_COUPLED_COOLING_AUDIT"
OUT_JSON = ROOT / (STEM+".json")
OUT_MD = ROOT / (STEM+".md")
PARENT_CORE = "02bdf3bb68478870a1645b4c52571c9a534fcc459eb538058fbcc4c8b206a67c"
common = previous.common


def inputs():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name)!=digest:
            raise ValueError("changed V152 artifact "+name)
    if (previous.render_markdown(parent)!=previous.OUT_MD.read_text(encoding="utf-8")
            or previous.render_figure(parent)!=previous.OUT_SVG.read_text(encoding="utf-8")):
        raise ValueError("changed V152 report or plot")
    _,data = previous.inputs()
    if (parent["terminal_decision"]["thermal_selection_established"]
            or data["top_stop"]["input_active_counts"]!=[7,5,2]):
        raise ValueError("wrong parent branch")
    return parent,data


def build_report():
    parent,data = inputs()
    m = previous.messenger.Bath(data)
    response = plasma.Response(m,data)
    hot = response.scan(previous.history.Plasma(m,data))
    result = histories.cooling(response,pairs.PairTable(m))
    paths = [Path(mod.__file__) for mod in (histories,kinetics,plasma,pairs)]+[Path(__file__)]
    paths += [ROOT/("test_"+p.name) for p in paths]
    report = previous.previous.previous.printable({
        "version":"V153","schema":"susy_v153_coupled_cooling_v1",
        "parent_core_sha256":PARENT_CORE,"inputs":parent["inputs"],
        "messenger_actions_and_yukawas":response.start,"messenger_GeV":response.mass,
        "pressure":hot,"cooling":result,"cold_minimum_x":m.landmarks["false_r"],
        "terminal_decision":{
            "screened_trajectory_reaches_cold_neighborhood":True,
            "hard_trajectory_exits_test_region":True,
            "stable_relic_with_stated_late_cap_excluded":True,
            "pressure_sign_resolved":False,"initial_population_derived":False,
            "complete_collision_operator":False,"thermal_selection_established":False,
            "reheat_limit_established":False,"full_lifetime_established":False,
            "radiatively_protected_vacuum_energy":False,"full_compact_vacuum_verified":False,
            "closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],
        "artifact_hashes":{p.name:common.file_sha(p) for p in paths},
    })
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    hot = report["pressure"]
    c = report["cooling"]
    tracks = c["tracks"]
    hard,screen = tracks["hard_pairs"],tracks["screened_pairs"]
    late = c["late"]
    response = hot["scale_variation"][1]
    ref = next(k for k in hot["temperatures"] if k["t"]==.75)
    scale = report["inputs"]["sqrt_f_GeV"]
    flow = "\n".join(
        f'| {s["scale"]:.4g} | {s["gauge"]:.6f} | {s["yukawa"]:.6f} | {s["hard"]:.6f} | '
        f'{s["electric"]:.6f} | {s["scalar"]:.6f} | {s["screened"]:.6f} |'
        for s in hot["scale_variation"])
    rates = "\n".join(
        f'| {s["x"]} | {s["cp"]} | {s["rate"]:.4g} | {s["fraction_of_contact"]:.4g} | '
        f'{s["rate_over_H"]:.4g} |' for s in c["pair_rates"] if s["x"] in (10,50,200))
    def last(s):
        q = s["final"]
        label = {"upper_exit":"exit at 200","inside":"inside","lower_exit":"lower exit"}[s["outcome"]]
        return (f'{s["peak_x"]:.4g} | {q["t"]:.6g} | {q["x"]:.5g} | '
                f'{q["total"]:.5g} | {label} |')
    runs = "\n".join(f'| {s["order"]} | {s["mode"]} | {last(s)}' for s in tracks.values())
    stress = "\n".join(
        f'| {s["order"]} | {s["start"]} | {s["x0"]} | {s["fraction"]} | {s["gamma"]} | '
        f'{s["pair_scale"]:g} | {last(s)}' for s in c["sensitivity"])
    sample = "\n".join(
        f'| {q["t"]:.2f} | {q["x"]:.6g} | {q["total"]:.5g} | {q["eq"]:.5g} |'
        for q in screen["samples"]+[screen["final"]])
    return f"""# V153. Cooling a populated supersymmetry-breaking sector

**The screened example returns close to the desired vacuum but leaves too many stable singlets under the specified late history.** The leading pressure calculation instead drives the field out of the tested region. Coupling the running to the top, bottom and tau Yukawas does not resolve the discrepancy. The theory still needs a mechanism for the fate of the singlets even if the pressure favors capture.

## What changed since V152?

Use the [V152 thermal model](SUSY_V152_THERMAL_SELECTION_AUDIT.md) with t=T/√f, x=−Re X/√f, p=b−κx and energies in f² units. Here √f={scale:.6g} GeV. Keep the V151 cold potential, the frozen wall, the same compact volume and the [V150 active messenger assignments](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md). No flux or mass is refitted.

1. Evolve the gauge and Yukawa response to a displacement of the messenger mass at fixed ultraviolet inputs.
2. Couple the homogeneous X equation to six populations with decays, inverse decays and a set of pair reactions.
3. Follow a common starting point down to T={.08*scale:.5g} GeV or the first exit from 0.002≤x≤200. Check the remaining number of particles separately from the field position.

## Plasma pressure with third-family Yukawas

At the reference messenger mass {report["messenger_GeV"]:.6g} GeV start from the V150 values of z=(8π²/g_i²,y_t,y_b,y_τ). Run the same two-loop gauge and one-loop Yukawa equations below this threshold. The derivative D=∂z/∂ln p solves D′=(∂β/∂z)D. At the moving threshold its initial value is the difference of the beta functions just above and below the active multiplets. The color spectator remains fixed. The first three entries are −n−ΔB g²/(16π²) with n=(8.4,10,6) and ΔB=diag(20.16,120,108). The last three vanish there. They become nonzero below the threshold.

Write c=∂(F/T⁴)/∂ln p. Use the local term c t⁴ ln(p/b) with c evaluated at the reference point. For the relativistic visible plasma retain the two-loop interaction free energy and separately the electric and scalar ring terms. The expressions follow [Kawasaki, Takahashi and Takesako, Eqs. 23, 26 and Appendix](https://arxiv.org/pdf/1211.4921) and the [supersymmetric screening masses](https://arxiv.org/pdf/hep-ph/9606438). The dependence on X here comes from the messenger threshold.

    F₂/T⁴ = Σ d_i(C_i+3R_i) g_i²/64 + 3(6y_t²+6y_b²+2y_τ²)/64
    F₃/T⁴ = −Σ d_i E_i^(3/2)/(12π) − Σ d_j S_j^(3/2)/(6π)
    E_i = (C_i+R_i)g_i²/2
    S_j = Σ C_ji g_i²/2 + Σ N_jk y_k²/4

The adjoint dimensions d_i, Casimirs C_i and matter indices R_i use V152 conventions. Each d_j counts complex scalars. N_jk counts Yukawa contractions per component. For example Q₃ has (1,1,0), U₃ has (2,0,0) and H_d has (0,3,1). The thermal pressure has the opposite sign to F. In the tables, **hard** uses F₂ and **screened** uses F₂+F₃.

At t=0.75 the running gives (y_t,y_b,y_τ)=({", ".join(f"{v:.5f}" for v in response["y"])}). The rows give contributions to c at renormalization scale μ.

| μ/T | Gauge | Yukawa | Hard | Electric | Scalar | Screened |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{flow}

As a check, rerun the equations with a finite threshold shift from the cold minimum to x=200. The two secant slopes at μ=T are {ref["hard_secant"]:.6f} and {ref["screened_secant"]:.6f}. The leading slope exceeds the [V152 threshold](SUSY_V152_THERMAL_SELECTION_AUDIT.md) {ref["c_crit"]:.5g} for a downhill equilibrium potential. The screened slope lies below it. The corresponding sampled threshold in the classical gas approximation used below is {c["mb_critical_sample_075"]:.5g}. Both comparisons agree on the ordering.

Scale variation is smaller than the change between perturbative orders. The pressure sign remains uncontrolled. Finite matching, higher thermal loops, corrections to kinetic terms, field dependence of other thresholds and the MSSM–hidden energy transfer are omitted.

## The kinetic calculation

Use the [V145 superpotential](SUSY_V145_RADIATIVE_WALL_AND_BREAKING_AUDIT.md) fX+hXA²/2+mAB, with h=0.6 and m/√f=2. All singlet masses below are in √f units. In each real scalar block use diagonal entries m²+h²x²±h and m², with off-diagonal −mhx. Drop ±h for the two fermions. Track the four real scalars and two Weyl fermions separately, assuming adiabatic mass eigenstates, Maxwell–Boltzmann momentum shapes at T and independent number densities. This replaces V152's prescribed occupations. X quanta and the rigid massless goldstino are assumed to be equilibrated reservoirs.

Let u be physical time in units of 1/√f, ℋ=H/√f, N=ln(T_start/T), q_i=n_i/T³ and z_i=M_i/t. For fixed g★=240, dN/du=ℋ and q_i^eq=d_i z_i² K₂(z_i)/(2π²). The Lorentz factor averaged over the classical distribution is L_i=K₁(z_i)/K₂(z_i). See the [decay and inverse decay relation](https://arxiv.org/pdf/2507.10664#page=39). The field equation is

    d²x/du² + (3ℋ+γt) dx/du =
        −[Z′(x) − c t⁴/(b/κ−x) + t³ Σ q_i L_i ∂M_i/∂x] / 2.

Z is the zero-temperature V151 potential along the ray. The one-half follows from the canonical √2 Re X. The last term differentiates each particle energy at fixed momentum. Its equilibrium limit agrees with the derivative of −t⁴ Σ q_i^eq. There is no second equilibrium singlet potential added to this force. Real messenger populations are exponentially suppressed throughout this chart. The extra damping γT is a sensitivity parameter.

**Conversions.** For every scalar–fermion pair take the heavier member i to decay to the lighter j plus a goldstino. With A probabilities P_i, the real-scalar coupling squared is h²P_iP_j/2. The two-helicity width in √f units is that coupling squared times M_i(1−M_j²/M_i²)²/(8π d_i), with d_i=1 or 2. Subtract the following current from dq_i/du and add it to dq_j/du.

    Γ_ij L_i [q_i − (q_i^eq/q_j^eq) q_j]

It vanishes at common fugacity. **Even instantaneous conversions cannot by themselves reduce Σ q_i.**

**Pairs.** For each of the four real scalar eigenstates include identical initial pairs into RR and II, where X=−x+(R+iI)/√2. The tree final particles are massless. The net source for dq_i/du is −t A_i(q_i²−(q_i^eq)²), A_i=T²⟨σv⟩. The identical incoming pair factor cancels against the loss of two particles. Use the [relativistic Maxwell–Boltzmann average](https://arxiv.org/pdf/1810.01428#page=33). With w=√s/T, β=√(1−4z_i²/w²) and the angular mean over the scattering angle,

    A_i = ∫[2z_i,∞] dw w² β K₁(w) Σ_final ⟨|𝓜|²⟩ / [128π z_i⁴ K₂(z_i)²].

Each final pair is identical. In units of √f the contact amplitude is h²P_i. Add both exchange terms g_ij²[(t_M−M_j²)⁻¹+(u_M−M_j²)⁻¹] for each internal state. The Mandelstam invariants t_M,u_M are in f units. The R vertex is −∂M²/∂x divided by √2 within each block. The I vertex between opposite blocks is the antisymmetric matrix with off-diagonal magnitude mh/√2. Rotate both to the mass basis. Independent checks recover the constant-amplitude answer and compare two integration orders.

### Why the light scalar rate falls quickly

For x large the light state has A amplitude m/(hx) at leading order. The contact amplitude is m²/x². The heavy exchange coupling has magnitude mh/√2 to leading order and its mass squared approaches h²x². The two propagators together give −m²/x² at fixed momenta. The leading terms cancel. In this channel the remaining amplitude scales as x⁻⁴ and the thermally averaged rate coefficient falls approximately as x⁻⁸ at fixed t.

| x at t=0.75 | Light scalar block | T²⟨σv⟩ | Fraction of contact-only result | n_eq⟨σv⟩/H |
| ---: | ---: | ---: | ---: | ---: |
{rates}

This cancellation applies to the displayed pairs. Mixed pairs, fermion annihilation, other scattering, thermal widths, Bose enhancement, Pauli blocking, possible coherence near degeneracy and energy feedback into the baths remain outside the calculation. The assumption of kinetic equilibrium itself can fail at large x.

## Does the field return?

Start at t=0.85, x=0.1, zero velocity, thermal singlet densities and γ=1. Integrate with the implicit Radau method. The independent BDF comparison tests the two central trajectories. The maximum x is the largest solver sample. The chart ends at x=200, beyond the cold saddle near x=173. An exit leaves the subsequent destination undetermined.

| Pressure | Treatment | Max x | Stop t | Stop x | Σ q | Status |
| --- | --- | ---: | ---: | ---: | ---: | --- |
{runs}

The pairs calculation includes conversions and the specified pair reactions. The decays control uses conversions alone. The equilibrium control resets every abundance to its instantaneous thermal value.

**The hard trajectory exits at T={hard["final"]["t"]*scale:.5g} GeV.** The screened trajectory moves out to x≈{screen["peak_x"]:.4g} and ends at **x={screen["final"]["x"]:.6g}**, close to the cold stationary point x={report["cold_minimum_x"]:.6g}. These two continuations start from the same conditions. The latter has a large population excess relative to chemical equilibrium by the time it reaches the cold neighborhood.

| t | x, screened pairs | Σ q | Σ q in equilibrium at this x |
| ---: | ---: | ---: | ---: |
{sample}

### How much do the starting conditions matter?

The fraction multiplies all six initial classical equilibrium densities. For the runs starting at t=0.80, x=10, use the displaced initial condition suggested by the V152 decoupling test. Some controls stop at t=0.55. The last two rows artificially multiply the four pair rates to test sensitivity to missing number-changing processes.

| Pressure | Start t | Start x | Fraction | γ | Pair multiplier | Max x | Stop t | Stop x | Σ q | Status |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
{stress}

At the displaced starting point a quarter population allows a return for both pressure choices. Starting earlier near x=0.1 with the same fraction still gives an exit on the hard branch. There the reactions can replenish the population before the field moves far. The displaced hard runs with fractions 0.40 and 0.41 also have different outcomes. These examples cannot fix a universal critical abundance or a temperature for reheating.

## The stable singlet constraint

The written superpotential and canonical kinetic terms are invariant under (A,B)→(−A,−B), all other fields even. In this truncation the lightest odd state is stable. The symmetry is accidental until the microscopic action is specified. Its cold tree mass is M={late["mass_GeV"]:.6g} GeV. A heavier odd state decaying into a lighter one preserves one odd particle. This allows a separate abundance test even when X returns.

At t=0.08 the screened pairs run has Y=n_odd/s={late["Y_at_stop"]:.5g} with s=2π²g★T³/45. The [observed dark matter energy per entropy](https://arxiv.org/pdf/1806.07396#page=83) is approximately 0.44 eV. Allowing the whole budget to these singlets requires Y≤{late["required_Y"]:.4g}. Simply conserving the population from this point would exceed that budget by a factor of {late["excess_if_conserved"]:.4g}.

**Can further annihilation fix this?** Test a specific late history inspired by [partial-wave unitarity](https://doi.org/10.1103/PhysRevLett.64.615). Assume a fixed cold mass, no entropy injection or odd-particle decay, radiation expansion, fixed g★ and kinetic equilibrium. For z=M/T≥z₀={late["z"]:.4f}, impose the deliberately generous effective s-wave envelope ⟨σv⟩≤16√(πz)/M² on the total population. It corresponds to averaging 16π/(M²v_rel) with a nonrelativistic relative Maxwell distribution. This is a stated cap for this test, with extra normalization allowance. It does not bound arbitrary long-range forces, additional partial waves or a different velocity distribution.

Drop inverse production to maximize depletion. Integration of d(1/Y)/dz≤s⟨σv⟩/(Hz) gives

    1/Y_final ≤ 1/Y₀ + [(2π²g★/45)/√(π²g★/90)] (M_Pl/M) 32√(π/z₀).

The assumed history leaves **Y_final ≥ {int(late["conditional_Y_floor"]*1.e14)/1.e14:.3g}**, at least **{int(late["conditional_excess"]/1.e5)*1.e5:.3g} times** the entire dark matter budget. A separate quadrature checks the integral. Holding g★ fixed to late times is a comparison model. The inequality is conditional on the rate and expansion assumptions. Earlier production, the actual late distribution, additional reactions and the survival of the parity in the compact theory are still undetermined.

## Decision

**Reject the populated, stable-odd-particle history with the stated late cap.** The compact theory has not been excluded. The cold return is a field trajectory in a reduced kinetic model. It does not transfer the V152 equilibrium tunneling bound to a nonthermal population or prove a lifetime. Neither pressure truncation determines the true hot history. All eight gates remain open.

The most direct next test is to identify the lowest allowed interaction odd in A or B using the actual wall and discrete charges. If a decay is allowed, compute its width and induced tadpoles and repeat the cold stability test. If the parity is exact, a viable alternative would need a quantitative production or dilution history, including the independent colored spectator relic.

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
