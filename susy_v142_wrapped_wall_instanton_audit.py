"""Check V141 instanton intersections in the projected supersymmetric light theory."""

import argparse
import json
from pathlib import Path

import susy_v141_dynamical_string_and_vacuum_audit as previous
import v142_wall_instantons as instantons


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V142_WRAPPED_WALL_INSTANTON_AUDIT"
OUT_JSON = ROOT / (STEM+".json")
OUT_MD = ROOT / (STEM+".md")
PARENT_CORE = "d211ac9bac0dcd5b64bb35fbdfe684e1782a8722f79918c250370a203a45433a"
common = previous.common


def build_report():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name) != digest:
            raise ValueError("V141 artifact changed: "+name)
    if previous.render_markdown(parent) != previous.OUT_MD.read_text(encoding="utf-8"):
        raise ValueError("V141 document changed")
    v140,_,v138,v134,_ = previous.load_inputs()
    v133 = common.load_bound(ROOT/"SUSY_V133_SQUARE_REPAIR_AND_HEXAGONAL_VACUUM_AUDIT.json",
                             v134["parent_core_sha256"])
    if (v140["core_sha256"] != parent["parent_core_sha256"]
            or v138["core_sha256"] != parent["bound_ancestor_cores"]["V138"]
            or v134["core_sha256"] != parent["bound_ancestor_cores"]["V134"]
            or parent["angle_rank"]["single_wrapping_phase_row"] != [-1,2]
            or parent["proposed_wall_action"]["normalized_holomorphic_rank"] != 12):
        raise ValueError("V141 wall or tensor data changed")
    family = v133["hexagonal_wall_family"]
    light = v134["chiral_wall_sector"]
    key = "light_chiral_matter_color_weak_sixY_per_family"
    if light[key] != family[key] or light["families"] != 3:
        raise ValueError("the light family block changed")
    wall = instantons.wall_restriction(family,light,v138["wall_sector"],parent["wrapping"])
    if (wall["color"]["holomorphic_beta"] != 3 or wall["weak"]["holomorphic_beta"] != -1
            or wall["color"]["light_Higgs_modes"] != 0 or wall["weak"]["light_Higgs_modes"] != 2):
        raise ValueError("the infrared matter or scale matching changed")
    paths = [Path(instantons.__file__),Path(__file__)]
    paths += [ROOT/("test_"+p.name) for p in paths]
    report = {
        "version":"V142","schema":"susy_v142_wrapped_wall_instanton_v1",
        "parent_core_sha256":PARENT_CORE,
        "bound_ancestor_cores":{item["version"]:item["core_sha256"] for item in (v133,v134,v138,v140)},
        "wall":wall,"minimal_light_selection":instantons.selection_rules(light[key]),
        "massive_color_branch":instantons.massive_color_branch(),
        "terminal_decision":{
            "smooth_large_instanton_wall_indices_matched":True,
            "light_origin_bilinears_saturate_all_but_two_modes":False,
            "massive_color_formula_valid_at_massless_origin":False,
            "independent_axion_charge_generated":False,
            "physical_string_and_tensor_quantum_theory_complete":False,
            "full_vacuum_stabilized":False,"closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],"artifact_hashes":{p.name:common.file_sha(p) for p in paths},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    wall = report["wall"]
    color,weak = wall["color"],wall["weak"]
    selection = report["minimal_light_selection"]
    strong = report["massive_color_branch"]
    labels = {
        "gaugino":"Gaugino","orbit_tangent":"Orbit tangent","orbit_dual":"Orbit dual",
        "three_wall_elevens":"Three wall elevens","bulk_Higgs_elevens":"Two bulk elevens",
        "three_families_including_mirrors":"Families including mirrors",
    }
    def row(name,data):
        old,new,_ = data["rows_UV_IR_horizontal"][name]
        return f"{old} → {new}"
    table = "\n".join(f"| {label} | {row(name,color)} | {row(name,weak)} |"
                      for name,label in labels.items())
    return f"""# V142. What the wrapped instanton keeps after wall breaking

**The heavy couplings leave 18 fermion modes in each unit instanton sector.** At zero light Higgs and family expectation values the displayed bilinears cannot reduce the instanton measure to two superspace modes. A separate massive color limit produces a conditional Higgs bilinear with three phases. It does not establish vacuum stabilization.

## The same tensor angle in both gauge sectors

{wall["regime"]} The starting data are the [V141 wrapped string](SUSY_V141_DYNAMICAL_STRING_AND_VACUUM_AUDIT.md), the [V134 Higgs orbit](SUSY_V134_UNTWISTED_GAUGE_HEXAGONAL_VACUUM_AUDIT.md), the [V133 mirror and Yukawa operators](SUSY_V133_SQUARE_REPAIR_AND_HEXAGONAL_VACUUM_AUDIT.md) and the [V138 spectator masses](SUSY_V138_HEXAGONAL_SINGLET_REDESIGN_AUDIT.md).

{wall["topology"]} Both embeddings therefore use the V141 angle −φ₁+2φ₂ up to the instanton orientation. The independent shift (2,1) remains.

{wall["embedding"]}

## Fermion index before and after the mass insertions

| Source | SU(3) color | SU(2) weak |
| --- | ---: | ---: |
{table}
| **Total** | **{color["UV_IR_total"][0]} → {color["UV_IR_total"][1]}** | **{weak["UV_IR_total"][0]} → {weak["UV_IR_total"][1]}** |

{wall["pairings"]}

In units of iv, the holomorphic Higgs mass entries sampled by color are −3 and 1. The weak entries are −2 and 0. These entries exclude the common wall coupling. The light color count is six gauginos and twelve quark modes. The weak count is four gauginos, twelve family modes and two Higgs modes. Each count includes the two supersymmetric modes. The holomorphic one-loop coefficients in the convention 3C₂−ΣT are 3 and −1 respectively. The weak theory is infrared free at this order.

{wall["transport"]}

| Unit instanton | Powers of X₋ at the Higgs site and the two other sites | Power of X₊ at the Higgs site | Removed weight | Mass insertion weight |
| --- | --- | ---: | ---: | ---: |
| Color | 7, 1, 1 | 2 | −14 | +14 |
| Weak | 8, 1, 1 | 1 | −18 | +18 |

These powers count mass insertions in the fermion measure. They do not determine a normalized Wilsonian threshold. The V141 neutral wall couplings preserve this count in the projected theory at nonzero X₊ and X₋.

## Can interactions generate a holomorphic term?

{selection["argument"]}

{selection["scope"]}

## A controlled test away from the origin

{strong["derivation"]} For the conventions see [Intriligator and Seiberg, equations 4.9–4.10](https://arxiv.org/abs/hep-th/9509066).

    X = Hu wedge Hd
    det(m) = X³ det(Yu) det(Yd)
    Λ_pure⁹ = Λ₆³ det(m)
    Wₙ = 3 exp(2πi n/3) [Λ₆³ det(Yu) det(Yd)]^(1/3) X,    n = 0,1,2.

Here Λ₆ is the holomorphic scale of the four-dimensional color theory with six flavors. {strong["vacuum_test"]}

{strong["modulus_test"]}

## Decision

**G1–G8 remain open.** The wall mass calculation and the light theory selection rules limit the role of the known wrapped string. A completion needs an independent source of the missing angle dependence, a microscopic intersection action and a potential in a regime where its light degrees of freedom are retained. No new empirical particle or vacuum prediction follows from this calculation.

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
