"""Match the V143 gauge sectors to visible inputs and stress the vacuum."""

import argparse
import json
from pathlib import Path

import susy_v143_two_hidden_sector_stabilization_audit as previous
import v144_kk_matching as kk
import v144_thresholds as thresholds
import v144_vacuum_response as response
import v144_visible_running as running


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V144_VISIBLE_HIDDEN_MATCHING_AUDIT"
OUT_JSON = ROOT / (STEM+".json")
OUT_MD = ROOT / (STEM+".md")
PARENT_CORE = "c3a9cf71b19b08e7a9fafaca171767a37401b3578adf50f6f584d2227918d3e0"
INPUT_CORE = "07593002755158c96647701da7453b1942114424a5d3aff5318ebb891a2964ae"
common = previous.common


def build_report():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name) != digest:
            raise ValueError("a V143 artifact changed: "+name)
    if previous.render_markdown(parent) != previous.OUT_MD.read_text(encoding="utf-8"):
        raise ValueError("the V143 document changed")
    reference = common.load_bound(running.reference.JSON_PATH,INPUT_CORE)
    script = Path(running.reference.__file__)
    if common.file_sha(script) != reference["source_manifest"]["local_files"][0]["sha256"]:
        raise ValueError("the running inputs changed")
    actions = parent["example"]["actions"]
    if (parent["coupled_wall_trial"]["rank"] != 46 or actions != [48,80]
            or parent["spectrum"]["H_V_T"] != [344,100,1]):
        raise ValueError("the stabilization or spectrum assumptions changed")
    light = running.running_certificate()
    central = light["base"][-1]
    trial = kk.wall_certificate(actions)
    paths = [Path(m.__file__) for m in (kk,thresholds,response,running)]+[Path(__file__)]
    paths += [ROOT/("test_"+p.name) for p in paths]
    report = {
        "version":"V144","schema":"susy_v144_visible_hidden_matching_v1",
        "parent_core_sha256":PARENT_CORE,"running_inputs_core_sha256":INPUT_CORE,
        "projected_thresholds":thresholds.matching_certificate(parent),
        "tower":thresholds.tower_certificate(parent["spectrum"]),
        "finite_determinants":kk.exact_determinants(),
        "visible":light,"benchmark":response.reference_verdict(actions,central),
        "wall_trial":trial,"stability":response.stability_certificate(actions,central,trial),
        "terminal_decision":{
            "logarithmic_thresholds_derived_in_projected_limit":True,
            "finite_6D_matching_unique":False,"reference_V143_benchmark_matches_visible":False,
            "new_visible_wall_term_has_conditional_fit":True,
            "physical_soft_stability_verified":False,"full_vacuum_stabilized":False,"closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],"artifact_hashes":{p.name:common.file_sha(p) for p in paths},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    terms = report["projected_thresholds"]
    tower = report["tower"]
    det = report["finite_determinants"]
    visible = report["visible"]
    control = report["benchmark"]
    central = visible["base"][-1]
    wall = report["wall_trial"]
    fit = wall["trials"][0]
    stable = report["stability"]
    refit = stable["no_wall_new_targets"]
    test = stable["with_new_visible_wall_term"][0]
    soft = test["soft_test"]
    loop = test["visible_gaugino_loop"]
    flow_table = "\n".join(
        f'| {label} | {r["MS_GeV"]:.4g} | {r["M_GeV"]:.5g} | {r["visible_common_action"]:.4f} | '
        f'{r["hidden2_light_action_no_new_terms"]:.4f} |'
        for label,r in zip(("One loop","Two-loop gauge","Two-loop gauge plus top"),visible["base"],strict=True))
    wall_table = "\n".join(
        f'| {r["cutoff_over_first_KK"]} | {r["nonzero_orbits"]} | {r["wall_action"]:.4f} | '
        f'{r["MS_GeV"]:.5g} | {r["M_GeV"]:.5g} | {r["first_unbroken_adjoint_mass_over_KK"]:.4f} |'
        for r in wall["trials"])
    return f"""# V144. Testing the V143 vacuum against the visible gauge couplings

**The V143 benchmark fails the minimal visible matching test.** The same bulk gauge action controls the weak force and the hidden SU(2). With the specified threshold model the visible fit requires a hidden exponent of {control["hidden2_required_by_visible"]:.3f}. The [V143 targets](SUSY_V143_TWO_HIDDEN_SECTOR_STABILIZATION_AUDIT.md) require 48. The mismatch persists under sizable mass variations. A new visible wall term can restore a conditional supersymmetric solution. Its finite coefficient and the physical supersymmetry-breaking potential remain undetermined.

## What the six-dimensional action fixes

{terms["normalization"]} The color-plane convention follows from the [V133 family embedding](v133_chiral_family.py). Use the V143 normalization S_b=2πA(t−1/t), S_h=2πA(t+1/t) for the renormalized common terms in the trial. Universal ultraviolet pieces are absorbed in the matching convention.

{terms["formula"]} Holomorphic and canonical couplings can differ by anomalous rescalings. [Arkani-Hamed and Murayama](https://arxiv.org/abs/hep-th/9707133)

{terms["spectrum"]}

| Logarithmic contribution | U(1)₁ | Weak | Color | Hidden SU(2) | Hidden SU(3) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Total heavy b coefficients | {" | ".join(terms["total_heavy_b"])} |
| L at unit free ratios | {" | ".join(f"{x:.5f}" for x in terms["base_log_C"])} |

The certificate contains every mass multiplier and index. For example, with r_V=1, r_A the orbit dual mass ratio, r_j the six spectator ratios, and d₁,d₂ the hidden doublet mirror ratios, the leading mass products are

    exp(L_hidden2) = 8 rPhi² r_A^10 (product r_j) d₁ d₂ / (2⁴ 4⁴ 5⁶)
    exp(L_hidden3) = product of three triplet spectator and three mirror ratios.

{terms["difference"]}

## How far the tower calculation goes

{tower["domain"]} [V140 mode convention](SUSY_V140_DYNAMICAL_TENSOR_QUANTIZATION_AUDIT.md)

{det["proof"]}

{tower["unfixed"]} See the six-dimensional renormalization examples in [Ghilencea, Lee and Schmidt-Hoberg](https://arxiv.org/abs/hep-ph/0604215) and [Lee](https://arxiv.org/abs/hep-ph/0611196). Their boundary conditions are different. The shell and index calculations here use V143.

## Fit to the visible inputs

{visible["input_control"]} [V66 inputs](SUSY_V66_SPIN11_GM_OVERLAP_UNIFICATION_REPAIR_AUDIT.md) · [PDG electroweak review](https://pdg.lbl.gov/2025/reviews/rpp2025-rev-standard-model.pdf)

{visible["matching"]}

| Running | Fitted MS (GeV) | Fitted M (GeV) | Common S_b | Matched hidden SU(2) exponent |
| --- | ---: | ---: | ---: | ---: |
{flow_table}

{visible["equations"]} [Martin and Vaughn](https://arxiv.org/abs/hep-ph/9311340) · [SM and supersymmetric top coefficients](https://arxiv.org/abs/hep-ph/9402266)

The last row gives a common inverse fine-structure constant of {central["visible_common_inverse_alpha"]:.3f}. The fitted MS is very sensitive to the loop order. The qualitative exponent mismatch is much larger than the difference between these tests.

{control["interpretation"]} With the original tree value 48 and unit free mass ratios the hidden exponent would be {control["effective_hidden2_at_original_inputs"]:.3f}. With the visible fit, keeping the target instead needs δ_weak−δ_hidden2 ≈ {control["visible_minus_hidden_delta_needed_at_fixed_target"]:.3f} at the reference weak coupling.

{control["bound"]} The hidden exponent is bounded between {control["one_loop_bounded_hidden2_action"][0]:.2f} and {control["one_loop_bounded_hidden2_action"][1]:.2f}.

## Two ways to change the inputs

### 1. Move the hidden target scales

{stable["no_wall"]} This trial gives A={refit["area"]:.4f}, v₂={refit["v2_GeV"]*1000:.3f} MeV and v₃={refit["v3_GeV"]*1000:.3f} MeV. The smaller scale is only {refit["lower_strong_scale_over_visible_MS"]:.3g} times the assumed visible supersymmetry threshold.

### 2. Keep the original targets with a new visible kinetic term

{wall["deformation"]} The common mass ratio is {wall["mass_ratio"]:.6f}. This sets both logarithmic hidden matching factors to one.

{det["kinetic"]}

{wall["convention"]}

| Cutoff / KK gap | Orbits | Wall action δ | MS (GeV) | M (GeV) | Shifted adjoint gap / KK gap |
| --- | ---: | ---: | ---: | ---: | ---: |
{wall_table}

In the first trial the extra contribution to 1/g² is {fit["wall_inverse_g_squared"]:.4f}, or {fit["relative_wall_kinetic"]:.2f} times the assumed common bulk kinetic coefficient. It is a leading input. With t=2 and A=16/π, the two strong scales are {test["v2_GeV"]:.4g} and {test["v3_GeV"]:.4g} GeV.

{wall["cutoff_test"]}

## What remains stable

{stable["rank"]}

{stable["soft_assumptions"]}

{loop["assumptions"]} [One-loop effective potential conventions](https://arxiv.org/abs/hep-ph/0111209)

{loop["calculation"]} For the first wall fit the stationary point moves by δS_b ≈ {loop["delta_S_b"]} and the fractional curvature change is +{loop["curvature_change_fraction"]}. The limited correction leaves the minimum intact. Other soft couplings, vacuum counterterms and gravity can dominate this effect.

{stable["stress"]} For the first wall trial the smaller curvature scale is {soft["static_curvature_scales_GeV"][0]:.2f} GeV. A negative curvature contribution of magnitude {soft["critical_negative_mass_squared_in_MS_units"]:.4f} MS² would erase it under those assumptions. This example shows why the supersymmetric rank test alone is insufficient.

**G1–G8 remain open.** The minimal matching rules out retaining the benchmark in the tested limit. To evaluate the new wall option one needs the localized gauge kinetic functions, the regulated spectrum and the couplings transmitting supersymmetry breaking. The fits above neither predict the measured couplings nor establish the full vacuum.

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
