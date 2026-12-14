"""Radiative wall matching, gauge mediation and transverse hidden stability."""

import argparse
import json
from math import log1p
from pathlib import Path

import susy_v144_visible_hidden_matching_audit as previous
import v145_messenger_matching as running
import v145_shifted_vacuum as vacuum
import v145_wall_breaking as breaking


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V145_RADIATIVE_WALL_AND_BREAKING_AUDIT"
OUT_JSON = ROOT / (STEM+".json")
OUT_MD = ROOT / (STEM+".md")
PARENT_CORE = "92453326e131da8a61bc6f0657f2d69e1f9d617382c4bb43f1e58c2c8b2d62bb"
common = previous.common


def coupled_solution(initial):
    fit = initial
    for iteration in range(1,6):
        sector = breaking.breaking_certificate(fit)
        stability = vacuum.stability_certificate(fit,sector)
        b = 48+stability["selected"]["delta_actions"][0]
        if abs(b-fit["spin_action"]) < 1.e-9:
            break
        fit = running.fit(counts=fit["counts"],gm=fit["gm_GeV"],
                          loops=fit["loops_below_M"],spin_action=b)
    else:
        raise ValueError("the shifted vacuum failed the gauge refit")
    if not fit["within_assumed_window"]:
        raise ValueError("the refit requires the unregulated KK tower")
    split = sector["messenger_fractional_split"]
    finite = -max(running.messenger_data()[0])*log1p(-split**2)/12
    return {
        "fit":fit,"breaking":sector,"stability":stability,"iterations":iteration,
        "max_messenger_split_threshold":float(format(finite,".8g")),
        "feedback":"After each minimization feed the shifted Spin(14) action back into the gauge equations. Recompute the three fitted scales, f and both hidden responses. Require the next action change to be below 10^(-9). The split messenger correction to an action is −n_i log(1−x²)/12, from the two scalar masses with x=κ f/messenger². It lies below the numerical matching tolerance and was omitted in the flow.",
    }


