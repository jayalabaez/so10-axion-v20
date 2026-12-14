"""V150. Radiative electroweak breaking and stability in a messenger redesign."""

import argparse
import json
import math
from pathlib import Path

import mpmath as mp
import numpy as np

import susy_v149_kk_and_flux_relaxation_audit as previous
import v150_soft_flow as soft
import v150_visible_vacuum as tree
import v150_higgs_response as higgs
import v150_joint_response as coupled


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT"
OUT_JSON = ROOT / (STEM+".json")
OUT_MD = ROOT / (STEM+".md")
PARENT_CORE = "c56e6d3eb1ed54c69be93479a0f554130245f964563f142fd69d52b404d90e56"
common = previous.common


def inputs():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name)!=digest:
            raise ValueError("changed V149 artifact "+name)
    if previous.render_markdown(parent)!=previous.OUT_MD.read_text(encoding="utf-8"):
        raise ValueError("changed V149 report")
    if parent["equal_flux"]["positive_zero_negative"]!=[64,0,0]:
        raise ValueError("unexpected V149 reference sector")
    return parent


def printable(x):
    if isinstance(x,dict):
        return {k:printable(v) for k,v in x.items()}
    if isinstance(x,(np.ndarray,tuple,list)):
        return [printable(v) for v in x]
    if isinstance(x,(np.floating,float,mp.mpf)):
        if not math.isfinite(float(x)):
            raise ValueError("nonfinite certificate value")
        return float(format(float(x),".10g"))
    return x


def describe(row,detail=False):
    ew,x = row["ew"],row["x"]
    ev = np.linalg.eigvalsh(coupled.visible(row)["matrix"])
    if max(abs(ev[:3]))>1.e-8 or min(ev[3:])<=1.e-8:
        raise ValueError("unexpected visible Hessian signs")
    result = dict(tan_beta=ew["tan_beta"],mu_TeV=ew["mu"],b_TeV2=ew["b"],
                  messenger_GeV=row["messenger"],M_GeV=row["M"],wall_over_M=row["ratio"],
                  first_positive_visible_GeV=1000*np.sqrt(ev[3]),
                  visible_positive_zero_negative=[95,3,0],loop=row["loop"])
    if not row["loop"]:
        grad,matrix = tree.hessian(row)
        if max(abs(grad))>1.e-9 or max(abs(np.linalg.eigvalsh(matrix)-tree.analytic_masses(row)))>1.e-9:
            raise ValueError("tree mass or tadpole check failed")
        result["flat_ray"] = tree.flat_ray(row)
        if row["active"]==soft.ACTIVE:
            result.update(margins=tree.margins(row),envelope=tree.rational_envelope(row))
    if detail:
        result.update(soft_masses_squared_TeV2=x[6:18],A_TeV=x[18:21],B_TeV=x[21],
                      gaugino_TeV=ew["gaugino"],third_family_yukawas=x[3:6],
                      gauge_actions=x[:3],input_active_counts=row["active"],
                      mu_messenger_TeV=soft.higgsino_boundary(row),
                      mu_hierarchy_ratio=2*ew["mu"]**2/ew["mZ2"],
                      top_stop_tadpoles_TeV2=soft.top_tadpoles(x,ew["tan_beta"],ew["mu"]),
                      positive_visible_eigenvalues_TeV2=ev[3:],
                      messenger_actions_and_yukawas=row["high"],threshold_log_shifts=row["params"][4:],
                      matching_equation_tolerance=1.e-7,**tree.electroweakinos(row))
    return result


