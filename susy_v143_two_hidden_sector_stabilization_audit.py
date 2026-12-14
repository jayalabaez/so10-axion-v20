"""Redesign the V142 compact theory and test two quantum-deformed hidden sectors."""

import argparse
import json
from pathlib import Path

import susy_v142_wrapped_wall_instanton_audit as previous
import v143_bulk_redesign as bulk
import v143_hidden_reduction as higgs
import v143_quantum_constraints as quantum


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V143_TWO_HIDDEN_SECTOR_STABILIZATION_AUDIT"
OUT_JSON = ROOT / (STEM+".json")
OUT_MD = ROOT / (STEM+".md")
PARENT_CORE = "8b682aee4f39b3d6c2da34dce6d8ab4640ae4c9a8735ccfabc6edbfb344032d7"
common = previous.common


def build_report():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    v141 = common.load_bound(previous.previous.OUT_JSON,parent["parent_core_sha256"])
    v140,_,v138,v134,_ = previous.previous.load_inputs()
    for module,data in ((previous,parent),(previous.previous,v141)):
        for name,digest in data["artifact_hashes"].items():
            if common.file_sha(ROOT/name) != digest:
                raise ValueError("a pinned artifact changed: "+name)
        if module.render_markdown(data) != module.OUT_MD.read_text(encoding="utf-8"):
            raise ValueError("an inherited document changed")
    if (parent["terminal_decision"]["independent_axion_charge_generated"]
            or v141["angle_rank"]["rank"] != 1 or v134["chiral_wall_sector"]["families"] != 3
            or v140["compact_scalars"]["charge_rows_phi1_phi2"][0][0] != -1
            or v138["core_sha256"] != parent["bound_ancestor_cores"]["V138"]):
        raise ValueError("the inherited vacuum or charge conventions changed")
    baseline = v134["bulk_local_index"]
    spectrum = bulk.redesign_counts(baseline)
    threshold = higgs.threshold_charges()
    example = quantum.benchmark()
    paths = [Path(m.__file__) for m in (bulk,higgs,quantum)]+[Path(__file__)]
    paths += [ROOT/("test_"+path.name) for path in paths]
    report = {
        "version":"V143","schema":"susy_v143_two_hidden_sector_stabilization_v1",
        "parent_core_sha256":PARENT_CORE,
        "bound_ancestor_cores":{item["version"]:item["core_sha256"] for item in (v141,v140,v138,v134)},
        "spectrum":spectrum,"continuous":bulk.continuous(spectrum),
        "finite_and_local":bulk.finite_and_sites(spectrum,baseline,v138["wall_sector"]["per_site_representations"]),
        "breaking":higgs.orbit_data(),"hidden_fields":higgs.hidden_matter(),
        "threshold_characters":threshold,"angles":quantum.charge_certificate(),
        "quantum_constraints":quantum.constraint_check(),"example":example,
        "sensitivity":quantum.sensitivity(example),
        "coupled_wall_trial":quantum.combined_wall_check(threshold),
        "terminal_decision":{
            "new_action":True,"original_V142_fixed":False,
            "independent_axion_charge_in_redesign":True,"conditional_4D_moduli_block_isolated":True,
            "six_dimensional_matching_and_backreaction_derived":False,
            "full_vacuum_stabilized":False,"global_anomaly_complete":False,"closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],"artifact_hashes":{p.name:common.file_sha(p) for p in paths},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    content = report["spectrum"]
    finite = report["finite_and_local"]
    orbit = report["breaking"]
    hidden = report["hidden_fields"]
    angle = report["angles"]
    strong = report["quantum_constraints"]
    wall = report["coupled_wall_trial"]
    example = report["example"]
    variation = report["sensitivity"]
    t_lo,t_hi = variation["t_range"]
    a_lo,a_hi = variation["area_range"]
    return f"""# V143. Two independent gauge charges and a conditional isolated vacuum

**The redesigned four-dimensional model fixes the area, the tensor scalar and both tensor angles.** Its hidden and tensor mass matrix has rank {strong["physical_chiral_rank"]}/34. A separate test including 12 wall fields has rank {wall["rank"]}/46. The scales and some couplings are inputs. A compact six-dimensional solution remains unproved.

[The V142 gauge sector](SUSY_V142_WRAPPED_WALL_INSTANTON_AUDIT.md) still leaves the shift (2,1) free. V143 changes the gauge group, matter content, symmetry breaking and wall interactions. The torus, its order-three quotient and the [V140 tensor polarization](SUSY_V140_DYNAMICAL_TENSOR_QUANTIZATION_AUDIT.md) are retained. Previous passes that depend on the group or spectrum require fresh verification.

## The second charge

Use a hidden SU(2) inside Spin(14) and a separate hidden SU(3). Denote by b the original instanton charge and by cH the additional one. The new SU(3) is distinct from visible color.

| Gauge instanton | Tensor charge | Angle coefficients | Pairing with (2,1) |
| --- | --- | --- | ---: |
| Hidden SU(2) | (2,−1) | (−1,2) | 0 |
| Hidden SU(3) | (−2,−1) | (−1,−2) | −4 |

{angle["assumption"]}

The angle matrix has determinant {angle["determinant"]}. For positive real matching factors and targets the solutions in period-one coordinates are (0,0), (0,1/2), (1/2,1/4) and (1/2,3/4). {angle["inverse"]}

## Why these sectors can generate a potential

For N flavors of supersymmetric SU(N) gauge theory the moduli obey a quantum constraint. This provides dependence on an instanton factor even when extra zero modes prevent an ordinary superpotential from a single instanton. [Seiberg, §4](https://arxiv.org/abs/hep-th/9402044) · [Intriligator and Seiberg, §4](https://arxiv.org/abs/hep-th/9509066)

{strong["trial"]}

In particular, the two target equations are

    v₂⁴ = μ⁴ C₂ exp(−Z₁+2Z₂)
    v₃⁶ = μ⁶ C₃ exp(−Z₁−2Z₂).

Here Z labels the four-dimensional chiral coordinates. The coefficients C₂,C₃ absorb matching factors. The constraints are imposed on the quantum moduli spaces. The selected nonzero Pfaffian and determinant with vanishing baryons would be impossible on the classical spaces.

{example["inputs"]}

The example gives S_b={example["actions"][0]}, S_h={example["actions"][1]}, **t={example["t"]} and A=16/π ≈ {example["dimensionless_area"]}**. These values demonstrate existence for selected couplings. There is no prediction of a dimensionful compactification scale.

{variation["proof"]} For f=2 the extrema are approximately t={t_lo:.3f} to {t_hi:.3f} and A={a_lo:.3f} to {a_hi:.3f}. Every point in that box stays inside the positive cone.

### Checking the minimum

{strong["proof"]}

{strong["relaxation"]} In this diagnostic the matrix is [[5/6,−1/3],[−1/3,10/3]], with determinant {strong["diagnostic_relaxed_determinant"]} and positive trace. It acts on the complex moduli and therefore tests the angular and real directions.

{wall["trial"]}

{wall["argument"]} The normalized holomorphic determinant is {wall["normalized_holomorphic_determinant"]}.

{wall["limit"]} [V141 wall exchange](SUSY_V141_DYNAMICAL_STRING_AND_VACUUM_AUDIT.md)

## Six-dimensional candidate

{content["choice"]}

| Field | External charges and multiplicities |
| --- | --- |
| Spin(14) vector hypers | 6, 4, 6, 0, 0, 0 |
| Hidden triplet hypers | six at +8, six at −8, thirty neutral |
| Singlet hypers at 0, 2, 4, 6, 8 | {", ".join(map(str,content["singlets_at_0_2_4_6_8"]))} |

Counting with representation dimensions gives (H,V,T)=(344,100,1) and H−V+29T=273. The two abelian moments are 7440 and 419136. Let h be the determinant class, ℓ=(p₁(V₁₄)−h²)/2, λ=p₁(T)/2 and d the [V139 branch class](SUSY_V139_BRANCHED_TENSOR_RESPONSE_AUDIT.md). The proposed coarse sources are

    Y₁ = λ + 2ℓ − 58h² − 2u − 4d²
    Y₂ = λ −  ℓ − 19h² −  u − 4d².

{report["continuous"]["derivation"]} [Anomaly equations](https://arxiv.org/abs/1111.2351) · [Quantization](https://arxiv.org/abs/1711.04777) · [Six-dimensional global tests](https://arxiv.org/abs/2012.11622)

### Projection and wall cancellation

{finite["rotation"]}

The geometric bulk index at each fixed point is

    s [−4ℓ − 165h² − 10u + (61/12)λ + (443/6)s²].

{finite["wall_packet"]}

{finite["scope"]} The certificate records the cleared differences and the three local sums. [Original V138 projection](SUSY_V138_HEXAGONAL_SINGLET_REDESIGN_AUDIT.md)

### Symmetry breaking and light matter

{orbit["construction"]}

{orbit["descent"]} [V134 breaking and family construction](SUSY_V134_UNTWISTED_GAUGE_HEXAGONAL_VACUUM_AUDIT.md)

{hidden["action"]}

{hidden["anomalies"]}

{report["threshold_characters"]["proof"]}

## Decision and next falsification test

**G1–G8 remain open.** The redesign supplies an independent charge and an isolated supersymmetric stabilization sector for explicit effective inputs. It does not establish that the assumed holomorphic matching, absence of competing operators and regular kinetic terms follow from the same six-dimensional action. In particular the hidden SU(2) shares its parent coupling with color and weak interactions. A decisive test is to compute the heavy thresholds and check whether both hidden strong scales, the visible couplings and the proposed wall matching can coexist below the compactification scale. The full global anomaly, string and defect sectors, visible flat directions and gravitational equations remain open.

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
