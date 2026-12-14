"""V146. Cancel the V145 energy in a local 4D supergravity completion."""

import argparse
import json
from math import sqrt
from pathlib import Path

import susy_v145_radiative_wall_and_breaking_audit as previous
import v146_minkowski as stationary
import v146_supergravity as gravity
import v146_vacuum_checks as checks


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V146_SUPERGRAVITY_CANCELLATION_AUDIT"
OUT_JSON = ROOT / (STEM+".json")
OUT_MD = ROOT / (STEM+".md")
PARENT_CORE = "64d6af878c40c403aa5149b45114d8b560ec500124ca2a22296940297fbf99fa"
common = previous.common


def inputs():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name) != digest:
            raise ValueError("a V145 artifact changed: "+name)
    if previous.render_markdown(parent) != previous.OUT_MD.read_text(encoding="utf-8"):
        raise ValueError("the V145 document changed")
    if not parent["terminal_decision"]["selected_reduced_stationary_point_positive"]:
        raise ValueError("the selected V145 branch changed")
    return parent


def build_report():
    parent = inputs()
    original = parent["solution"]
    plain = checks.check_solution(original,0)
    centered = checks.check_solution(original,1)
    six = checks.check_solution(parent["six_pair_comparison"],1)
    no_pair = checks.check_solution(original,1,mediator_ratio=None)
    if (plain["both_driver_masses_below_strong_scales"]
            or not all(row["positive_zero_negative"]==[94,0,0] and row["both_driver_masses_below_strong_scales"]
                       for row in (centered,six,no_pair))):
        raise ValueError("the domain or the stationary-point classification changed")
    paths = [Path(module.__file__) for module in (gravity,stationary,checks)]+[Path(__file__)]
    paths += [ROOT/("test_"+path.name) for path in paths]
    report = {
        "version":"V146","schema":"susy_v146_supergravity_cancellation_v1",
        "parent_core_sha256":PARENT_CORE,
        "baseline_V145_energy_GeV4":original["stability"]["selected"]["positive_energy_GeV4"],
        "logarithmic":plain,"centered":centered,"six_pairs_centered":six,
        "without_baryon_mediators_centered":no_pair,
        "slope_control":checks.slope_check(original),
        "slope_variations":[checks.check_solution(original,a,detail=False)
                            for a in ("0.99999","0.999999","0.9999999")],
        "joint_refit":checks.refit(original),
        "terminal_decision":{
            "new_effective_supergravity_inputs":True,
            "plain_log_completion_within_small_source_regime":False,
            "conditional_zero_energy_and_positive_projected_hessian":True,
            "derived_cosmological_constant":False,"full_compact_vacuum_verified":False,
            "closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],
        "artifact_hashes":{p.name:common.file_sha(p) for p in paths},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    old,new = report["logarithmic"],report["centered"]
    sense = report["slope_control"]
    refit = report["joint_refit"]
    other = report["without_baryon_mediators_centered"]
    rows = [("Logarithmic",old),("Centered",new),
            ("Centered, six messenger pairs",report["six_pairs_centered"]),
            ("Centered, no extra baryon mediators",other)]
    table = "\n".join(
        f'| {label} | {r["driver_abs_over_strong_scales"][1]:.4g} | '
        f'{sqrt(r["smallest_mass_squared_GeV2"]):.5g} | {r["positive_zero_negative"][2]} |'
        for label,r in rows)
    low,high = sense["alpha_at_unit_SU3_mass_ratio"]
    return f"""# V146. Cancelling the vacuum energy and checking stability

**A tuned zero-energy local minimum exists in one explicit four-dimensional completion.** All 94 real scalar modes included in its mass matrix have positive curvature. The original logarithmic Kähler potential gives an unreliable result because a hidden quark mass leaves the small-source regime. Recovering a controlled local calculation requires an additional Kähler assumption. Both the coefficient cancelling the energy and the Kähler slope need tuning.

## Adding the cancellation to the action

The [V145 seven-pair example](SUSY_V145_RADIATIVE_WALL_AND_BREAKING_AUDIT.md) had positive energy {report["baseline_V145_energy_GeV4"]:.4g} GeV⁴. Keep its supersymmetry-breaking source f, messenger sector and hidden target scales. Use the reduced Planck normalization F=2.435×10¹⁸ GeV. In dimensionless field coordinates put k=K/F² and w=W/(f F). The scalar potential retained here is

    V/f² = exp(k) [ Σ k^(i bar j) (w_i+k_i w) conjugate(w_j+k_j w)
                     −3 |w|² + ΔCW ].

This is the ordinary N=1 supergravity F-term formula with a local loop correction. [Supergravity potential and Kähler transformations, §2](https://arxiv.org/abs/1408.6521)

The V138 wall superpotential has spin-normal weight two. A field-independent coefficient alone would not carry that charge. Use the existing weight-two field P₀=X₊ at the Higgs site and add W★ P₀/M in physical units, where M is the V145 unit vector mass. Solve for c=W★/(f F) along with the fields. This is a new allowed linear term. Its derivative contributes to the wall F terms. No field-independent negative energy was subtracted.

### Specified completion

Use offsets z from the two real chiral coordinates Z₀=((S_h0+S_b0)/2,(S_h0−S_b0)/4). Take the following moduli Kähler potential, with r_j=Re z_j/Z₀ⱼ.

    k_mod = Σ [−log(1+r_j) + α r_j].

The metric is unchanged by the linear term. The physical model changes because w is held fixed. A Kähler transformation would transform w as well. α=0 is the logarithmic control. At α=1 the moduli Kähler gradient vanishes at the reference point. This centering is an added hypothesis. There is no six-dimensional derivation of α here.

The twelve wall fields P,N,Y,S denote the two breaking fields, product drivers and neutral spectators of [V141](SUSY_V141_DYNAMICAL_STRING_AND_VACUUM_AUDIT.md), divided by M. Their k is (M/F)² times the sum of squared magnitudes minus six inside that factor. Use the normalized holomorphic wall interaction of [V143](SUSY_V143_TWO_HIDDEN_SECTOR_STABILIZATION_AUDIT.md) multiplied by M³, with coefficients frozen in this chart. For each cyclic link i to j=i+1 it is

    Y_i(P_i N_i−1) + P_i S_i²/2 + S_i P_i(1−P_i P_j²).

Use the two V143 threshold monomials C₂=P₀² N₀¹⁴ N₁² N₂² and C₃=N₀⁸ N₁⁵ N₂⁵. On the symmetric branch let ρ_n=[C_n exp(q_n·z)]^(1/n), with q₂=(−1,2), q₃=(−1,−2) and n=2,3. These roots are local branches near unity. Canonically normalized trace drivers d_n in Planck units contribute √n (v_n²/f) d_n (ρ_n−1) to w. All driver metrics are canonical. Use the local flat metric (v_n/F)² per dimensionless traceless meson or baryon coordinate. These are modeling choices for a strongly coupled sector.

Use x=X/√f, k_X=|x|² f/F² and w_X=x √f/F for the breaking singlet contributions. Retain V145's one-loop potential divided by f² relative to its fixed reference value, including the change of messenger mass with x and N₀. Use exp(k) times this correction as an effective prescription. The loop omits subleading effects from the N auxiliary field and supergravity splittings. Heavy O'Raifeartaigh fields and messengers are integrated out. Their masses and the unknown higher-loop terms can renormalize the cancellation.

## Numerical and physical tests

The solver first relaxes the heavy F terms, then solves the 17 real stationarity equations and the zero-energy equation together. Reality of the parameters makes the imaginary gradients vanish on this branch. Flavor symmetry and paired zero baryons give vanishing first derivatives in the other channels. The code checks their quadratic terms separately. At zero energy and zero gradient the Hessian of the bracket above needs only the positive exp(k) prefactor. The kinetic metric is included before diagonalization.

| Calculation | SU(3) induced quark mass / v₃ | Lightest formal mass (GeV) | Negative real modes |
| --- | ---: | ---: | ---: |
{table}

There are 17 complex fields in the coupled block, including two moduli, two trace drivers, X and twelve wall fields. In each hidden sector there are n²−1 traceless mesons, two baryons and a driver for each. This adds 30 complex fields. The 47 complex fields give 94 real modes. The reported masses depend on the chosen local metric.

To quadratic order the quantum constraint with traceless fluctuation T and baryons b, btilde gives a common diagonal correction η with

    n η = tr(T²)/(2ρ_n) + b btilde / ρ_n^(n−1).

This term in the trace-driver superpotential and its derivatives are included. The two baryon mixings use coefficients 1 and v₃/M_B, with M_B=20 v₃ in the principal run. Independent derivatives of the unexpanded determinant constraint and of the complex scalar potential check the mass blocks. The positive baryon result without the two extra V145 mediators applies to the new centered cancellation only. It leaves the V145 positive-energy instability intact in its own regime.

### The domain check matters

With α=0 the diagonal SU(3) driver gives a quark mass of magnitude {abs(old["diagonal_driver_GeV"][1]):.5g} GeV. This exceeds the projected wall scale M and is {old["driver_abs_over_strong_scales"][1]:.4g} times v₃. The numerical Hessian at that point cannot establish a reliable vacuum for the assumed small-source theory. The shift arises because the Kähler derivative multiplies the large superpotential needed for cancellation.

With α=1 the induced SU(3) mass falls to {abs(new["diagonal_driver_GeV"][1]):.5g} GeV. The shifted solution has **t={new["t"]:.7f} and A={new["dimensionless_area"]:.7f}**, a gravitino mass of {new["gravitino_mass_GeV"]:.5g} GeV and a lightest included scalar mass of {sqrt(new["smallest_mass_squared_GeV2"]):.5g} GeV. The peak wall displacement is {new["peak_wall_shift_in_wall_units"]:.3g} in wall units.

{sense["scope"]} The unit-mass-ratio crossings are at α≈{low:.10f} and {high:.10f}. A ten-percent ratio corresponds locally to |α−1|≈{sense["one_tenth_scale_estimated_half_width"]:.3g}. The centering is highly sensitive to microscopic Kähler corrections.

### Precision of the cancellation

The centered seven-pair run gives W★≈{new["W_star_GeV3"]:.6g} GeV³. With 145-digit arithmetic the reported absolute energy residual is below 10⁻⁵⁰ GeV⁴ for the stored input model. Changing c by ±10⁻⁹⁰ relative at the stationary fields brackets zero with opposite signs. The certificate stores the normalized coefficient at high precision for reproduction. This numerical precision is unrelated to the accuracy of the input couplings.

The local absolute derivative |dV/d log c| is {new["absolute_dV_dlog_c_GeV4"]:.4g} GeV⁴. Choosing 10⁻⁴⁷ GeV⁴ as an illustrative energy tolerance would require relative control at about {new["relative_precision_for_illustrative_1e_minus_47_GeV4"]:.3g}. The adjustment supplies no explanation for such accuracy. A change of loop prescription or new sector requires retuning.

### Gauge consistency check

The fixed-input centered run shifts the largest V145 gauge-action residual to {new["matching_drift"]["max_visible_action_residual"]:.4g}. {refit["scope"]} The refit changes the bare messenger mass by {refit["bare_mass_adjustment_GeV"]:.4g} GeV and leaves a maximum residual of {refit["centered_solution"]["matching_drift"]["max_visible_action_residual"]:.3g}. All 94 included eigenvalues remain positive after the refit.

## Decision

**G1–G8 remain open.** This is a local, tuned supergravity solution. It does not prove a stable compact vacuum, a realistic cosmological constant, a long tunneling lifetime or stability of the visible Higgs and matter scalars. The strongest next test is to derive the moduli Kähler slope and its radiative corrections from the same compactification, then check whether the small-source region survives without adjusting that slope by hand.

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