def build_report():
    parent = inputs()
    ref = parent["refitted_inputs"]["fit"]
    control = soft.fit(ref,soft.COUNTS)
    main = soft.fit(ref)
    loop = soft.fit(ref,loop=True)
    if not tree.flat_ray(control)["fixed_scale_unbounded"]:
        raise ValueError("missing all-active control")
    paths = [Path(mod.__file__) for mod in (soft,tree,higgs,coupled)]+[Path(__file__)]
    paths += [ROOT/("test_"+p.name) for p in paths]
    report = printable({
        "version":"V150","schema":"susy_v150_visible_and_hidden_stability_v1",
        "parent_core_sha256":PARENT_CORE,"running_messenger_counts":soft.COUNTS,
        "active_messenger_counts":soft.ACTIVE,"target_vev_GeV":1000*soft.VEV,
        "all_active_control":describe(control,True),
        "tree":describe(main,True),"top_stop":describe(loop,True),
        "tree_joint":coupled.joint(main),"top_stop_joint":coupled.joint(loop),
        "fixed_momenta":[coupled.joint(loop,i) for i in (0,-1)],
        "top_variations":[dict(factor=a,tree=describe(soft.fit(ref,yt_scale=a)),
                               loop=describe(soft.fit(ref,yt_scale=a,loop=True)))
                          for a in (.98,1.02)],
        "terminal_decision":{
            "global_visible_tree_minimum_for_specified_soft_inputs":True,
            "joint_local_positive_modulo_three_gauge_modes":True,
            "physical_instability_of_unmodified_branch_established":False,
            "full_loop_global_minimum_established":False,
            "higgs_pole_mass_predicted":False,"mu_generated_microscopically":False,
            "automatic_flux_selection_established":False,"full_compact_vacuum_verified":False,
            "closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],
        "artifact_hashes":{p.name:common.file_sha(p) for p in paths},
    })
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    original = report["all_active_control"]
    f = original["flat_ray"]
    t,r = report["tree"],report["top_stop"]
    tree_joint,joint = report["tree_joint"],report["top_stop_joint"]
    a,b = report["fixed_momenta"]
    m = t["margins"]
    q = t["envelope"]
    low,high = [v["loop"] for v in report["top_variations"]]
    rows = "\n".join(
        f'| {label} | {result["tan_beta"]:.4f} | {result["mu_TeV"]:.4f} | '
        f'{result["b_TeV2"]:.4f} | {result["wall_over_M"]:.4f} | '
        f'{result["first_positive_visible_GeV"]:.3f} |'
        for label,result in (("All active, tree",original),("Redesign, tree",t),
                             ("Redesign, top and stops",r)))
    return f"""# V150. A visible scalar stability test for the compact model

**A single change in the messenger couplings gives a global minimum of the specified visible tree potential.** The combined local calculation has 159 positive scalar directions and three electroweak gauge directions. It retains the sign count after adding the leading top and stop correction and refitting. The result leaves important gaps in the full compact theory, particularly the origin of μ, other quantum corrections and the cosmological constant.

## What changed

[V149](SUSY_V149_KK_AND_FLUX_RELAXATION_AUDIT.md) had a positive 64-mode Hessian for selected hidden, modulus and wall fields. It omitted the light Higgs and matter scalars. Its visible running used a wino mass for the heavy Higgs and higgsino thresholds and gauge-only sfermion masses. Here the low-energy visible approximation is the two-Higgs MSSM with three families of Q, Uᶜ, Dᶜ, L and Eᶜ. Only the third-family Yukawa entries are nonzero. Additional neutral singlets, including right-handed neutrinos, are outside this calculation.

Keep all seven charged singlet pairs, five weak adjoints and three color adjoints in the running. Couple only two of the three color adjoints to X N₀. Give the third a constant supersymmetric mass at the same threshold. The new coupling matrix is a choice. No new representation or anomaly contribution is introduced. A microscopic selection rule and the fate of the spectator relic remain open.

| Quantity | All active | Redesign |
| --- | ---: | ---: |
| Messenger indices in the gauge running | (8.4, 10, 9) | (8.4, 10, 9) |
| Indices that transmit supersymmetry breaking | (8.4, 10, 9) | (8.4, 10, 6) |
| Split chiral components | 53 | {joint["active_chiral_components"]} |
| Weighted index in the KK diagram | 110.4 | {joint["active_winding_index"]} |

The smaller color contribution reduces the stop soft masses. The top Yukawa then drives the up-type Higgs mass squared less negative during downward evolution. This matters along directions where the positive supersymmetric μ contribution can cancel.

## A diagnostic the local Hessian missed

Let h=|Hᵤ⁰| and H_d=0. Set the charged left and right tau amplitudes to e with e²=|μ| h/y_τ, and give a different family sneutrino amplitude √(h²+e²). Choose the phase of the right tau field to cancel F_Hd. The F and D terms vanish. In TeV units the exact tree potential on this path is

    V = (m_Hu² + m_L1²) h² + (m_L1² + m_L3² + m_E3²) |μ| h / y_τ.

With all three color adjoints active the coefficient of h² is {f["coefficient_TeV2"]:.4f} TeV². Holding the couplings at 10 TeV gives an unbounded polynomial despite a positive physical local Hessian. This control adds a specified soft sector to the previous field content. It does not establish a physical runaway of V149. In fact the running coefficient turns positive at a renormalization scale of {f["coefficient_crossing_scale_TeV"]:.3f} TeV, well below the fixed-coefficient zero of the potential at h≈{f["fixed_zero_field_TeV"]:.2f} TeV. Field-dependent running and loop corrections matter there. See [Casas, Lleyda and Muñoz on UFB-3](https://arxiv.org/abs/hep-ph/9507294).

The redesigned coefficient at 10 TeV is **+{t["flat_ray"]["coefficient_TeV2"]:.4f} TeV²**. The proof below also tests paths away from this particular ray.

## Gauge and Higgs boundary conditions

Use [V145 gauge mediation](SUSY_V145_RADIATIVE_WALL_AND_BREAKING_AUDIT.md), Λ_G=400 TeV and S_i=8π²/g_i². For active indices n_i use M_i=n_i Λ_G/(2 S_i) and m_r²=2 Σ C_i(r) n_i [Λ_G/(2 S_i)]² at the messenger threshold. Choose A_t=A_b=A_τ=B=0 there, where b=μ B. Use the one-loop soft equations with S=Tr(Y m²)=0, the one-loop gaugino ratio M_i/g_i² and the one-loop third-family Yukawa equations. Gauge actions run at two loops, including third-family Yukawas below the common heavy scale M and all messenger representations above their threshold. Keep the projected one-loop upper-wall matching. Messenger Yukawa contributions to gauge running and finite supersymmetric thresholds are omitted. [Soft equations and electroweak conventions](https://arxiv.org/abs/hep-ph/9709356) · [Gauge beta functions](https://arxiv.org/abs/hep-ph/9311340)

Retain the V144 top input and gauge conversion at 10 TeV. Take the illustrative SM bottom and tau Yukawas at that pivot to be 0.014 and 0.010. Convert to MSSM values with the fitted tan β. Iterate the three low gauge thresholds, the three matching scales and tan β together. Use separate masses for each sfermion representation and family, the gauginos, higgsinos and the heavy scalar doublet in the threshold logs. The last two contributions are (2/5, 2/3, 0) log(|μ|/Q) and (1/10, 1/6, 0) log(m_A/Q). Threshold masses are running estimates in the unbroken-group approximation.

Set u²+d²=(174 GeV)² and tan β=u/d. This is an input. Determine |μ| from the two neutral Higgs equations and choose the negative sign on the branch with radiatively generated B<0. Require b=μ B to reproduce the remaining neutral equation. With m_Z²=(g₂²+g_Y²)(u²+d²)/2 at the pivot and t=tan β,

    μ² = (m̄_Hd² − t² m̄_Hu²)/(t²−1) − m_Z²/2,
    b = t (m̄_Hu² + m̄_Hd² + 2μ²)/(1+t²).

The bar includes the appropriate loop tadpole divided by twice the corresponding VEV when enabled. The μ operator is a new effective input in the light sector. The [V138 weights](SUSY_V138_HEXAGONAL_SINGLET_REDESIGN_AUDIT.md) allow a bilinear dressed with a weight-two X₊ field. Its coefficient and suppression in the light kernel have not been derived. The loop fit requires μ≈{r["mu_messenger_TeV"]:.4g} TeV at the messenger scale. The ratio 2 μ²/m_Z²≈{r["mu_hierarchy_ratio"]:.0f} measures the size of one term in the cancellation at the pivot. This calculation has not explained the electroweak hierarchy.

| Model | tan β | μ (TeV) | b (TeV²) | Wall scale / M | Lightest visible curvature mass (GeV) |
| --- | ---: | ---: | ---: | ---: | ---: |
{rows}

The loop fit gives messenger scale {r["messenger_GeV"]:.5g} GeV and M={r["M_GeV"]:.5g} GeV. The running bino, wino and gluino masses are {r["gaugino_TeV"][0]:.3f}, {r["gaugino_TeV"][1]:.3f} and {r["gaugino_TeV"][2]:.3f} TeV. The lightest tree neutralino is {r["neutralino_TeV"][0]:.3f} TeV. The certificate includes all four neutralino and both chargino singular values.

## Global result for the visible tree polynomial

Hold the hidden background fixed and use the fitted tree parameters. The potential is the sum of the F and gauge D squares for

    W = μ Hᵤ·H_d + y_t Q·Hᵤ Uᶜ − y_b Q·H_d Dᶜ − y_τ L·H_d Eᶜ,

plus diagonal soft masses, the same three Yukawa monomials weighted by their A parameters, b Hᵤ·H_d, and conjugates of the holomorphic soft terms. Q,L in W refer to the third family. Here F_i denotes ∂W/∂φ_i. The proof allows arbitrary complex fields and color orientations in all three families.

### 1. Excluding large fields

Use an SU(2) transformation to write Hᵤ=(0,h), h≥0, and let k=‖H_d‖. For a real parameter s the three soft cubics are exactly the real part times two of

    s Q·F_Q + (A_t−s) Uᶜ F_U + (A_b−s) Dᶜ F_D + A_τ L·F_L.

These are contractions of each field with its derivative. Complete the corresponding F squares. The costs in Q,U,D,L,E mass squared are s²,(A_t−s)²,(A_b−s)²,A_τ²,0. Take s=−5 TeV and conservatively subtract the costs from the minimum mass squared of each representation over generations. Denote the resulting reserves by R_i. They are bounded below by (136,77,89,40,12) TeV² in the tested tree inputs.

Bound the b term from below by −b(h²/2+2k²). Put A=b/2−m_Hu², D=m_Hd²−2b, and S=k²+Σ(‖Q‖²+‖L‖²). Discard the two nonnegative Higgs F squares and keep the third SU(2) D square. Then

    V ≥ −A h² + D k²,
    V ≥ −A h² + C S + g₂² max(h²−S,0)²/8
      ≥ (C−A)h² − 2 C²/g₂²,

where any C≤min(D,R_Q,R_L) is sufficient. In the central tree fit A={m["A_TeV2"]:.4f}, D={m["D_TeV2"]:.4f} TeV². Even rounding to A≤22, C=D_lower=38 TeV² and g₂²≥0.39, any point below zero must have h²<464 and k²<270 TeV². These rational bounds are deliberately loose. The electroweak minimum has V={m["minimum_TeV4"]:.6g} TeV⁴.

### 2. The remaining finite region

Expand the D squares about their electroweak values, retaining the linear terms and their nonnegative square remainders. Write H_d=(d₀,d₋) in the chosen gauge. Neutral stationarity and the μ² terms give the following Higgs terms in V−V_EW after the D shift

    (b/t)|h−t d₀|² + [b t + g₂² (u²−d²)/2] |d₋|².

All sfermion D shifts have magnitude below 1 TeV². Keep the same F completions as in step 1. Expand the Higgs F terms instead of discarding them. Their cross terms can lower the potential by at most

    2|μ| [ y_t k ‖Q‖ ‖U‖ + y_b h ‖Q‖ ‖D‖ + y_τ h ‖L‖ ‖E‖ ].

This uses the Cauchy inequality and discards only the residual nonnegative Yukawa squares. Let r_i=R_i−1 in TeV². The two coupled quadratics in scalar norms are positive definite whenever

    |μ|² [(y_t k)²/r_U + (y_b h)²/r_D] / r_Q < 1,
    |μ|² (y_τ h)² / (r_L r_E) < 1.

Using |μ|≤4.4 TeV and Yukawa ceilings (0.82,0.17,0.12) gives upper bounds {q["quark_max"]} and {q["lepton_max"]}, both below 0.37. The rational inequalities cover all three separately fitted tree samples at the central and ±2% top inputs. They are sufficient conditions on a potential, without a rigorous error enclosure of the running itself.

Equality requires all sfermions to vanish, d₋=0 and h=t d₀. The D remainder then fixes the magnitude because t>1. This proves global minimality up to electroweak gauge rotations for the stated polynomial. It does not cover a moving hidden background, additional operators, lighter-family Yukawas or the quantum potential.

## Local quantum and hidden-sector checks

The visible Hessian is reconstructed by polarizing the full quartic in 98 real canonical directions. Combining two displacement sizes cancels the fourth-order term. Independent neutral and charged Higgs, sneutrino and mixed sfermion formulas reproduce the tree eigenvalues. Three explicit gauge tangents annihilate the mass matrix and its hidden mixing.

For a second fit add the leading top and stop potential at Q=10 TeV

    ΔV = 3 [Tr K(M_stop²) − 2 K(m_t²)]/(32π²),
    K(s) = s² [log(s/Q²) − 3/2].

Use the full Q₃ doublet and the conjugate up singlet in the scalar operator so charged Higgs variations retain the weak gauge orbit. The loop keeps the top Yukawa and its mixing, omitting electroweak D terms inside the determinant. Derivatives of the matrix trace use divided differences. This is a Higgs and spurion effective potential. It omits other self-energies and does not compute the dependence of the one-loop functional on arbitrary squark and slepton backgrounds. [Effective potential method](https://arxiv.org/abs/hep-ph/9709356) · [Stop threshold corrections](https://arxiv.org/abs/hep-ph/0104047)

The original tree fit has top and stop tadpole shifts of {t["top_stop_tadpoles_TeV2"][0]:.4g} and {t["top_stop_tadpoles_TeV2"][1]:.4g} TeV² in the two Higgs equations. Keeping the tree parameters would miss stationarity. In the refit a ±2% top-input change moves the light visible curvature mass from {low["first_positive_visible_GeV"]:.2f} to {high["first_positive_visible_GeV"]:.2f} GeV. The comparison with the [measured Higgs boson](https://pdg.lbl.gov/2025/reviews/rpp2025-rev-higgs-boson.pdf) requires momentum-dependent self-energies, finite threshold matching and higher-order running. The central value is not a pole-mass prediction.

### Coupling the two sectors

Rebuild the V149 messenger Coleman-Weinberg term and KK winding term with 45 split components and index 86.4. Keep κ=0.20 and c=1/2. Refit the bare messenger mass and f to restore the visible messenger and mediation targets after the hidden shift. Parameterize the leading coupling to visible soft terms by a complex spurion z proportional to N₀/(m₀+κ X N₀), normalized to one at the stationary fields. Multiply A and B by z and scalar soft masses squared by |z|². Differentiate the stop loop with the same prescription. This is a local ansatz at fixed running couplings. The independent response of μ, wavefunctions, couplings and additional gravity-mediated soft terms is unknown.

The coupled solve includes the visible contribution to the X and N₀ tadpoles. For the continuous branch, vary the two V148 volume coefficients at equal flux and freeze them for the local Hessian. In fixed momentum sectors solve the field equations without imposing cancellation. Each comparison restores the same two visible matching targets. Apply the Schur complement of the 64-dimensional positive hidden matrix in canonical units. The correction to the visible matrix has norm {joint["schur_correction_norm_TeV2"]:.4g} TeV² in the loop fit. A Schur complement establishes the sign count, without identifying its individual eigenvalues as full mixed masses.

| Joint fit | Positive | Gauge zero | Negative | Gauge residual | Vacuum energy (GeV⁴) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Continuous, tree | 159 | 3 | 0 | {tree_joint["coupled_gauge_residual"]:.3g} | Constrained to zero |
| Continuous, top and stops | 159 | 3 | 0 | {joint["coupled_gauge_residual"]:.3g} | Constrained to zero |
| Compact wall 0, bulk 0 | 159 | 3 | 0 | {a["coupled_gauge_residual"]:.3g} | {a["energy_GeV4"]:.4g} |
| Compact wall −1, bulk 0 | 159 | 3 | 0 | {b["coupled_gauge_residual"]:.3g} | {b["energy_GeV4"]:.4g} |

The signed winding contribution in the loop fit is {joint["winding_GeV4"]:.4g} GeV⁴. The continuous coefficients are additional global assumptions. Both compact examples leave a large energy. The two compact rows use their own small messenger refits and cannot be used as an exact membrane transition at fixed microscopic couplings. Nothing here supplies a flux selection mechanism.

## Gate assessment

**All eight inherited gates remain open.** The [V22 ledger](SUSY_V22_G1_G8_GATE_LEDGER.md) and the later [compactification program](SUSY_V103_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.md) used different tasks under some of the same numbers. The table records the V22 objectives alongside current obstacles. The V143 Spin-c(14) branch has a different field space. No result here is transferred as a certificate for the original V22 action.

| Gate | V22 objective | Remaining work for a complete successor |
| --- | --- | --- |
| G1 | Operator contract | Fix the full wall and bulk action, allowed spurions, kinetic terms, messenger selection and regulator. |
| G2 | Component projection | Derive normalized light and heavy couplings, gravity and neutral fields, projectors and the nonlinear supersymmetric completion. |
| G3 | Global F, D and soft vacuum | Extend the visible bound to coupled backgrounds, additional fields, competing messenger branches and the quantum potential. |
| G4 | Protected weak hierarchy | Explain μ and the weak scale, control soft and Kähler corrections, and verify the global anomaly and inflow conditions. |
| G5 | Gauge quotient and physical phases | Include every gauge, tensor and axion direction, defects, the full determinant and global gluing. |
| G6 | Running and matching | Complete the KK operators and finite thresholds. Test perturbativity, the flavor matrices and higher-loop soft running. |
| G7 | Pole spectrum | Compute self-energies, spectator decays, relic abundances and cosmological stability. |
| G8 | Proton lifetime | Supply one ultraviolet completion with its physical mediators, flavor fit, Wilson coefficients, global geometry and experimental comparison. |

The next stringent stability test is the lower messenger-condensate branch. Its mass can vanish near X=−m₀/(κ N₀), where the integrated-out loop used here ceases to apply. Restore the messenger fields there and test the tunneling path before assigning a vacuum lifetime. The separate problem of selecting a small cosmological constant remains unresolved.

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
