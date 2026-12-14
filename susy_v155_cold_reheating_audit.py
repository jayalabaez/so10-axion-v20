"""V155. Threshold production during reheating and a flavor wall alternative."""

import argparse
import json
from math import log, log10
from pathlib import Path

import susy_v154_higgs_portal_audit as previous
import v155_associated as associated
import v155_cold_start as cold
import v155_flavor_wall as flavor
import v155_reheating as heating
import v155_thresholds as thresholds


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V155_COLD_REHEATING_AUDIT"
OUT_JSON = ROOT / (STEM+".json")
OUT_MD = ROOT / (STEM+".md")
OUT_SVG = ROOT / (STEM+".svg")
PARENT_CORE = "b0a714e4b7491146d7f630509c285b9edb0bb06f99792283bb355f468e433657"
common = previous.common


def inputs():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name)!=digest:
            raise ValueError("changed V154 artifact "+name)
    if previous.render_markdown(parent)!=previous.OUT_MD.read_text(encoding="utf-8"):
        raise ValueError("changed V154 report")
    earlier,data = previous.inputs()
    if not parent["terminal_decision"]["thermal_stable_gravitino_excess"]:
        raise ValueError("missing V154 thermal constraint")
    return parent,earlier,data


def build_report():
    parent,earlier,data = inputs()
    spec = thresholds.Spectrum(data)
    production = heating.Production(thresholds.Bath(spec))
    result = cold.scan(parent,production)
    wall = flavor.alternative(previous.Bath(data),earlier,data)
    if (result["reference"][1]["fraction"]>=.02 or result["reference"][-1]["fraction"]<=1
            or not result["instant_crossing_GeV"]<result["finite_crossing_GeV"]
            or not wall["benchmarks"][1]["late"]["passes"]):
        raise ValueError("recheck V155 benchmarks")
    paths = [Path(v.__file__) for v in (associated,cold,flavor,heating,thresholds)]+[Path(__file__)]
    paths += [ROOT/("test_"+p.name) for p in paths]
    report = previous.visible.printable({
        "version":"V155","schema":"susy_v155_cold_reheating_v1",
        "parent_core_sha256":PARENT_CORE,
        "spectrum":dict(masses_GeV=spec.mass,degrees=spec.dof.tolist(),decay_weights_GeV=spec.width,
                        f_GeV2=spec.f,g2=spec.g2,gravitino_GeV=parent["goldstino"]["mass_GeV"]),
        "reheating":result,"wall_alternative":wall,
        "terminal_decision":{
            "cold_partial_budget_example":True,"flavor_sign_forbids_linear_sources":True,
            "local_flavor_traces_cancel":True,
            "full_gravitino_production":False,"inflaton_couplings_derived":False,
            "reheat_limit_established":False,"thermal_selection_established":False,
            "realistic_flavor_established":False,"microscopic_completion":False,
            "complete_relic_solution":False,"pressure_sign_resolved":False,
            "full_lifetime_established":False,"radiatively_protected_vacuum_energy":False,
            "full_compact_vacuum_verified":False,"closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],
        "artifact_hashes":{p.name:common.file_sha(p) for p in paths},
    })
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_figure(report):
    r = report["reheating"]
    def x(t):
        return 100+795*log(t/500)/log(20)
    def y(f):
        return 177-105*log10(f)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="620" viewBox="0 0 1040 620">',
           '<title>Gravitino production as reheating temperature increases</title>',
           '<desc>Both partial yields are below budget at one TeV and above at five TeV.</desc>',
           '<rect width="1040" height="620" fill="#f8faf9"/>',
           '<g font-family="Arial, sans-serif" fill="#142c3e">',
           '<text x="38" y="46" font-size="29" font-weight="bold">How much of the dark matter budget is used?</text>',
           '<text x="38" y="79" font-size="17">Gravitinos from the included plasma channels and late slepton decays</text>',
           '<path d="M100 177 H895 V104 H100Z" fill="#f7eae2"/>',
           '<text x="116" y="133" font-size="16" fill="#8e4c25">Above the full budget</text>']
    for f in (.001,.01,.1,1.,5.):
        q = y(f)
        color = "#97451f" if f==1 else "#c7d6dc"
        svg += [f'<path d="M100 {q:.2f} H895" stroke="{color}"/>',
                f'<text x="85" y="{q+5:.2f}" font-size="15" text-anchor="end">{100*f:g}%</text>']
    for row in r["reference"]:
        t = row["TR_GeV"]
        svg.append(f'<text x="{x(t):.2f}" y="519" font-size="16" text-anchor="middle">{t/1000:g}</text>')
    for fld,cross,name,col,ly in (("instant_fraction","instant_crossing_GeV","Instantaneous","#5d58ab",230),
                                  ("fraction","finite_crossing_GeV","Gradual","#047660",266)):
        points = [(x(row["TR_GeV"]),y(row[fld])) for row in r["reference"]]
        path = " ".join(f"{a:.2f},{b:.2f}" for a,b in sorted(points+[(x(r[cross]),y(1))]))
        svg.append(f'<polyline points="{path}" stroke="{col}" stroke-width="3" fill="none"/>')
        for a,b in points:
            svg.append(f'<circle cx="{a:.2f}" cy="{b:.2f}" r="5.5" fill="{col}" stroke="#fff" stroke-width="1.5"/>')
        svg += [f'<path d="M700 {ly} h33" stroke="{col}" stroke-width="3"/>',
                f'<text x="745" y="{ly+6}" font-weight="bold" font-size="17" fill="{col}">{name}</text>']
    svg += ['<text x="498" y="554" font-size="18" text-anchor="middle">Nominal reheating temperature (TeV)</text>',
            '<text x="38" y="594" font-size="15" fill="#40596b">V155    ·    Logarithmic axes. Lines guide the eye. Direct inflaton decays and other uncomputed sources are excluded.</text>',
            '</g></svg>']
    return "\n".join(svg)+"\n"


