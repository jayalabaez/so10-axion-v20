"""V154. Test a Higgs decay of the stable A,B sector and its vacuum cost."""

import argparse
import json
from pathlib import Path

import susy_v150_visible_and_hidden_stability_audit as visible
import susy_v153_coupled_cooling_audit as previous
from v152_hot_messengers import Bath
import v154_higgs_portal as portal
import v154_portal_cooling as cooling
import v154_portal_vacuum as stability
import v154_relic_transfer as transfer


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V154_HIGGS_PORTAL_AUDIT"
OUT_JSON = ROOT / (STEM+".json")
OUT_MD = ROOT / (STEM+".md")
PARENT_CORE = "6fecfb889578374db6e3cf7e48e848670ca61bdd8f41e772b77a682347427705"
common = previous.common
LAMBDA = 1.e-7


def inputs():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name)!=digest:
            raise ValueError("changed V153 artifact "+name)
    # The V153 renderer iterated in simulation order. Its JSON writer
    # sorted keys, so restore that order before checking the saved text.
    tracks = parent["cooling"]["tracks"]
    keys = [a+"_"+b for a in ("hard","screened") for b in ("pairs","decays","equilibrium")]
    if set(tracks)!=set(keys):
        raise ValueError("unexpected V153 trajectories")
    parent["cooling"]["tracks"] = {k:tracks[k] for k in keys}
    if previous.render_markdown(parent)!=previous.OUT_MD.read_text(encoding="utf-8"):
        raise ValueError("changed V153 report")
    _,data = previous.inputs()
    if not parent["terminal_decision"]["stable_relic_with_stated_late_cap_excluded"]:
        raise ValueError("missing relic constraint")
    return parent,data


