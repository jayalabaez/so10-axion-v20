"""A local even-U response on the marked V138 cyclic quotients."""

import argparse
import json
from pathlib import Path

import susy_v138_hexagonal_singlet_redesign_audit as previous
import v139_branched_tensor as tensor
import v139_hexagonal_eta as fermions


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V139_BRANCHED_TENSOR_RESPONSE_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
PARENT_CORE = "f0e03cdbc5265d65635ff96572fa49185d63197fe4082efd53df63cdb361a7f2"
common = previous.common


def load_parent():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name) != digest:
            raise ValueError("V138 artifact changed: "+name)
    if previous.render_markdown(parent) != previous.OUT_MD.read_text(encoding="utf-8"):
        raise ValueError("V138 document changed")
    if (parent["smooth_compensator"]["beta_and_gamma_mod_three"] != [[2,2,1,1]]
            or parent["tensor_source"]["after_localized_shift"] != ["0","0"]
            or parent["wall_sector"]["sum_at_each_of_three_sites"] != "0"
            or parent["connected_wall_test"]["Omega5_spin_BSpinc11_times_BU1"] != 0):
        raise ValueError("the branch, fixed source or wall hypotheses changed")
    return parent


def build_report():
    parent = load_parent()
    torsion = tensor.torsion_certificate()
    eta = fermions.build_eta_comparison(parent)
    if torsion["turns_for_j_0_1_2"] != eta["mixed_lens_fermion_turns"]:
        raise ValueError("the mixed lens calculation did not agree with the coarse cup")
    paths = [Path(module.__file__) for module in (tensor,fermions)] + [Path(__file__)]
    paths += [ROOT/("test_"+path.name) for path in paths]
    report = {
        "version":"V139","schema":"susy_v139_branched_tensor_response_v1",
        "parent_core_sha256":PARENT_CORE,
        "branched_descent":tensor.branched_descent(),
        "differential_response":tensor.transgression_check(),
        "unrestricted_flux_test":tensor.flux_obstruction(),
        "torsion_probe":torsion,
        "projected_eta":eta,
        "magnetic_balance":tensor.magnetic_balance(),
        "coarse_kernel_control":tensor.coarse_kernel_control(),
        "terminal_decision":{
            "local_even_U_background_response_for_coarse_integral_fields":True,
            "V138_cap_comparison_on_common_domain":True,
            "unrestricted_divided_cup_passes":False,
            "dynamical_self_dual_tensor_measure_constructed":False,
            "rigid_flat_directions":parent["wall_sector"]["wall_masses"]["extra_rigid_flat_chiral_directions_on_three_sites"],
            "closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],
        "artifact_hashes":{path.name:common.file_sha(path) for path in paths},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    return f"""# V139. A local tensor response for the branched hexagonal model

The V138 background sources descend to a single differential cup product on the smooth quotient. This construction requires a choice of flux quantization. Use integral tensor cocycles on the underlying quotient, with arbitrary invariant local differential forms on the cover. A large transformation supported on a single fixed section would give an uncanceled third of a turn if allowed without restriction. The new prescription excludes that transformation. [V138 wall spectrum and cap argument](SUSY_V138_HEXAGONAL_SINGLET_REDESIGN_AUDIT.md)

## Why the localized term has the right coefficient

Let M be the smooth three-sheeted cover and Q its underlying quotient. Use the marked codimension-two branch locus of V138 and compatible spin structures and tubular charts. Let E denote the total divisor of the fixed sections on the cover, and t the order-three flat character. The isotropy cancels in E−t, giving a line D on Q with first Chern class d. Its cube has the branch divisor as its zero locus. This line is part of the cover data.

Locally the cover is the transverse equation u³=δ in the total space of D. The derivative identifies TM plus the cubed divisor line stably with the pullback of TQ plus the divisor line. Adding one more divisor line on each side makes the two line pairs spin. Their half-Pontryagin classes are 5E² and E². The tangent correction is therefore −4E² even when E has no square root.

Undo the central gauge twist and write h for the underlying determinant and ℓ=(p₁(V)−h²)/2. With λ=p₁(TQ)/2 the two sources on Q are

`Z₁ = λ + 2ℓ − 58h² − 4d²`

`Z₂ = λ − ℓ − 19h² − 4d²`

Substituting E=d+t in V138's equivariant sources leaves differences t(240h−9d−240t) and t(78h−9d−78t). Both vanish because 3t=0. The localized correction −tE is essential. Its omission leaves tE in each source. Among the three possible residues of this coefficient, only the V138 choice passes the universal identity.

## Differential action and its domain

The even hyperbolic lattice gives a background action in turns equal to the integral of the differential cup Z₁ ∪ Z₂ on Q, together with the local connection correction below. The compensating term uses the inverse phase. The quotient carries the integral periods. Local forms can have the full invariant smoothness of the cover, using the orbifold de Rham resolution of the real cochains of Q. [Differential characters and products](https://arxiv.org/abs/1303.6457) · [Orbifold de Rham theorem](https://arxiv.org/abs/1802.08922) · [Green–Schwarz normalization](https://arxiv.org/abs/1808.01334)

Let ηᵢ be the Chern–Simons three-forms comparing the physical connections to the split reference connections in the stable isomorphism. With Fᵢ the pulled-back reference curvatures, add

`(1/3) ∫_M (η₁ F₂ + η₂ F₁ + η₁ dη₂).`

Only the integral of real differential forms is divided by three. The differential cup retains its torsion information on Q. The product law gives the hyperbolic polarization, and the relative cup supplies the boundary line on cuts with matched collar data. Differential Stokes on a V138 cap yields exactly the transported smooth response. This supplies a local formula on that marked domain, conditional on the flux rule. [Relative differential cohomology](https://arxiv.org/abs/1310.2851) · [Quadratic functions in differential cohomology](https://arxiv.org/abs/math/0211216)

**A counterexample to unrestricted flux quantization.** On the hexagonal torus times a unit Spin(11) instanton on S⁴, a large shift by the first fixed divisor has a cover period of one. Its quotient coupling has magnitude one third of a turn. A second probe uses a rotating projective-line bundle and tests the cross term of two fluxes. Together the probes exclude all eight nonzero residue pairs for independently insertable single-section divisors under the ordinary divided cup. Correlated sectors and additional defect actions fall outside this exclusion.

## An independent test that detects thirds of a turn

Use Q=S² × B⁵, with H the generator of the sphere and D of class H+a for a flat order-three line a on the spin base. Compare with a=0 at fixed underlying gauge data. The sphere integral of the tensor action has relative polynomial

`64a³ − 8aℓ + 616ah² − 16aλ.`

Counting projected spinors, the four-dimensional gravitino and the three V138 wall packets gives

`217a³ − 20aℓ − 422ah² + (31/2)aλ.`

Twice the difference is integral and divisible by 3a. The V138 degree-five filling calculation therefore identifies the relative phases on these product backgrounds. Two independent spectral sums test the result. One uses S² × L³(3) with a gauge plane of mixed sphere and lens charge. The other uses L⁵(3) with no gauge flux. For twists 0, 1 and 2 both sums give **0, 1/3 and 2/3 turns**, respectively, in the positive-linking convention. Cubing the answer loses the distinction. [Eta invariants and determinant lines](https://arxiv.org/abs/hep-th/9405012)

**Magnetic balance limits the interpretation.** The sphere pushforward of either source is −8a, equal to a in order-three cohomology. A nonzero integral torsion class requires a current. The certificate gives the signed charge-b classes for both lens probes. The phase comparisons above are background tests before adding a dynamical string sector. On the original split product vacuum with no extra horizontal twist, the sources are topologically trivial and the closed phase is unity. [V132 string-charge convention](SUSY_V132_BULK_SIGN_AND_FIBRE_VIABILITY_AUDIT.md)

The flux rule has a measurable mathematical cost. In the mixed lens example remove the lens component of the gauge plane while keeping the horizontal twist in D. Both quotient sources now equal H a. Pulling back replaces H by three times a fixed-section divisor and kills this charge. The quotient still requires a balancing current even though the pulled-back integral charges and the relative phase vanish. This distinguishes the redesigned tensor sector from the earlier equivariant Bianchi test.

## Decision

Keep the model with quotient-integral tensor fields as a conditional candidate. The local background action and projected spectral tests leave the dynamical tensor measure, the electric response of any required strings and the three rigid flat directions unresolved. **G1–G8 remain open.**

Certificate SHA-256 core `{report['core_sha256']}`.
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