def render_markdown(report):
    r = report["reheating"]
    wall = report["wall_alternative"]
    base = r["reference"][1]
    osc = base["oscillator"]
    slepton = base["nlsp"]
    spec = report["spectrum"]
    curves = "\n".join(
        f'| {v["TR_GeV"]/1000:g} | {v["peak_T_GeV"]/1000:.3g} | {v["decay_total"]:.4g} | '
        f'{v["scatter_total"]:.4g} | {v["nlsp"]["late_yield"]:.4g} | '
        f'{100*v["fraction"]:.3g}% | {100*v["instant_fraction"]:.3g}% |'
        for v in r["reference"])
    wall_rows = "\n".join(
        f'| {v["c"]:.0f} | {v["scale_GeV"]:.4g} | {v["late"]["lifetime_light_s"]:.4g} | '
        f'{v["late"]["peak_energy_ratio_upper"]:.4g} | {v["late"]["residual_budget_ratio_upper"]:.4g} |'
        for v in wall["benchmarks"])
    return f"""# V155. Gravitino production during cold reheating

**A cold start leaves room in the gravitino budget under explicit assumptions.** At a nominal reheating temperature of 1 TeV the included channels produce {base["total"]:.4g} gravitinos per unit entropy, or **{100*base["fraction"]:.3g}%** of the full dark matter allowance. The direct inflaton branching fraction to gravitino pairs would have to stay near or below {base["pair_branch_room"]:.3g} in this example. Its value has not been derived.

The second result is independent. A proposed flavor gauge symmetry allows singlet decay while forbidding the dangerous linear sources in [V154](SUSY_V154_HIGGS_PORTAL_AUDIT.md). Its exact sign imposes a lepton texture that still needs a realistic completion.

## From the hot obstruction to a cold initial condition

[V154](SUSY_V154_HIGGS_PORTAL_AUDIT.md) excluded a stable, relativistically decoupled and undiluted thermal gravitino population. Here take zero initial gravitinos and no pre-existing singlet condensate apart from the X displacement estimated below. Use the [V150 top and stop point](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) and the same single breaking scale f={spec["f_GeV2"]:.5g} GeV². A stable gravitino of mass {spec["gravitino_GeV"]:.5g} GeV can account for at most Y=n/s={r["yield_budget"]:.5g} if it saturates the [observed energy per entropy](https://arxiv.org/pdf/1806.07396#page=83). A nonzero axion fraction would reduce this allowance.

![Computed yields under gradual and instantaneous reheating](SUSY_V155_COLD_REHEATING_AUDIT.svg)

The three yield columns refer to the gradual history. The final two columns give the combined fraction for each history separately.

| Nominal T_R (TeV) | Peak T (TeV) | Decays | Associated scattering | Late sleptons | Gradual | Instantaneous |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{curves}

The calculated sum crosses the allowance at **{r["finite_crossing_GeV"]/1000:.3g} TeV** for gradual reheating and **{r["instant_crossing_GeV"]/1000:.3g} TeV** for instantaneous reheating. These are diagnostics for a subset of processes. Entropy production can dilute particles made during the early high-temperature interval. This competes with the larger maximum temperature, as in [Garcia et al.](https://arxiv.org/abs/1709.01549). At 1 TeV changing the initial Hubble rate from 10⁻⁶ to 10⁻³ GeV shifts the peak from {r["start_controls"][0]["run"]["peak_T_GeV"]/1000:.3g} to {r["start_controls"][1]["run"]["peak_T_GeV"]/1000:.3g} TeV and changes the displayed yield by less than 0.01%.

### Thermal bath and expansion

Model the post-inflationary energy as a pressureless component of mass {r["inflaton_mass_GeV"]:.3g} GeV and initial Hubble rate {r["h_initial_GeV"]:.3g} GeV. These are chosen parameters. Define Γ_φ=H_rad(T_R), start at a=1 with ρ_R=0 and assume rapid conversion of decay products into a thermal bath. Use the reduced Planck mass F_P. Evolve

    dρ_φ/dt = −(3H+Γ_φ)ρ_φ
    dρ_R/dt = −3H(ρ_R+P_R)+Γ_φ ρ_φ
    H² = (ρ_R+ρ_φ)/(3 F_P²).

At Γ_φ Δt=40 the remaining comoving parent fraction is exp(−40). Join to constant comoving entropy and integrate to 5 GeV. The instantaneous control starts directly in radiation at T_R. For reaction density γ the yield contribution is ∫a³ γ d ln a / (H S_final), where S_final is the final comoving entropy. The calculation tracks changes in both energy density and entropy.

The ideal gas includes 86.25 effective light Standard Model degrees, smooth vacuum-mass thresholds for W, Z, the Higgs and top, 90 sfermion degrees, four heavy Higgs components, 24 gaugino and eight higgsino degrees. At high T this gives 228.75. The calculated effective entropy count at 1 TeV is {r["thermodynamics"][1]["g_s"]:.3f}. Each degree contributes z² Σ σ_j K₂(jz)/(2π² j²) to P/T⁴, z=M/T. The trace (ρ−3P)/T⁴ is z³ Σ σ_j K₁(jz)/(2π² j). The signs are positive for bosons and alternate starting positive for fermions.

Use unbroken-group masses at the 10 TeV pivot for superpartners. The scalar heavy doublet has M_A²=b(tan β+cot β). Light Standard Model thresholds are approximate, particularly during electroweak symmetry restoration. Thermal self-energies, interaction corrections to the equation of state, hidden sector heating and delayed thermalization are omitted.

### Production and late decays

For a parent with d degrees and rest width Γ, use γ/T⁴=d(Γ/T) z² Σ σ_j K₁(jz)/(2π² j). The vacuum [goldstino coupling](https://arxiv.org/pdf/hep-ph/9709356#page=82) gives Γ=M⁵/(16π f²) times the fourth power of 1−m_daughter²/M². Include heavy Higgs decay to the higgsinos and project the higgsinos onto the one light scalar doublet with half the full weight. Ignore final-state statistical factors. Switching to one Boltzmann term, fixed g★=240 and the V154 parent list reproduces the earlier decay calculation. Replacing f by √3 F_P m₃/₂ as a normalization stress test rescales the direct production rates by {r["alternate_rate_factor"]:.4g} and moves the gradual crossing to {r["rescaled_crossing_GeV"]/1000:.3g} TeV with the late slepton addition held fixed. The continuous vacuum-energy prescription does not guarantee that replacement.

For associated production use two massless initial particles and massive final superpartners. Include gauge boson pairs and fermion–antifermion pairs producing a gaugino and a gravitino, plus gauge boson–fermion collisions producing a sfermion and a gravitino. Integrate the goldstino limit of [Klasen and Pignol, Eqs. 1, 3, 5 and 7](https://arxiv.org/pdf/hep-ph/0610160#page=4) with 3 F_P² m₃/₂² replaced by f². Use the same group traces for the unbroken electroweak analogues with GUT-normalized hypercharge. For (gauge,gauge), (fermion,antifermion) and (fermion,gauge), the multiplicities after spin and color sums are 2d_A C_A, 2d_R C_R and 4d_R C_R per applicable term. Here d_R includes spectator multiplicities and each matter entry is one chiral representation. The first factor includes identical incoming particles. Abelian gauge self-interactions vanish.

For Boltzmann initial distributions use γ/T⁴ = T² ∫ w⁴ K₁(w) σ(T²w²) dw/(16π⁴), with multiplicities included once and w=√s/T starting at the final mass divided by T. The code integrates both scattering angle and energy. At 1 TeV nominal reheating the three gauge groups contribute {", ".join(f"{v:.3g}" for v in base["scatter_by_group"])} in hypercharge, weak and color order. This is **partial scattering**. Initial superpartners, crossed reactions with infrared plasma screening, Yukawa scattering, finite-temperature cuts and nonthermal particles can change the result. No massless inclusive [high-temperature rate](https://arxiv.org/abs/hep-ph/0608344) is added on top of these diagrams.

The right stau is the lightest MSSM superpartner at about {spec["masses_GeV"][7]/1000:.4g} TeV. Treat the three right sleptons and antiparticles as a common chemical system. Assume equilibrium until M_stau/T=12 on the cooling branch. The annihilation rate then exceeds H by {slepton["chemical_over_H_start"]:.3g} in the central example. For the nonrelativistic control include opposite-charge annihilation into two hypercharge bosons and same-sign annihilation through Majorana bino exchange. The threshold coefficients for one charge assignment are

    a_opposite,ij = δ_ij g_Y⁴/(8π m_i²)
    a_same,ij = (1+δ_ij) g_Y⁴ M₁² (m_i+m_j)² / [8π m_i m_j (M₁²+m_i m_j)²].

The second expression uses the chirality-flipping bino propagator at momentum transfer −m_i m_j. Equal flavors have two contractions and identical final fermions. Average the two matrices with equal charge fractions and the equilibrium flavor weights. Evolve the logarithm of the comoving abundance with annihilation, inverse annihilation and decays. Count only the excess over the already integrated equilibrium decay source, then assign one gravitino per remaining slepton at 5 GeV. This assumes negligible subsequent annihilation. The crossing of twice equilibrium occurs near {slepton["freeze_T_GeV"]:.3g} GeV. The stau lifetime estimate is {slepton["lifetime_s"]:.4g} s.

At 1 TeV nominal reheating, omitting the bino diagram raises the late yield to {r["slepton_controls"][1]["gauge_only"]["late_yield"]:.4g}. Injecting one thermalizing right slepton per inflaton decay after the chemical start gives {r["slepton_controls"][1]["one_injected"]["late_yield"]:.4g} with both channels. These are sensitivity tests. The calculation omits full mixing, plasma dynamics at the electroweak crossover, other coannihilations, bound states, detailed cascades and a nucleosynthesis analysis.

## Initial X displacement and the remaining source budget

Take the cold real canonical displacement φ=√2 Re(X−X_cold) in a harmonic approximation with m_X={osc["mass_GeV"]:.5g} GeV from V154. Consider the explicit trial

    φ̈ + (3H+Γ_X) φ̇ + m_X² φ = c_φ ρ_φ/F_P + c_R κ ρ_R/(√2 M_mess).

The two coefficients are constant with magnitudes at most one. The source is assumed in this calculation. Use 0≤Γ_X≤1 GeV and start at rest at the matter-shifted minimum. The initial shift is at most {osc["initial_shift_GeV"]*1.001:.4g} GeV. A prior long-lived heavy field near that minimum could realize the start. An arbitrary initial condensate or an oscillatory inflaton coupling is outside this comparison.

To avoid stepping through trillions of oscillations set χ=a^(3/2)φ. For J equal to the source above, the supremum, initial absolute value and total variation of a^(3/2)J together are bounded by K=3ρ_initial[1/F_P+κ/(√2 M_mess)]. The scaled matter density decreases. The positive input into the scaled radiation density integrates to at most ρ_initial and its other derivative term is negative. This gives the variation bound even during heating.

For L=sup √(χ̇²+m_X²χ²), integration by parts of the driving term gives

    (1−ε)L²/2 ≤ E_initial + K L/m_X
    ε = [H_initial/2 + 3 Γ_max ln(a_end)/2]/m_X.

This uses 0≤P/ρ≤1/3 and bounds the frequency shift from expansion and damping. Retaining the positive dissipation integral and using φ̇=a^(−3/2)(χ̇−3Hχ/2) bounds the sum of comoving residual and dissipated energy by the squared positive root times 1+(3Γ_max H_initial+9 H_initial²/4)/m_X². This comparison concerns the linear equation through the 5 GeV endpoint.

In the 1 TeV case the canonical displacement stays below {osc["canonical_amplitude_upper_GeV"]*1.001:.4g} GeV, or {osc["normalized_displacement_upper"]*1.001:.4g} in the V151 field coordinate. Assigning two gravitinos per oscillator quantum gives Y_X below {osc["two_body_yield_upper"]*1.001:.4g}. For direct pairs the contribution is twice the branching fraction times the initial comoving inflaton number per final entropy, {base["inflaton_number_per_entropy"]:.4g}. The quoted branching allowance reserves the oscillator upper estimate and assumes no other uncounted source. [Direct gravitino production from inflaton decay](https://arxiv.org/abs/hep-ph/0603265) needs a specific inflaton action.

The entire scan stays far below the A,B and messenger masses. The assumed inflaton mass also lies below them. This suppresses thermal production and forbids direct on-shell production by an isolated inflaton. It does not constrain pre-existing relics or nonperturbative production.

## Independent redesign of the wall

The [V154 additive charge obstruction](SUSY_V154_HIGGS_PORTAL_AUDIT.md) still holds for its Higgs interaction. Replace that term in this branch. Introduce a wall U(1)_F with charges +1, −1, 0 on the three lepton doublet sectors, opposite charges on E and N including their mirror copies, and zero on quarks. Give A,B charges +1,−1. The remaining original fields are neutral. Use the family representations of [V133](SUSY_V133_SQUARE_REPAIR_AND_HEXAGONAL_VACUUM_AUDIT.md) with the [V143 pullback](SUSY_V143_TWO_HIDDEN_SECTOR_STABILIZATION_AUDIT.md).

| New chiral fields | F charge | Scalar normal weight |
| --- | --- | --- |
| S₊, S₋ | +2, −2 | 0 |
| Driver D | 0 | 2 |
| R₊, R₋ | +2, −2 | 2 |
| U,V | 0 | 0 |

Add a vector with gaugino normal weight one. Use D(S₊S₋−v_F²), N_wall R₊R₋ and P U V. Replace hXA²/2 by h(S₋/v_F)XA²/2. For equal real S expectations, zero driver, zero spectators and no Fayet–Iliopoulos term, the new rigid F and D equations vanish at A=B=0. The holomorphic mass matrix has rank six of seven. Its single null direction is the complex gauge orbit. The new D term supplies the real curvature and the vector eats the phase. The added fields have opposite normal contributions in aggregate. Without R₊,R₋,U,V the mixed F²-normal trace is −8. Including them cancels it and every tested new perturbative trace, including the original family gauge factors. This does not check all finite anomalies or the backreaction of a dynamical wall theory.

The surviving sign forbids B, X A, B H_u H_d and P A H_u H_d. The light interaction

    ΔW = (c/M) A E_e^c (L_τ · H_d)

is invariant even before breaking. It uses the original charged-lepton tensor with the e and τ family labels on different factors, including its old wall dressings. M is the V150 heavy scale. There is no new singlet tadpole from this term at a parity-preserving point. With zero sleptons the first derivatives of the new term start at quadratic order in the fluctuations after inserting the Higgs expectation value. No nonzero background auxiliary multiplies a quadratic potential correction from that term. The projected tree Hessian therefore retains the old local signs under the stated assumptions. Other allowed coefficients, gauge thresholds and the heavy breaking sector still require matching.

For a scalar mode of mass m_s with components (a,b), write D_A=hXa+mb as in V154. In massless three-body phase space the two-fermion and three-scalar channels sum to

    Γ_s = (c/M)² m_s (m_s² a²+|D_A|²)/(256π³),
    Γ_fermion = (c/M)² m_s³ a²/(128π³).

The integrals of 1 and of a massless pair invariant over the unit Dalitz triangle are 1/2 and 1/6. Count two weak components and the three choices of fermion pair, including conjugate channels. The final leptons can carry the conserved sign. These widths use the cold rigid spectrum and neglect visible masses and subleading soft vertices.

As a stress test reuse the large [V153 screened population](SUSY_V153_COUPLED_COOLING_AUDIT.md) and V154 late comparison. This population is **not** the initial condition of the cold scan.

| c | M/c (GeV) | Light lifetime (s) | Peak energy ratio estimate | Residual budget ratio estimate |
| ---: | ---: | ---: | ---: | ---: |
{wall_rows}

The c=5 example passes the stated late test. The c=1 estimate fails the expansion check and is inconclusive. Neither coefficient was derived. The sign also forbids e–τ and μ–τ mixing in ordinary charged-lepton and neutrino mass matrices with even Higgs fields. The exact texture therefore cannot describe [observed three-family mixing](https://pdg.lbl.gov/2024/download/db2024.pdf#page=229) by itself. A realistic breaking pattern must be checked again for the linear sources it regenerates.

## Decision

**Keep the 1 TeV history for further testing.** Its small computed yield leaves room for additional sources. It does not explain the full dark matter density. The next decisive checks are direct gravitino production in an explicit inflation sector, the missing thermal scattering channels and a lepton mixing mechanism with controlled symmetry breaking. The hot pressure discrepancy, the full vacuum lifetime, compact flux selection and radiative vacuum energy remain unresolved. All eight gates stay open.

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