def build_report():
    parent,data = inputs()
    m = Bath(data)
    fit = data["top_stop"]
    mu = 1000*fit["mu_TeV"]
    lam = LAMBDA
    hot = cooling.histories(m,data,parent,lam)
    levels = portal.widths(m,mu,lam)
    late = transfer.disappearance(m,parent,levels,hot["screened"]["Y"])
    reference = stability.vacuum(m,fit,0.)
    primary = stability.vacuum(m,fit,lam)
    controls = [stability.vacuum(m,fit,lam,log_scale=i) for i in (0.,2.)]
    controls.append(stability.vacuum(m,data["tree"],lam,loop=False))
    x = stability.x_response(m,lam,primary["v_GeV"])
    variants = []
    for c in (lam/2,lam,3*lam):
        # Hold the screened endpoint fixed to isolate the change in decay rate.
        result = transfer.disappearance(m,parent,portal.widths(m,mu,c),hot["screened"]["Y"])
        variants.append(dict(late=result,vacuum=stability.vacuum(m,fit,c)))
    gold = transfer.goldstino(m,data,parent)
    if (not late["passes"] or gold["thermal_budget_ratio"]<1.e5 or
            abs(x["threshold_GeV2"]-primary["threshold_GeV2"])>1.e-9 or
            x["schur_norm_GeV2"]>1.e-12 or abs(x["threshold_change_GeV2"])>1.e-12):
        raise ValueError("reassess portal conclusions")
    paths = [Path(mod.__file__) for mod in (portal,cooling,stability,transfer)]+[Path(__file__)]
    paths += [ROOT/("test_"+p.name) for p in paths]
    report = visible.printable({
        "version":"V154","schema":"susy_v154_higgs_portal_v1",
        "parent_core_sha256":PARENT_CORE,"inputs":parent["inputs"],
        "coupling":lam,"selection":portal.selection(),
        "alternative_B":portal.b_channel(m,fit,lam),
        "matching":portal.matching_stress(m,fit,lam),
        "widths":levels,"hot":hot,"late":late,"goldstino":gold,
        "vacuum":primary,"reference":reference,"X_response":x,"variations":variants,
        "tadpole_checks":controls,"thermal_source":portal.thermal_source(m,mu,lam),
        "terminal_decision":{
            "projected_operator_allowed":True,"local_projected_stability":True,
            "conditional_AB_removal":True,"thermal_stable_gravitino_excess":True,
            "source_suppression_derived":False,"pressure_sign_resolved":False,
            "thermal_selection_established":False,"complete_relic_solution":False,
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
    lam = report["coupling"]
    levels = report["widths"]
    light = levels[0]
    main,ref = report["vacuum"],report["reference"]
    late,gold = report["late"],report["goldstino"]
    alt = report["alternative_B"]
    scale = report["matching"]
    x = report["X_response"]
    hard,screen = (report["hot"][v] for v in ("hard","screened"))
    states = "\n".join(
        f'| {s["mode"]} | {s["mass_GeV"]:.6g} | {s["A_probability"]:.5f} | {s["width_GeV"]:.5g} |'
        for s in levels)
    scan = "\n".join(
        f'| {v["vacuum"]["coupling"]:.3g} | {v["late"]["T_width_equals_H_GeV"]:.4g} | '
        f'{v["late"]["residual_budget_ratio_upper"]:.4g} | {v["vacuum"]["threshold_GeV2"]:.5g} | '
        f'{v["vacuum"]["v_GeV"]:.6f} | {v["vacuum"]["first_schur_GeV"]:.5f} |'
        for v in report["variations"])
    budget = "\n".join(
        f'| {s["T_R_GeV"]:.5g} | {s["gauginos"]:.4g} | {s["sfermions"]:.4g} | {s["budget_ratio"]:.5g} |'
        for s in gold["decay_controls"])
    return f"""# V154. Can the singlets decay without losing the cold vacuum?

**The proposed Higgs coupling removes the stable A,B abundance in the screened example and keeps a local minimum.** Two obstacles remain. Other allowed wall sources could move the vacuum substantially. A relativistic thermal population of stable longitudinal gravitinos would exceed the entire dark matter budget by about {gold["thermal_budget_ratio"]:.3g} times.

## Which interaction is allowed?

The [V153 excess](SUSY_V153_COUPLED_COOLING_AUDIT.md) relied on an accidental sign flip of A and B. Use the actual [V138 wall rule](SUSY_V138_HEXAGONAL_SINGLET_REDESIGN_AUDIT.md), [V143 Higgs orbit](SUSY_V143_TWO_HIDDEN_SECTOR_STABILIZATION_AUDIT.md) and [V145 singlets](SUSY_V145_RADIATIVE_WALL_AND_BREAKING_AUDIT.md). Work in the projected four-dimensional action. The preserved superspace coordinate has weight one. X, A, B and P=X₊ at the Higgs site have scalar weights 2, 0, 2 and 2. The Higgs doublets have weight zero. Their external charges +6 and −6 cancel. Intrinsic wall characters compensate weight plus external charge modulo three. Each superpotential term below has total weight two, zero external charge and the compensating character two.

The old mass matrix H−iI has rank 12. Its restriction between the two light kernels vanishes. An independent identity contraction of the opposite-charge vectors has rank two between its left and right kernels, giving the light invariant C=H_u·H_d. This distinction matters for a nonzero decay. No new multiplet is introduced. The projected checks do not establish a UV selection rule.

**Two options were tested.**

- B C is allowed directly. With coefficient λ, take H_u⁰=r, H_d⁰=i r, A=i a and B=−h X A/m. Set a²=2f/h and r²=m a/λ. Then F_X, F_A, F_B and the visible D terms vanish. At fixed cold X with λ={lam:.1g}, r={alt["H_GeV"]:.5g} GeV. The remaining Higgs and soft cost is {alt["cost_over_f2"]:.5g} f². This is a lower direction in the fixed-coefficient tree extrapolation. It does not establish a tunneling rate, and the running at these large fields is uncertain.
- A C by itself has weight zero. Choose **ΔW=λ(P/⟨P⟩) A C** with λ={lam:.1g}. This is a new assumption. Freeze the wall expectation value at the [V150](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) point. Now F_B=m A still forbids canceling F_X through A on the zero-messenger branch.

For a flat pair of bulk zero modes normalized on the quotient of area V, a local operator c P A H₊ H₋/Λ³ would give λ=c⟨P⟩/(VΛ³). Taking ⟨P⟩=M, Λ=30M and the V141 quotient area gives c={scale["flat_overlap_coefficient_at_30M"]:.5g}. This is an illustrative normalization. The compactification has not predicted c.

### Why a small coupling is insufficient by itself

A linear B source, X A mixing and A times a messenger bilinear are also allowed by these wall weights. The real messenger pair is too heavy for an on-shell decay. To isolate the Higgs mechanism set the other odd superpotential coefficients to zero at matching.

There is a stronger restriction on protecting that choice. For an additive charge, including a finite or R charge, let the superpotential charge be w. Keep f,m,h neutral, allow both P C and λ P A C with the same dressing, and allow λ to carry a charge. Then

    X=w,   2A=0,   A+B=w,   λ+A=0
    λ+B=w,   λ+X+A=w.

Here the letters denote charges only. The last two identities follow without dividing by two. Thus this class of symmetries also permits the dangerous sources at the same spurion order. The certificate records the integer row combinations. Additional locality restrictions, charged coefficients or a different origin for μ can change this conclusion.

For example, adding t_B B is equivalent to translating A by −t_B/m. It induces shifts in μ, f and the X A mixing. The stress choice t_B=λM² would shift |μ| by {scale["induced_mu_shift_abs_GeV"]:.4g} GeV and f by {scale["induced_f_shift_over_f"]:.4g} times its reference value. This is a sensitivity test, with no claim that a loop generates that superpotential coefficient.

## Decays, inverse reactions and cooling

For real X use the V153 scalar eigenvectors (a,b) in the two CP blocks. Write D=hXa+mb. With both doublet components and conjugate channels included, the direct widths for mass M_s are

    Γ(HH) = λ² [D² + 4 μ² a² × indicator(CP even)] / (8π M_s)
    Γ(higgsino pairs) = λ² M_s a² / (8π)
    Γ(Weyl → Higgs + higgsino) = λ² M_s a² / (4π).

The first two rows apply to real scalars. Use massless final-state phase space and canonical fields. The scalar trilinear comes from the cross term in |hXA+mB+λC|². The CP labels below are independent of the accidental sign symmetry. These are direct widths. V153 conversions into lighter singlets and a goldstino remain in the network.

| Mode | Mass (GeV) | A probability | Direct width (GeV) |
| --- | ---: | ---: | ---: |
{states}

The lightest state has lifetime **{late["lifetime_light_s"]:.4g} s** from these channels. Its higgsino branching fraction is {100*light["higgsinos_GeV"]/light["width_GeV"]:.3f}%. A daughter population therefore needs its own cosmological check.

Repeat the V153 central histories from t=T/√f=0.85 and x=−Re X/√f=0.1. In the equation for q_i=n_i/T³ add −Γ_i L_i(q_i−q_i^eq)/√f per unit dimensionless time, with L_i=K₁(M_i/T)/K₂(M_i/T). Use the running background masses and mixings at every step. All four identical scalar pair reactions, the singlet conversion currents, the radiation model and damping Γ_X=T are retained. The Higgs reservoir has unit fugacity. Vacuum vertices omit hot phase-space blocking, plasma masses and any further scatterings.

The hard pressure branch exits at x=200 and t={hard["t"]:.6f}. The screened branch reaches x={screen["peak_x"]:.4g} and returns to **x={screen["x"]:.7g} at t=0.08**, with Y=n/s={screen["Y"]:.6g}. The pressure uncertainty persists. A separate high-temperature Higgs trace T²|μ+λA|²/2 gives a real A displacement below {report["thermal_source"]["real_shift_bound_GeV"]*1.01:.4g} GeV at the start with relaxed B. This small correction is omitted from the hot equations.

### A bound through the epoch of possible singlet domination

Follow the screened population from T₀={late["T_start_GeV"]:.5g} GeV to the temperature T_d=4M_l Y₀/3={late["T_dom_without_decay_GeV"]:.5g} GeV where the lightest mass M_l would dominate if the number were conserved. The slowest cold direct width equals H_rad at **{late["T_width_equals_H_GeV"]:.5g} GeV**. The following comparison tests the finite decay time.

Take the same fixed g★=240, s/T³=2π²g★/45 and H_rad=R T² as in V153. Assume adiabatic cooling, H_rad≤H≤1.1 H_rad, kinetic equilibrium, cold masses and direct widths within 20% of the displayed rates. Retain the V153 effective cap 16√(πz)/M_l² on summed pair annihilation, with z=M_l/T. This bounds inverse pair production by detailed balance. Omit pair losses. Conversions conserve the total q. Set G=0.8 min(Γ_i) K₁(z₀)/K₂(z₀) and J=1.2 max(Γ_i).

    dq/dz ≤ −G z q/(1.1 R M_l²) + J z Φ/(R M_l²) + M_l ⟨σv⟩_cap Φ²/(R z²)
    Φ = 8 z² √(π/(2z)) exp(−z+2/z)/(2π²).

Φ bounds the eight equilibrium degrees using the integral representation of K₂ and cosh u≥1+u²/2. Integrate the two positive terms from z₀ to infinity, bounding their polynomial factors by the tangent to their logarithms. From z=100 on, damp that entire initial overestimate by exp[−G(z²−100²)/(2.2 R M_l²)] and add the undamped positive tail starting at 100. The resulting **Y at T_d is below {late["residual_yield_upper"]*1.01:.4g}**. Even assigning the largest singlet mass to every survivor, this is below {late["residual_budget_ratio_upper"]*1.01:.4g} of the dark matter budget.

Using mean energy ≤M_max+3T and maximizing the damped mass term separately bounds the singlet-to-radiation energy ratio by {late["peak_energy_ratio_upper"]*1.01:.4g}. This is consistent with the expansion allowance for the singlets. The comparison assumes the specified bath and does not solve for entropy production or the energy in every daughter species.

## Tadpoles and the local vacuum

Use the [V150 visible potential](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) at its fixed pivot inputs, the additive [V151 cold X potential](SUSY_V151_MESSENGER_ESCAPE_AUDIT.md) and the V153 rigid singlet masses. Hold moduli and wall fields fixed. The relevant additional tree terms, apart from the substitution μ→μ+λA, are

    |f+hA²/2|²−f² + m²|A|² + |D_A+λC|²,     D_A=hXA+mB.

Include two specific quantum corrections.

1. For a visible soft logarithm set L=ln[(10 TeV/M_mess)²]/(8π²). The Higgs supertrace gives 2 Re[T_A A+T_C D_A] with T_A=Lλμ(m_u²+m_d²), T_C=Lλ b_soft. Use the V150 soft masses at the pivot. This estimates a running effect with zero independent linear boundary terms. It omits finite UV contributions.
2. Match the finite one-loop shift of the two Higgs soft masses from A,B at leading order in λ² with the light masses dropped inside this threshold. Write W₂=[[hX,m],[m,0]], v=(hX,m), E_s=W₂²+diag(s h f,0) and F_s=ln(E_s/Q²)−I. Define K_s=(E_s F_s)_AA+v F_s vᵀ. The shift is λ²(K_+ + K_− − 2K_0)/(32π²). The direct second derivative and mixing terms arise from turning on one Higgs component. An independent three-state supertrace checks this expression. At the cold point it gives **{main["threshold_GeV2"]:.6g} GeV²**.

At fixed A and Higgs fields the minimizing B satisfies D_A=−λC−T_C. Completing the square moves b_soft to b_soft−λT_C. In the original A,B coordinates the linear coefficients are {main["linear_A_GeV3"]:.5g} and {main["linear_B_GeV3"]:.5g} GeV³. The remaining linear A coefficient is {main["remaining_linear_A_GeV3"]:.5g} GeV³. The solution has A={main["A_GeV"]:.5g} GeV and B={main["B_GeV"]:.5g} GeV. Doubling or omitting this logarithm preserves the sign count.

Solve the neutral tadpoles and evaluate all 98 real visible directions plus four from A,B. Use the V150 top and stop determinant at the new background, including μ derivatives. The two eliminated B coordinates are positive squares. The two A directions are positive and the remaining visible Schur complement gives **99 positive, three gauge zero and zero negative directions in total**. The first positive Schur mass changes from {ref["first_schur_GeV"]:.5g} to {main["first_schur_GeV"]:.5g} GeV. This is a local curvature test.

After B elimination, the explicit hXA dependence drops out of the tree square and its linear term. Restoring the X dependence of the matched Higgs threshold in the additive cold model gives positive X curvatures {x["even_GeV2"]:.5g} and {x["odd_GeV2"]:.5g} GeV². The induced Schur correction has norm {x["schur_norm_GeV2"]:.4g} GeV². This test excludes new mixed loops and Kähler terms. It is separate from the V150 compact-sector Hessian.

For the coupling variations hold the central screened yield fixed at t=0.08. A ratio above one means the upper estimate is inconclusive by T_d.

| λ | T at H=minimum width (GeV) | Residual budget ratio, upper estimate | Higgs shift (GeV²) | v (GeV) | First positive Schur mass (GeV) |
| ---: | ---: | ---: | ---: | ---: | ---: |
{scan}

## A separate gravitino constraint

The V153 bath treats the goldstino as a thermal reservoir. If those two helicities become stable longitudinal gravitinos that decouple while relativistic, their Fermi–Dirac yield is 135 ζ(3)/(4π⁴g★)={gold["thermal_yield"]:.5g}. The V150 hierarchy gives m₃/₂={gold["mass_GeV"]:.6g} GeV. Using the [observed dark matter energy per entropy](https://arxiv.org/pdf/1806.07396#page=83) of 0.44 eV allows Y≤{gold["allowed_yield"]:.5g}. Only {gold["allowed_fraction_of_thermal"]:.5g} of the assumed thermal abundance would fit. This conclusion requires stable gravitinos and no later dilution. The rigid kinetic equations alone do not derive a thermal population in supergravity.

As a separate control start with zero gravitinos. Include only equilibrium gaugino and sfermion decays with unbroken-group masses at the pivot. Use the [goldstino width, Eq. 7.5.5](https://arxiv.org/pdf/hep-ph/9709356#page=82) Γ=M⁵/(16π f²) for massless Standard Model daughters, assuming the single breaking scale f of V150. The [integrated decay yield](https://arxiv.org/pdf/1806.07396#page=83) is d Γ ∫ z³ K₁(z) dz divided by 2π²(s/T³)H_rad(M), from z=M/T_R to infinity.

| T_R (GeV) | Gauge multiplet yield | Matter multiplet yield | Fraction of budget |
| ---: | ---: | ---: | ---: |
{budget}

This control assumes fixed g★, Maxwell–Boltzmann parents, no mass thresholds in the bath and no initial coherent population. It omits [gauge scattering](https://arxiv.org/abs/hep-ph/0608344), Higgs decays, nonthermal cascades, the abundance and lifetime of the last MSSM superpartner, and the independent colored spectator. It cannot be added to an already equilibrated yield or interpreted as a reheating limit.

## Decision

**Keep the dressed A interaction as a conditional solution to the singlet excess. Reject the undiluted stable thermal gravitino history.** The charge obstruction requires an explanation of the omitted wall terms. The local Hessian does not establish global stability, a compact completion or a lifetime. The hot pressure ambiguity and vacuum energy remain unresolved. All eight gates remain open.

The next cosmological test is a cold initial state with explicit production across the superpartner thresholds and late decays, including a consistent origin for the initial X displacement. The separate microscopic test is to derive a suppression of the allowed singlet sources that survives the Higgs interaction.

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
