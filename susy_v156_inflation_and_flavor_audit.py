"""V156. Low-scale inflaton, direct gravitino decays and flavor breaking."""

import argparse
import json
from math import log10
from pathlib import Path

import susy_v155_cold_reheating_audit as previous
import v156_consistency as consistency
import v156_direct as direct
import v156_flavor as flavor
import v156_flavor_vacuum as local
import v156_inflation as inflation
import v156_resonance as resonance


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V156_INFLATION_AND_FLAVOR_AUDIT"
OUT_JSON = ROOT / (STEM+".json")
OUT_MD = ROOT / (STEM+".md")
OUT_SVG = ROOT / (STEM+".svg")
PARENT_CORE = "889c8b4731ae42ec7e10e0a4a09eefa4f1eeaadee8fffd3ea9b3260210782a4b"
common = previous.common


def inputs():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name)!=digest:
            raise ValueError("changed V155 artifact "+name)
    if (previous.render_markdown(parent)!=previous.OUT_MD.read_text(encoding="utf-8")
            or previous.render_figure(parent)!=previous.OUT_SVG.read_text(encoding="utf-8")):
        raise ValueError("changed V155 report or figure")
    v154,_,data = previous.inputs()
    if parent["reheating"]["reference"][1]["TR_GeV"]!=1000.:
        raise ValueError("wrong cold benchmark")
    return parent,v154,data


def build_report():
    parent,v154,data = inputs()
    bath = previous.thresholds.Bath(previous.thresholds.Spectrum(data))
    model,fit = inflation.fit(bath)
    target = fit["matching"]["pivot_efolds"]
    runs = [resonance.crossing_test(model,target,bins=n,start=u)
            for n,u in ((129,.05),(257,.05),(513,.05),(257,.04))]
    decay = direct.direct(data,v154,parent,bath)
    rate = decay["nominal_width_GeV"]
    for row in runs:
        row["width_times_return_time"] = rate*row["return_time_in_m_inverse"]/inflation.MASS
    vacuum = local.check(data,v154)
    check = consistency.compare(bath,data,v154,vacuum)
    if (min(row["crossings"][2]["linear_energy_ratio"] for row in runs)<10
            or check["original_shift_over_radiation"]<1.e4
            or not decay["projected"][1]["pair_branch"]<decay["max_branch"]<
            decay["projected"][3]["pair_branch"]):
        raise ArithmeticError("reassess V156 conclusions")
    paths = [Path(v.__file__) for v in (consistency,direct,flavor,local,inflation,resonance)]+[Path(__file__)]
    paths += [ROOT/("test_"+p.name) for p in paths]
    report = previous.previous.visible.printable({
        "version":"V156","schema":"susy_v156_inflation_and_flavor_v1",
        "parent_core_sha256":PARENT_CORE,"inflation":fit,"direct":decay,
        "linear_checks":runs,"flavor":flavor.dirac(data),"charges":flavor.charges(),
        "flavor_vacuum":vacuum,"consistency":check,
        "terminal_decision":{
            "pivot_fit_conditional":True,"linear_treatment_breaks_down":True,
            "two_body_example_under_V155_allowance":True,
            "dirac_mixing_reconstructed":True,"local_flavor_inertia_positive_mod_gauge":True,
            "homogeneous_reheating_validated":False,"complete_relic_solution":False,
            "full_gravitino_production":False,"realistic_flavor_established":False,
            "inflaton_couplings_derived":False,"microscopic_completion":False,
            "radiatively_protected_vacuum_energy":False,"full_compact_vacuum_verified":False,
            "closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],
        "artifact_hashes":{p.name:common.file_sha(p) for p in paths},
    })
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_figure(report):
    rows = report["linear_checks"][2]["crossings"]
    decay = report["direct"]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="495" viewBox="0 0 1080 495">',
           '<title>Checks of the proposed inflaton</title>',
           '<desc>A possible direct branching fraction fits the conditional budget. '
           'The linear fluctuation energy exceeds the background by the third crossing.</desc>',
           '<rect width="1080" height="495" fill="#f9faf8"/>',
           '<g font-family="Arial, sans-serif" fill="#193349">',
           '<text x="38" y="45" font-size="28" font-weight="bold">Two checks of the proposed inflaton</text>',
           '<text x="38" y="78" font-size="16">Both panels use logarithmic scales. The dashed lines mark the limits of the corresponding tests.</text>']
    def panel(left,title,subtitle,values,labels,lower,upper,threshold,ticks,fmt):
        def y(v):
            return 376-195*(log10(v)-lower)/(upper-lower)
        svg.extend([f'<text x="{left}" y="124" font-size="20" font-weight="bold">{title}</text>',
                    f'<text x="{left}" y="151" font-size="16">{subtitle}</text>'])
        a,b = left+82,left+460
        for value,tick in ticks:
            svg.extend([f'<path d="M{a} {y(value):.2f} H{b}" stroke="#d6e0e3"/>',
                        f'<text x="{a-10}" y="{y(value)+5:.1f}" text-anchor="end" font-size="15">{tick}</text>'])
        svg.append(f'<path d="M{a} {y(threshold):.2f} H{b}" stroke="#994221" stroke-width="2" stroke-dasharray="5 4"/>')
        for i,(v,label) in enumerate(zip(values,labels)):
            x = a+(i+.5)*(b-a)/3
            color = "#087965" if v<threshold else "#b4421e"
            label_y = y(v)+25 if 0<y(v)-y(threshold)<32 else y(v)-12
            svg.extend([f'<circle cx="{x}" cy="{y(v):.2f}" r="6" fill="{color}"/>',
                        f'<text x="{x}" y="{label_y:.2f}" text-anchor="middle" fill="{color}" font-size="16" font-weight="bold">{fmt(v)}</text>',
                        f'<text x="{x}" y="404" text-anchor="middle" font-size="16">{label}</text>'])
    panel(38,"Gravitino pair branching fraction","V155 allowance with zero contact term",
          [v["pair_branch"] for v in decay["projected"][1:4]],["c = 1","c = 5","c = 10"],
          -8,-5,decay["max_branch"],[(1.e-8,"10⁻⁸"),(1.e-7,"10⁻⁷"),(1.e-6,"10⁻⁶"),(1.e-5,"10⁻⁵")],
          lambda v:f"{v:.2g}")
    panel(558,"Linear energy relative to background","Only the selected momentum band",
          [v["linear_energy_ratio"] for v in rows],["1st pass","2nd pass","3rd pass"],
          -7,3,1.,[(1.e-7,"10⁻⁷"),(1.e-4,"10⁻⁴"),(1.,"1"),(1.e3,"10³")],
          lambda v:f"{v:.3g}")
    svg += ['<text x="38" y="462" font-size="16" fill="#485f70">The last point signals failure of the linear approximation. It is not a physical energy fraction.</text>',
            '</g></svg>']
    return "\n".join(svg)+"\n"