def build_report():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name) != digest:
            raise ValueError("a V144 artifact changed: "+name)
    if previous.render_markdown(parent) != previous.OUT_MD.read_text(encoding="utf-8"):
        raise ValueError("the V144 document changed")
    if (parent["terminal_decision"]["finite_6D_matching_unique"]
            or parent["terminal_decision"]["reference_V143_benchmark_matches_visible"]):
        raise ValueError("V144's matching status changed")
    matching = running.matching_certificate(parent)
    solution = coupled_solution(matching["selected_fit"])
    alternate = coupled_solution(matching["comparison_fits"][2])
    paths = [Path(m.__file__) for m in (running,breaking,vacuum)]+[Path(__file__)]
    paths += [ROOT/("test_"+p.name) for p in paths]
    report = {
        "version":"V145","schema":"susy_v145_radiative_wall_and_breaking_v1",
        "parent_core_sha256":PARENT_CORE,"matching":matching,"solution":solution,
        "six_pair_comparison":alternate,
        "terminal_decision":{
            "original_finite_kinetic_term_fixed_by_6D":False,
            "new_wall_spectrum_and_boundary":True,"conditional_radiative_fit":True,
            "original_high_baryon_suppression_stable_in_test":False,
            "selected_reduced_stationary_point_positive":solution["stability"]["selected"]["strict_local_minimum_on_reduced_block"],
            "full_coupled_vacuum_verified":False,"realistic_cosmological_constant":False,
            "closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],"artifact_hashes":{p.name:common.file_sha(p) for p in paths},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    match = report["matching"]
    solution = report["solution"]
    alternate = report["six_pair_comparison"]
    six,seven = match["one_loop_controls"]
    fit = solution["fit"]
    sector = solution["breaking"]
    stability = solution["stability"]
    old,new = stability["baseline"],stability["selected"]
    running_table = "\n".join(
        f'| {name} | {b:.2f} | {n:.2f} | {a:.3f} | {l:.3f} |'
        for name,b,n,a,l in zip(["Normalized hypercharge","Weak","Color"],
            match["original_visible_minus_hidden2"],match["messenger_indices"],
            fit["local_M_difference"],fit["messenger_log_below_M"],strict=True))
    check_table = "\n".join(
        f'| {ratio} | {row["bulk_actions_pre_shift"][1]:.5f} | {row["baryon_min_coefficients"][1]:+.7f} | '
        f'{row["negative_real_directions_in_composite_and_moduli_block"]} |'
        for ratio,row in zip(["M / v₃",10,20,40,100],[old]+stability["mediator_scan"],strict=True))
    return f"""# V145. A radiative wall model and a test of supersymmetry breaking

**The existing spectrum falls short. A new messenger sector can fit the gauge data, but the first supersymmetry-breaking trial makes the hidden vacuum a saddle.** Two extra massive triplet pairs remove the negative directions in the reduced calculation. This result depends on new matter, new interactions and a boundary condition. It leaves a large positive vacuum energy.

## Can the wall generate the required splitting?

{match["original"]} [V144 threshold ledger](SUSY_V144_VISIBLE_HIDDEN_MATCHING_AUDIT.md) · [Orbifold counterterms](https://arxiv.org/abs/hep-ph/0604215)

{match["new_multiplets"]}

{match["boundary"]}

{match["matching"]}

| Gauge factor | Old Δb | Messenger n | Local difference at M | Extra messenger log below M |
| --- | ---: | ---: | ---: | ---: |
{running_table}

All entries in the last two columns are in S=8π²/g² units. They separate the localized matching at M from the running generated by light wall fields. The single large V144 constant is absent in this trial.

{match["flow"]} [Two-loop gauge conventions](https://arxiv.org/abs/hep-ph/9311340)

| Fitted scale | GeV |
| --- | ---: |
| Messenger mass | {fit["messenger_GeV"]:.6g} |
| Unit broken-vector mass M | {fit["M_GeV"]:.6g} |
| Wall matching scale Λw | {fit["wall_GeV"]:.6g} |

The fitted Λw/M is {fit["wall_over_M"]:.4f}. The shared action at Λw is {fit["wall_common_S"]:.4f}. The certificate also varies the gauge-mediation scale and charged singlet count. With eight singlet pairs instead of seven, the fitted wall scale is below the specified heavy window.

The one-loop control for seven pairs gives Λw/M={seven["wall_over_M"]:.3f}, outside the assumed interval (6,30). With six pairs the one-loop and two-loop values are {six["wall_over_M"]:.3f} and {alternate["fit"]["wall_over_M"]:.3f}. Both lie inside that window. The six-pair fit requires running the projected wall model farther above M. There is no calculation of its full ultraviolet range. These variations show substantial matching uncertainty.

## A local source of supersymmetry breaking

{sector["action"]}

{sector["source"]} Use h={sector["h"]}, κ={sector["kappa"]}, m=2√f and ΛG={fit["gm_GeV"]:.5g} GeV. This gives √f={sector["sqrt_f_GeV"]:.5g} GeV. The mechanism uses the O'Raifeartaigh model and ordinary gauge mediation. [O'Raifeartaigh vacua](https://arxiv.org/abs/hep-th/0703196) · [Gauge mediation](https://arxiv.org/abs/hep-ph/9801271)

{sector["CW"]}

At the minimum X={sector["X_GeV"]:.5g} GeV. The two curvature masses are approximately {sector["X_real_imag_mass_GeV"][0]:.4g} and {sector["X_real_imag_mass_GeV"][1]:.4g} GeV. The smallest messenger mass is {sector["lightest_messenger_GeV"]:.5g} GeV, with fractional squared splitting {sector["messenger_fractional_split"]:.4g}.

{sector["limit"]} [Metastability and gaugino masses](https://arxiv.org/abs/0902.0030)

{match["soft"]}

The running bino, wino and gluino masses are {", ".join(f"{x/1000:.3f}" for x in fit["gaugino_GeV"])} TeV in the trial. The five gauge-only scalar estimates are {", ".join(f"{x/1000:.3f}" for x in fit["gauge_only_sfermion_GeV"])} TeV. These depend on the chosen ΛG and spectrum.

## Why a positive modulus Hessian was insufficient

{stability["regime"]} [V143 stabilization assumptions](SUSY_V143_TWO_HIDDEN_SECTOR_STABILIZATION_AUDIT.md) · [Quantum constraints](https://arxiv.org/abs/hep-th/9402044) · [F-term stabilization and uplifting](https://academic.oup.com/ptep/article/2019/9/093B04/5570162)

{stability["potential"]}

{stability["transverse"]}

For M_B=M the two-action and two-phase blocks stay positive. The lighter SU(3) baryon coefficient is {old["baryon_min_coefficients"][1]:.6g}, producing two negative real directions. Here baryons are hidden gauge composites. This test does not imply an instability of ordinary baryonic matter.

## Repair and rematching

{stability["repair"]}

{stability["rematching"]}

| M_B / v₃ | Rematched S_h0 | Lower SU(3) baryon coefficient | Negative real directions |
| --- | ---: | ---: | ---: |
{check_table}

The sign changes near M_B/v₃={stability["first_bracketed_zero_MB_over_v3"]:.3f} in this scan. At fixed fitted scales and M_B=20 v₃, increasing f by a factor of {stability["first_bracketed_zero_f_multiplier"]:.3f} also reaches a zero eigenvalue. This last variation holds the gauge fit fixed to isolate the gravitational response.

{stability["drivers"]}

{solution["feedback"]}

The selected M_B={new["baryon_suppression_GeV"]:.5g} GeV gives **t={new["t"]:.6f} and dimensionless A={new["dimensionless_area"]:.6f}**. The lower SU(3) coefficient is {new["baryon_min_coefficients"][1]:.6g}. The positive energy in the stated convention is about {new["positive_energy_GeV4"]:.4g} GeV⁴. Cancelling that energy would change the stability calculation.

The six-pair comparison repeats the fit, breaking calculation and rematching at the same mediator ratio. Its lower SU(3) baryon coefficient is {alternate["stability"]["selected"]["baryon_min_coefficients"][1]:.6g}. The independent finite-difference test eliminates one diagonal meson per sector, then differentiates in the 34 remaining real composite and action directions. It finds two negative eigenvalues in the seven-pair high-suppression control and none in the repaired example.

## Decision

**G1–G8 remain open.** {stability["limit"]} The next tests are to include a consistent vacuum-energy adjustment in the same supergravity potential, derive the omitted Kähler couplings and follow the heavy wall fields and the supersymmetry-breaking singlet together. The large localized kinetic term has a conditional radiative replacement only within this redesigned effective theory.

Certificate SHA-256 core `{report["core_sha256"]}`.
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    result = build_report()
    if args.write:
        OUT_JSON.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n",encoding="utf-8",newline="\n")
        OUT_MD.write_text(render_markdown(result),encoding="utf-8",newline="\n")
    print(json.dumps({"version":result["version"],"core_sha256":result["core_sha256"],
                      "closed_gates":result["terminal_decision"]["closed_gates"]}))
