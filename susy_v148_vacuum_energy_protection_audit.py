"""V148. Test the two bulk and wall volume constraints and their quantization."""

import argparse
import json
from pathlib import Path

import susy_v147_kahler_symmetry_and_stability_audit as previous
import v148_checks as checks
import v148_fixed_vacuum as stationary
import v148_top_forms as forms


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V148_VACUUM_ENERGY_PROTECTION_AUDIT"
OUT_JSON = ROOT / (STEM+".json")
OUT_MD = ROOT / (STEM+".md")
PARENT_CORE = "ef444b2337f5e4a2d91c2c001836c9c690e5ad1a9387dd40772ff83568102acc"
common = previous.common


def inputs():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name)!=digest:
            raise ValueError("changed V147 artifact "+name)
    if previous.render_markdown(parent)!=previous.OUT_MD.read_text(encoding="utf-8"):
        raise ValueError("changed V147 report")
    if (parent["terminal_decision"]["radiatively_protected_vacuum_energy"]
            or parent["quark_threshold"]["vacuum"]["positive_zero_negative"]!=[64,0,0]):
        raise ValueError("V147 baseline changed")
    return parent


def build_report():
    parent = inputs()
    old = parent["quark_threshold"]
    inp = checks.refit(old)
    main = checks.dual(inp,detail=True)
    momenta = main["compact"]["ordinary_nearest_momenta"]
    paths = [Path(module.__file__) for module in (stationary,forms,checks)]+[Path(__file__)]
    paths += [ROOT/("test_"+p.name) for p in paths]
    report = {
        "version":"V148","schema":"susy_v148_vacuum_energy_protection_v1",
        "parent_core_sha256":PARENT_CORE,"descent":forms.topology(),
        "refitted_inputs":inp,
        "relative_f_change":inp["breaking"]["f_GeV2"]/old["breaking"]["f_GeV2"]-1,
        "bare_mass_change_GeV":inp["breaking"]["bare_mass_GeV"]-old["breaking"]["bare_mass_GeV"],
        "equal_flux":main,"one_volume":[checks.one_volume(inp,p) for p in ("1",".5","0")],
        "other_c":[checks.dual(inp,c=x) for x in (".25","1")],
        "flux_probes":[checks.dual(inp,ratio=r) for r in (".9999","1.0001")],
        "log_scale":checks.dual(inp,log_scale=1),
        "V147_subtraction":checks.dual(inp,subtract=True),
        "nearest_momentum":checks.fixed_momenta(inp,*momenta),
        "nearest_momentum_log_scale":checks.fixed_momenta(inp,*momenta,log_scale=1),
        "zero_momentum":checks.fixed_momenta(inp,0,0),
        "terminal_decision":{
            "conditional_continuous_cancellation_at_fixed_c":True,
            "two_local_volume_shifts_absorbed_in_fixed_history_ensemble":True,
            "positive_local_scalar_hessian_in_continuous_example":True,
            "fixed_compact_momenta_screen_generic_shifts":False,
            "new_top_forms_derived_from_parent":False,
            "complete_KK_splittings_computed":False,
            "radiatively_protected_vacuum_energy":False,
            "cosmological_constant_problem_solved":False,
            "full_compact_vacuum_verified":False,"closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],
        "artifact_hashes":{p.name:common.file_sha(p) for p in paths},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    r = report["equal_flux"]
    tower,q = r["tower"],r["compact"]
    compact = report["nearest_momentum"]
    comp_loop = report["nearest_momentum_log_scale"]
    zero = report["zero_momentum"]
    a,b = r["instability"]
    rows = [("Full frozen loop",r),("V147 subtraction",report["V147_subtraction"]),
            ("Unit change of log Q",report["log_scale"])]
    rows.extend(("Change c",x) for x in report["other_c"])
    rows.extend(("Change volume ratio",x) for x in report["flux_probes"])
    table = "\n".join(
        f'| {name} | {row["c"]:g} | {row["volume_ratio"]:g} | {row["wall_over_f_squared"]:.6g} | '
        f'{row["bulk_over_f_squared"]:.6g} | {row["lightest_mass_GeV"]:.4f} | '
        f'{row["gauge"]["max_visible_action_residual"]:.3g} |' for name,row in rows)
    single = report["one_volume"]
    return f"""# V148. Can quantum vacuum energy be screened?

**The proposed bulk and wall constraints work with continuous auxiliary variables. Quantizing them as compact gauge fields exposes a missing physical condition.** In the continuous example the superpotential coefficient is fixed at c=1/2. All 64 local scalar masses squared are positive, with the lightest mass {r["lightest_mass_GeV"]:.3f} GeV. The comparison in the nearest integer momentum sector also has positive scalar masses squared, but its vacuum energy is {compact["vacuum_energy_GeV4"]:.4g} GeV⁴. A stable scalar potential alone cannot protect the cosmological constant.

## Which operators need protection?

Keep the [V147 massive hidden branch](SUSY_V147_KAHLER_SYMMETRY_AND_STABILITY_AUDIT.md), the heavy partner mixing μ=v₃, its quark kinetic correction and the first logarithm for the wall current. Set both linear Kähler slopes to zero. Write V₀=f² exp(k) U for the retained supergravity potential. Here f has mass dimension two, k=K/F² and F is the reduced Planck mass. Restore the finite [V145 Coleman-Weinberg term](SUSY_V145_RADIATIVE_WALL_AND_BREAKING_AUDIT.md) without the V147 reference subtraction. The earlier 84-digit choice of c is not used as a solution or an initial condition.

In the unwarped Einstein metric let a=A/A₀ and ds₆²=a⁻¹ ds₄²+a ds²_ref. In the V147 coordinate convention exp(k)=a⁻². The six-dimensional volume measure supplies a⁻¹ after internal integration. The induced four-dimensional wall measure supplies a⁻². Absorb the reference internal area into the bulk coefficient. The two potentially independent vacuum terms in four-dimensional units are

    B_b = exp(k/2),    B_w = exp(k),
    V = V₀ + f² [l_b B_b + l_w B_w].

They have different scalar gradients. One coefficient can neutralize a constant in its own measure. For a single weight B=exp(p k), a flat stationary point must solve ∂(V₀/B)=0 and then l=−V₀/(f² B). The separate p=1, 1/2 and 0 controls give first modulus offsets {single[0]["z_offsets"][0]:.4g}, {single[1]["z_offsets"][0]:.4g} and {single[2]["z_offsets"][0]:.4g}. Merely canceling the value of V₀ at the old fields would miss this response.

## New microscopic hypothesis and its limitations

Consider a real, dimensionless scalar l_b paired with a five-form potential in the bulk and l_w paired with a three-form potential on a wall. Each top form is first order. On the product, the component of the five-form with two internal legs supplies a four-dimensional three-form. Use a further topological pair for a curvature constraint. None of these new fields follows from the existing pair of two-form tensors. The construction is a proposed bosonic extension. It lacks a derivation from the six-dimensional supersymmetric theory.

This tests a variant of [local vacuum energy sequestering](https://arxiv.org/abs/1505.01492) and its [Euler-density extension](https://arxiv.org/abs/1606.04958). In four-dimensional notation add the following terms to the Einstein and matter action

    ∫ dvol [−f² (l_b B_b + l_w B_w) + θ G]
      + ∫ (l_b F_b + l_w F_w + θ F_E),
    G = Riemann² − 4 Ricci² + R².

The F_i are four-form field strengths with dimensionless integrals. The normalizations of the topological couplings, their linearity and the choice of boundary data are extra assumptions. In particular linear couplings constrain the spacetime volumes. General nonlinear variants have different responses. We assume fixed integrated forms, neglect boundary variations in the local equations and take f as a fixed reference scale within each model.

There is a concrete distinction between two ways of obtaining θ G. For the normalized six-dimensional Euler class on a product, internal integration multiplies the four-dimensional Euler class by the Euler number of the internal space. The ordinary invariant smooth-cover integral gives χ(T²)/3=0. On the underlying sphere of the [V139 branched construction](SUSY_V139_BRANCHED_TENSOR_RESPONSE_AUDIT.md) the three deficits give 3(1−1/3)=2. Thus 16π² θ times the normalized six-dimensional Euler integral reproduces θ G in the coarse product prescription, since e₄=G dvol/(32π²). Adopting this coupling entails the localized contribution or a smoothing. Smooth-cover bulk terms alone do not give it. This argument concerns the Euler density of degree six, distinct from a six-dimensional curvature-squared term.

The three form equations make l_b, l_w and θ constant. In the continuous variation their scalar equations give

    F_b = f² B_b dvol,   F_w = f² B_w dvol,   F_E = −G dvol.

At constant fields the ratio ξ=∫F_w/∫F_b=exp(k/2) fixes the area. Select equal positive volume fluxes and ∫F_E=0 in a finite-volume treatment. For a maximally symmetric metric G=R²/6. In this restricted sector the curvature constraint requires R=0, and the Einstein equation then requires V=0. A flat Euclidean four-torus is compatible with these integrated conditions. On a closed manifold the integrated Euler density is topological. A zero Euler number alone cannot enforce local flatness for general metrics. This is neither a dynamical choice of the boundary sector nor a calculation of the cosmological evolution of an infinite universe.

### What the cancellation actually protects

At specified integrated flux, a constant addition f² δ_i B_i can be removed by translating l_i by −δ_i. For a continuous, translation-invariant auxiliary integral with no other dependence on l_i, the action changes only by −δ_i ∫F_i. It is an overall phase of a Lorentzian amplitude with fixed history flux. Normalized observables in that ensemble are unchanged. This identity applies to arbitrary magnitudes of these two operators. It does not remove a generic scalar function, determine the boundary data or guarantee that the ultraviolet completion preserves this form of the action. See also the discussion of [radiative dressing of the constraints](https://arxiv.org/abs/2007.07058).

Numerically, the continuous example tolerates separate shifts of ±{abs(r["local_shifts"][0]["shift_GeV4"]):.4g} GeV⁴ in the bulk and wall tests. The compensated gradient and Hessian are unchanged within the high-precision checks. This verifies a change of variables in the projected action. It does not compute the coefficients of those large shifts from a physical cutoff.

## Re-solving the fields and masses

In a homogeneous background let h be the k derivative of the extra terms after dividing V by f² exp(k). With only the two volume terms, solve

    ∂U + h ∂k = 0,    k = 2 log ξ,
    l_b = −2h exp(k/2),     l_w = −U + 2h.

The solver varies 17 real fields and h. The CP-odd first derivatives vanish by reality. It holds c fixed throughout. The local mass calculation freezes the solved l_i, since a nonzero-momentum fluctuation cannot adjust a global integration constant. It retains the full non-diagonal kinetic metric, the two CP blocks, and 15 complex transverse drivers. A homogeneous constrained zero mode and the new global variables are not additional propagating scalars. The result concerns local scalar stability in the Einstein theory. Gravitational perturbations and the full compact spectrum are outside this test.

The uncompensated energy at the main stationary fields is {r["raw_energy_GeV4"]:.5g} GeV⁴. With 150-digit arithmetic the residual after continuous compensation is below 10⁻⁵⁰ GeV⁴. To reproduce the old messenger threshold and leading mediation scale, the bare messenger mass changes by {report["bare_mass_change_GeV"]:.5g} GeV and f changes by {report["relative_f_change"]:.4g} relative. These are visible-sector matching adjustments. None of the additional probes refits those inputs.

| Calculation | c | ξ | l_w | l_b | Minimum mass (GeV) | Gauge action residual |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{table}

Every row has 64 positive real modes. The central point passes the previous numerical gauge tolerance of 10⁻⁷. Some stability probes exceed it. Changing the flux ratio by 10⁻⁴ requires substantially larger compensators, so the equal-volume example is an important assumption.

At fixed couplings, the squared-mass supertrace of the split O'Raifeartaigh and messenger blocks gives

    ∂V₀/∂log Q = −f² exp(k) r₁ [h_Y² + 53 κ² |N₀|²]/(16π²).

Here r₁ is the first matter-corrected logarithm argument and h_Y is the O'Raifeartaigh Yukawa. The derivative at the reference point is {r["CW_log_change_at_old_fields_GeV4"]:.5g} GeV⁴. Its wall-field dependence is outside a constant bulk or wall tension. The changed-log row solves the fields again. This is a renormalization sensitivity test at fixed input couplings. A physical scale variation would require running couplings and counterterms in the same scheme.

## The compact quantum test

Winding of a history and momentum of a quantum state are different data. On a compact spatial slice let each volume three-form have a holonomy a_i of period 2π. In units with ℏ=1 the first-order Lagrangian contains l_i da_i/dt. With periodic wavefunctions and no angle offsets the conjugate l_i are integers. The transformation multiplying a wavefunction by exp(i δ_i a_i) is single-valued only for integer δ_i. A single winding amplitude can acquire the phase above. A sum over windings or a specified momentum state does not share the continuous shift symmetry. This is a direct rotor calculation for the trial topological terms. [Four-form flux quantization](https://arxiv.org/abs/hep-th/0004134) gives related context for kinetic four-form models.

As an independent comparison fix the volume momenta and Euler momentum, drop the continuous variations of their conjugate momenta, and solve the full scalar equations ∂V=0 without imposing zero energy. In this comparison the Euler term has a constant coefficient and the ordinary Einstein equation gives R=4V/F².

| Fixed (wall, bulk) momenta | Energy (GeV⁴) | R (GeV²) | Lightest mass (GeV) |
| --- | ---: | ---: | ---: |
| (0, 0) | {zero["vacuum_energy_GeV4"]:.5g} | {zero["scalar_curvature_GeV2"]:.5g} | {zero["lightest_mass_GeV"]:.4f} |
| (−1, 0), nearest componentwise | {compact["vacuum_energy_GeV4"]:.5g} | {compact["scalar_curvature_GeV2"]:.5g} | {compact["lightest_mass_GeV"]:.4f} |
| (−1, 0), changed log Q | {comp_loop["vacuum_energy_GeV4"]:.5g} | {comp_loop["scalar_curvature_GeV2"]:.5g} | {comp_loop["lightest_mass_GeV"]:.4f} |

There is a more general obstruction than these three examples. At a differentiable stationary branch in any fixed sector, dV_min/dρ_i=B_i for an additive shift ρ_i B_i. The implicit field response multiplies the vanishing scalar gradient. Both B_i are positive at finite area. Scalar relaxation cannot protect the energy against arbitrary continuous tension shifts in such a sector. This statement makes no assumption about which integer pair is chosen.

**A finer grid still needs a selection mechanism.** Try L three-forms per volume with integer momenta p₀=3 l₀ and p_j=3 l_j−l_(j−1) for 1≤j<L. Only the last coordinate couples to the tension. Recursion gives a grid of spacing 3^(−L) there. For the chosen energy unit f²={q["assumed_volume_unit_GeV4"]:.4g} GeV⁴, independent rounding of both coefficients at ξ=1 has a combined error bounded by {q["independent_rounding_bound_GeV4"]:.4g} GeV⁴ at L={q["sufficient_chain_length_per_volume"]}. This is a sufficient resolution at the original fields, not an optimized count of sectors. A uniform tension shift comparable in size to the log test would require about {q["number_of_end_steps_for_shift"]:.3g} grid steps. No transition or state-selection law producing that adjustment has been derived.

## A falsifiable stability limit from the extra dimensions

A correction f² D exp(q k) with a third power q changes the local curvature even when both volume coefficients readjust. At fixed ξ and fixed h, write z=exp(k). The shifted solution is

    l_b = 2 √z [(q−1) D z^(q−1) − h],
    l_w = −U + 2h − (2q−1) D z^(q−1).

The background value and first derivative cancel as before. For g=∂k and H₀ the original real-coordinate Hessian of V/f² at frozen coefficients, the remaining change is exactly

    H − H₀ = (q−1)(q−1/2) D z^q g gᵀ.

It vanishes for both local volumes. At a CP-real scalar point the linear k derivative has no imaginary or transverse component, so this is a rank-one update of the coupled real block. If H₀ is positive, its first zero lies at D_crit=−1/[(q−1)(q−1/2) z^q gᵀ H₀⁻¹ g]. Direct diagonalization at 99% and 101% of each threshold gives 64 positive modes followed by 63 positive and one negative mode.

| Power q | Critical D | Critical energy coefficient (GeV⁴) |
| ---: | ---: | ---: |
| 2 | {a["critical_D"]:.7g} | {a["critical_coefficient_GeV4"]:.5g} |
| 3/2 | {b["critical_D"]:.7g} | {b["critical_coefficient_GeV4"]:.5g} |

This is a static sign test. It does not establish a decay rate. Corrections that depend on additional fields require more than this rank-one analysis.

### Winding contribution and a soft-splitting diagnostic

Keep V145's trial first KK mass 30 M. The reference side is L₀=4π/(√3 m_KK). The proper side scales as √a and the wall Einstein measure as a⁻². The [V140 massless tensor energy](SUSY_V140_DYNAMICAL_TENSOR_QUANTIZATION_AUDIT.md) therefore has q=2 and D=−8 ζ(3)/(27 L₀⁴ f²)={tower["tensor_only_D"]:.4g}. A negative uncanceled fraction larger than {tower["maximum_fraction_of_negative_tensor"]:.3g} of this isolated term would cross the threshold. This is a warning about an incomplete tower sum. The isolated tensor contribution is not the total correction. At equal spectra supersymmetric partners cancel the nonzero-mode determinant term by term.

For a controlled small-mass expansion, take a uniform six-dimensional proper mass for each tower, trivial translations, and no wall mixing. Poisson resummation with the zero winding removed gives a first mass correction proportional to m²/L² before the Einstein rescaling. The proper-time derivative inserts a factor L² Q/8 relative to the magnitude of each massless winding integral, Q=u²−uv+v² for integer winding numbers u,v. Divide a scalar cover tower by three for the nonzero orbits of the quotient. In the common lattice convention the resulting q=3/2 coefficient is

    D = [√3/(48 π³)] Σ' Q⁻² STr(m_proper²) / (L₀² f²).

The sum is 6 ζ(2) L(2,χ₋₃)={tower["hexagonal_sum_at_two"]:.9g}. A direct partial sum with a tail bound checks its normalization. The expression describes the finite winding term. Local and fixed-point pieces require separate matching. See [Casimir energies on six-dimensional orbifolds](https://arxiv.org/abs/hep-th/0506164).

Counting the [V143 bulk multiplets](SUSY_V143_TWO_HIDDEN_SECTOR_STABILIZATION_AUDIT.md) gives 4(344+100+1)+12={tower["real_polarizations_per_statistics"]} polarizations of each statistics in the unbroken bulk. In an adverse diagnostic distributing a negative supertrace equally over that count, the critical square root of −STr(m²)/{tower["real_polarizations_per_statistics"]} is {tower["critical_rms_for_negative_supertrace_GeV"]/1000:.3f} TeV. The lowest coupled real mass squared is {tower["uniform_adverse_probes"][0]["min_real_coupled_mass_squared_GeV2"]:.4g} GeV² at 20 TeV and {tower["uniform_adverse_probes"][1]["min_real_coupled_mass_squared_GeV2"]:.4g} GeV² at 21 TeV. These are illustrative splittings. Visible gaugino masses are not a measurement of the bulk supertrace. A localized breaking source changes wavefunctions and the full determinant.

## Decision

**G1–G8 remain open.** There is a conditional continuous-volume mechanism and a quantitative instability test. In the compact fixed-momentum comparison, the required protection fails even after relaxing the fields. The full interacting quantum vacuum remains undetermined. The proposed topological sector, its supersymmetric completion, the quantum boundary state, the complete tower determinant and the visible scalar vacuum still require independent justification.

The next decisive calculation is the signed, area-dependent determinant with the actual localized supersymmetry-breaking boundary interactions. Its curvature can be tested against the rank-one limit where applicable. A microscopic state-selection law or a justified fixed-history prescription is a separate requirement for the cancellation.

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