def render_markdown(report):
    inf = report["inflation"]
    p = inf["pivot"]
    decay = report["direct"]
    checks = report["linear_checks"]
    central = checks[2]
    case = decay["projected"][1]
    flavor_fit = report["flavor"]
    vac = report["flavor_vacuum"]
    original = vac["tests"][1]
    stress = report["consistency"]
    four,six = stress["neutral_pairs"]
    contacts = decay["contact_interval_at_one"]
    decay_rows = "\n".join(
        f'| {r["current"]:g} | {r["contact"]:.2g} | {r["pair_branch"]:.4g} | '
        f'{r["conditional_yield"]:.4g} | {100*r["conditional_total_fraction"]:.4g}% |'
        for r in decay["projected"])
    tests = "\n".join(
        f'| {r["bins"]} | {r["start_u"]} | '
        + " | ".join(f'{v["linear_energy_ratio"]:.5g}' for v in r["crossings"])+" |"
        for r in checks)
    return f"""# V156. Can an explicit inflaton realize the cold history?

**The candidate fails a consistency test before perturbative reheating can be assumed.** A tuned potential matches two primordial inputs. Its inflaton particles can have a sufficiently small partial width into gravitinos. By the third crossing of the potential minimum, the linear treatment of fluctuations has broken down. The [V155 cold history](SUSY_V155_COLD_REHEATING_AUDIT.md) remains a conditional benchmark.

A separate flavor construction fits the neutrino mixing inputs and passes a local curvature test. Its uncompensated energy shift disrupts that same history. A stronger selection rule suppresses the tested linear sources. A second allowed superpotential interaction and a kinetic correction put independent limits on this repair.

![Inflaton decay and fluctuation checks](SUSY_V156_INFLATION_AND_FLAVOR_AUDIT.svg)

## A low-scale inflation trial

Keep V155's H₀=10⁻⁴ GeV, inflaton mass m=10⁶ GeV and nominal radiation temperature 1 TeV. For a trial match use V155's pressureless expansion through a 5 GeV bath, followed by entropy conservation with today's photon temperature 2.7255 K and effective entropy count 3.91. Let F be the reduced Planck mass. Matching k=0.05 Mpc⁻¹ to the horizon gives

    N_* = ln(H₀/k) − {inf["matching"]["post_inflation_efolds"]:.6f} − {inf["matching"]["post_bath_efolds"]:.6f} = {inf["matching"]["pivot_efolds"]:.5f}.

This number must be recomputed if the expansion history changes. The simple potential V₀(1−exp(−φ/μ))² with V₀=3F²H₀² and μ=√(2V₀)/m gives A_s≈m² N_*²/(24π²F²)={inf["simple_plateau_As"]:.4g} at leading slow-roll order. It misses the intended amplitude.

Use a single canonical field with a near-inflection point. Define v=8√(2V₀)/m={inf["minimum_GeV"]:.6g} GeV, u=φ/v and

    V(φ) = V₀ W(u)²
    W = 1 − [αφ + βφ³/3]/(2F²) − C u⁸,     C chosen so W(1)=0.

The local mass at v is {inf["mass_GeV"]:.8g} GeV. The real field is assigned pseudoscalar interactions below. The potential need not have a reflection symmetry. This is a four-dimensional effective trial. The wall supergravity has not been shown to generate or protect it.

Fit α={inf["alpha_GeV"]:.8g} GeV and β={inf["beta_inverse_GeV"]:.8g} GeV⁻¹ to the [Planck 2018 reference values](https://arxiv.org/pdf/1807.06209#page=15) ln(10¹⁰ A_s)=3.044 and n_s=0.9649. These are calibration targets. This fit uses neither a likelihood nor a full primordial spectrum.

- Start at φ=−9 GeV with the slow-roll velocity. Integrate dφ/dN=w, dw/dN=(3−ε)(−F²V′/V−w), ε=w²/(2F²) to ε=1. The solution gives {p["total_efolds"]:.3f} e-folds and reaches the pivot at φ={p["phi_star_GeV"]:.6g} GeV. The classical displacement per Hubble time there exceeds H/(2π) by a factor {p["classical_to_quantum"]:.4g}.
- Evolve the [canonical scalar modes](https://arxiv.org/pdf/0710.2540#page=14) at log-wavenumber offsets −0.08, 0 and +0.08. For z=a w, the mode equation is v_k″+(k²−z″/z)v_k=0 in conformal time. Use the positive-frequency de Sitter initial data five e-folds before each crossing and evaluate seven e-folds after. A repeat starts at φ=−11 GeV, increases both mode intervals by one e-fold and halves the wavenumber spacing.
- The central calculation gives A_s={p["As"]:.7g}, n_s={p["ns"]:.7g}, local running {p["running"]:.5g} and leading tensor ratio {p["tensor_ratio_leading"]:.4g}. The refined amplitude differs by {abs(inf["refined"]["As"]/p["As"]-1):.3g} fractionally. The fit depends on a slope V′(0)={inf["slope_GeV3"]:.6g} GeV³. An unsuppressed 0.21 GeV mass correction would contribute about {inf["unprotected_mass_ratio"]:.3g} to F²V″/V. No protection against that correction was derived.

## Why the homogeneous continuation breaks down

The potential has a region of negative curvature. As in studies of [hilltop preheating](https://arxiv.org/abs/1503.06075) and [self-resonance](https://arxiv.org/abs/1808.00835), modes can grow even without a direct decay vertex. Follow the actual expanding background from u=0.05 using the velocity of the inflationary solution. Set the scale factor to one there. Evolve a finite band with k/m between 0.002 and 0.012. The largest initial |V″|/k² is {central["initial_mass_over_k_min_squared"]:.4g}. All of these modes begin well inside the horizon.

For the flat-slice field perturbation Q_k use the single-field linear equation

    Q̈_k + 3H Q̇_k + [k²/a² + V″ − (1/(F² a³)) d(a³ φ̇²/H)/dt] Q_k = 0.

Set √(2k) Q_k=1 and Q̇_k=(−ik−H)Q_k at the start. Evaluate only at crossings of the minimum, where the mass squared is positive. Integrate the kinetic, gradient and mass energies of this band and subtract the instantaneous adiabatic vacuum contribution for the same band. The table reports the linear estimate divided by the homogeneous energy. It tests whether neglecting the effect of the waves on the background is self-consistent.

| Momentum samples | Starting u | First crossing | Second crossing | Third crossing |
| ---: | ---: | ---: | ---: | ---: |
{tests}

The central trajectory loses only {central["crossings"][2]["loss_over_V0"]:.4g} of V₀ to expansion by the third crossing. The numerical check compares the energy difference against the integrated Hubble friction. A separate test omits the metric term and finds the same breakdown.

**A ratio above one is inconsistent with neglecting backreaction.** The value near {central["crossings"][2]["linear_energy_ratio"]:.3g} is not an actual energy fraction. From the first to third crossing the expansion is {central["expansion_since_first"]:.4g} e-folds and Γ_target Δt={central["width_times_return_time"]:.4g}. The nominal perturbative decay is far too slow to regulate this linear instability. A nonlinear evolution could still lead to matter-like expansion after fragmentation. Neither the subsequent equation of state nor the abundance of decay products follows from this calculation.

## Direct decay of a particle near the minimum

Define a=φ−v and X=X₀+(s+ip)/√2 in this section. Take a derivative coupling to the scalar current of X and a hypercharge interaction in the projected Lagrangian,

    L_int = (c/Λ) ∂_μ a (−i X* ↔∂^μ X) + a B_μν B̃^μν/(4Λ).

The visible width for an unmixed field is [m³/(64πΛ²)](https://arxiv.org/pdf/1606.08474#page=23). Set it equal to H_rad(1 TeV)={decay["nominal_width_GeV"]:.6g} GeV once. This fixes Λ={decay["visible_scale_GeV"]:.6g} GeV by construction. The two interactions and their relative coefficient c are new effective inputs. The gauge interaction is used for perturbative decay only. Coherent gauge production and other supermultiplet channels are omitted.

The kinetic matrix has unit diagonal and off-diagonal ε_K=√2 c X₀/Λ. Use the [V154](SUSY_V154_HIGGS_PORTAL_AUDIT.md) odd X curvature m_p² and [V150](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) cold expectation X₀. Solve diag(m²,m_p²) r = m_l² K r with rᵀ K r=1. For the light mode, r_p/r_a=ε_K m_l²/(m_p²−m_l²). In the single-breaking-field, high-energy goldstino approximation take the [p coupling to two goldstinos](https://arxiv.org/pdf/hep-ph/0309200#page=64) to have magnitude m_p²/(√2 f). Allow an independent real on-shell amplitude d in units of m_l²/(√2 f). Then

    Γ_visible = r_a² m_l³/(64πΛ²)
    Γ_pair = m_l⁵ |r_p m_p²/m_l² + d r_a|²/(32π f²).

For c=1 and d=0 the kinetic mixing is {case["kinetic_mixing"]:.5g}, r_p={case["p_component"]:.5g} and Γ_pair={case["goldstino_width_GeV"]:.5g} GeV. The ratio of the two-gravitino partial width to the sum of these two widths is {case["pair_branch"]:.5g}. It lies below V155's allowance of {decay["max_branch"]:.5g}. No complete supergravity branching fraction has been computed.

The last two columns below are conditional translations using the V155 inflaton number per entropy. They include the V155 plasma calculation and X oscillator upper estimate in the total. They omit any additional production during fragmentation or coherent forcing of X by the new interaction.

| c | d | Pair branching fraction | Direct Y | Total budget fraction |
| ---: | ---: | ---: | ---: | ---: |
{decay_rows}

With d=0, the conditional allowance requires |c| below about {decay["max_current_zero_contact"]:.4g}. At c=1 the corresponding contact interval is approximately [{contacts[0]:.4g}, {contacts[1]:.4g}]. Neither setting d to zero nor choosing c=1 has been justified by compactification.

## Flavor breaking with a second selection rule

The [V155 wall](SUSY_V155_COLD_REHEATING_AUDIT.md) assigns lepton-doublet charges (1,−1,0) under U(1)_F, opposite charges to the right-handed conjugate fields, and charges +1,−1 to A,B. VEVs of the charge-two S fields leave a sign that forbids τ mixing with e and μ. To break it, take M equal to the heavy V150 scale and normalize both S expectations to M. The new fields are singlets of the old gauge factors.

| New field | F charge | Scalar normal weight | Auxiliary sign |
| --- | ---: | ---: | --- |
| C₊, C₋ | +1, −1 | 0 | odd |
| D_c | 0 | 2 | even |
| J | −2 | 2 | even |
| K | 2 | 0 | even |
| Z₊, Z₋ | +1, −1 | 2 | even |
| O | 0 | 0 | even |

Assign the three light right-handed neutrino conjugates the odd auxiliary sign. Introduce an odd coefficient η={flavor_fit["eta"]:.3g} as a spurion and assume lepton number conservation in the mass terms. This is a choice of Dirac neutrinos. The ordinary perturbative gauge and normal traces of the added fields cancel. The auxiliary rule has not been realized as an anomaly-free discrete gauge theory.

Use u_F={flavor_fit["breaking_GeV"]:.3g} GeV and add the following superpotential terms with unit dimensionless coefficients. P and N_wall are the original weight ±2 wall fields. The neutralizing mass factors are frozen in the local test.

    D_c (C₊ C₋ − u_F²) + J (C₊² − (u_F²/M) S₊)
    + P (S₋/M)² K²/2 + N_wall Z₊ Z₋ + P O²/2.

At η=0 the equal C VEVs break the gauge sign but preserve its product with the auxiliary sign. This product forbids linear A,B sources. The alignment coefficient u_F²/M={vac["alignment_coefficient_GeV"]:.4g} GeV and the small value of η are imposed. The breaking hierarchy has not been generated dynamically.

### Neutrino check

Use a diagonal charged-lepton basis. Calibrate the light Dirac matrix to [NuFIT 6.0, normal ordering, IC19 without SK atmospheric data](https://arxiv.org/pdf/2410.05380#page=8). Take m₁=0.001 eV, Δm²₂₁=7.49×10⁻⁵ eV² and Δm²₃₁=2.534×10⁻³ eV². Use sin²(θ₁₂,θ₁₃,θ₂₃)=(0.307,0.02195,0.561) and δ=177°. With two-component fields the target Yukawa matrix is U_PMNS* diag(m_i)/v_u.

For the original gauge tensor L_i H_u N_j^c use η for charge difference zero, η S_∓/M for ±2 and C_∓/M for ±1. The JSON records all nine complex coefficients. Their largest magnitudes for η and C insertions are {flavor_fit["even_max_coefficient"]:.5g} and {flavor_fit["odd_max_coefficient"]:.5g}. Reconstructing the matrix and diagonalizing it recovers the three angles, δ={flavor_fit["delta_recovered_degrees"]:.5g}° and a mass sum of {flavor_fit["sum_eV"]:.5g} eV. This demonstrates representability of the inputs. It has no predictive power for those parameters. The charged-lepton mass fit, sterile-state history and flavor-changing processes are untested.

### Local curvature and energy

Allow the three operators η M C₊ B, η C₋ X A and η P C₋ A. Without η suppression the first alone gives a formal A translation of {vac["unsuppressed_translation_GeV"]:.4g} GeV. Retain the V155 drivers, its dressed X A² coupling and the other singlet terms. Solve for S₊, S₋, D, C₊, C₋, D_c, J, X, A and B with canonical rigid F squares, a U(1)_F D square at coupling 0.3, no Fayet–Iliopoulos term and local quadratic X curvatures from V154. The spectator masses are evaluated at nonzero wall VEVs. No constants are readjusted.

The 20-real-field block has **19 positive directions, one gauge zero and no negative directions**. The sign count holds when each of the three source coefficients is rescaled by the same factor of 0, −1 or 10. At the central point A={original["A_GeV"]:.5g} GeV, B={original["B_GeV"]:.5g} GeV. The first positive mass is {original["smallest_positive_GeV"]:.5g} GeV. The solver checks the U(1)_F null vector. Independent complex-field differentiation tests both curvature blocks.

**The local minimum is energetically incompatible with the unchanged cold history.** Its potential rises by {original["vacuum_change_GeV4"]:.5g} GeV⁴ relative to the zero-source point. This is {stress["original_shift_over_radiation"]:.4g} times the radiation energy density at 1 TeV. In the unmodified reference history the total background energy drops through this value at a bath temperature near {stress["reference_equality_T_GeV"]:.5g} GeV. Treat this as a breakdown diagnostic. The original history cannot be used beyond that point without a new energy calculation.

### Stronger analytic control

As a separate stress test assign formal mod-four charges −1 to C and η, +1 to the light neutrino conjugates, +2 to D_c,J and −2 to ρ=(u_F/M)². The existing charge-two S fields are neutral under this rule. The two breaking constraints then use ρM² and ρM. Both neutrino dressings remain allowed. In an analytic superpotential with only these charged insertions, a unit-F source requires an odd number of C fields. A single η C factor has residue two. The leading allowed η C ρ or η C³ terms suppress the three sources by an additional {stress["spurions"]["rho"]:.5g}.

The resulting B source is {stress["spurions"]["holomorphic_t_B_GeV2"]:.5g} GeV². Repeating the solve gives an energy change of {stress["holomorphic"]["vacuum_change_GeV4"]:.5g} GeV⁴. This suppression applies to those three sources and assumes no inverse powers from integrating out fields.

### An allowed coupling to X

Consider g X C₊ C₋ with X neutral under the extra rule. For a formal Z_(2n) symmetry the product C₊ C₋ has charge −2. If ρ is the only charged coefficient at η=0, its lowest allowed power here is n−1. Set g=ρ^(n−1) with unit prefactor. Both the original alignment constraints and neutrino dressings remain allowed at orders four and six. This tests one independent operator at a time.

For the branch with A=B=0 write s=C₊ C₋. At real g the two relevant F squares satisfy

    |s−u_F²|² + |f+g s|² = (1+g²)|s−s₀|² + (f+g u_F²)²/(1+g²)
    s₀ = (u_F²−g f)/(1+g²).

D_c=−g X cancels the corresponding C derivatives. With X at the old local minimum, the remaining alignment constraints and gauge D term can relax. The ten-field solver reproduces s₀ and the energy shift on this branch for both signs of g. The local curvature count remains unchanged.

| Extra rule | Unit positive coupling | Relaxed energy shift in GeV⁴ | Shift divided by radiation at 1 TeV |
| --- | --- | ---: | ---: |
| Z₄ | ρ | {four["relaxed"]["vacuum_change_GeV4"]:.5g} | {four["change_over_radiation"]:.4g} |
| Z₆ | ρ² | {six["relaxed"]["vacuum_change_GeV4"]:.5g} | {six["change_over_radiation"]:.4g} |

The fourfold rule still allows a shift large enough to disrupt the reference history. The sixfold rule suppresses this particular interaction below that threshold. Neither rule has been established microscopically. Other operators, including a constant correction to f proportional to M²ρⁿ, have independent coefficients.

### Kähler corrections that survive both rules

- X† B C₊ η†/M is allowed in the Kähler potential. Inserting the X auxiliary gives a B source of order {stress["mixed_t_B_GeV2"]:.4g} GeV². Scaling all three operators to that order gives the separate energy check {stress["mixed_stress"]["vacuum_change_GeV4"]:.4g} GeV⁴.
- The neutral term d_K |X|² (|C₊|²+|C₋|²)/M² is also allowed. With d_K=1 the frozen inverse X metric alone changes the F energy by {stress["diagonal_metric_change_GeV4"]:.5g} GeV⁴. Without compensation, keeping this contribution below the radiation density at 1 TeV would require |d_K| of order {stress["coefficient_for_radiation_equality"]:.4g} or smaller. Matching the observed vacuum energy would impose a far stronger constraint.

## Decision

The direct decay and flavor calculations provide conditional examples. **Do not promote the homogeneous reheating history or the uncorrected flavor vacuum to a completed solution.** The next dynamical test is nonlinear evolution of the inflaton fluctuations with an energy-conserving source for the radiation bath. The separate vacuum test is to derive the allowed mixed Kähler coefficient and its energy compensation from the same wall action. The full thermal, flavor, gravity and compactification checks remain open. No gate closes.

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
        OUT_SVG.write_text(render_figure(report),encoding="utf-8",newline="\n")
    print(json.dumps({"version":report["version"],"core_sha256":report["core_sha256"],
                      "closed_gates":report["terminal_decision"]["closed_gates"]}))
