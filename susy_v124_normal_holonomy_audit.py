"""Verify the V123 wall and resolve the finite normal-line response on spin tests."""

from __future__ import annotations

import argparse
import json
from math import gcd
from pathlib import Path

import susy_v123_conditional_wall_completion_audit as previous
import v124_full_trace_check as trace
import v124_marked_affine_normal as geometry
import v124_mixed_normal_character as character
import v124_parity_normal_response as response


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V124_NORMAL_HOLONOMY_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
PARENT_CORE = "be0cff89f74c3c2d8d103578f15bbd8c6791b93fd0e111a398b64364b4684cf4"
common, require = previous.common, previous.require


def load_parent():
    saved = common.load_bound(previous.OUT_JSON, PARENT_CORE)
    pins = {"generator": previous.__file__, "test": previous.TEST_PATH,
            "conditional_wall_packets": previous.packets.__file__,
            "fixed_stratum_curvature": previous.local.__file__,
            "normal_root_torsion_probe": previous.normal_probe.__file__}
    for key, path in pins.items():
        require(common.file_sha(Path(path)) == saved["artifact_hashes"][key+"_sha256"],
                "a pinned V123 source changed: " + Path(path).name)
    require(previous.OUT_MD.read_text(encoding="utf-8") == previous.render_markdown(saved),
            "V123 rendered report differs from its certificate")
    return saved


def build_report():
    v123 = load_parent()
    v122, v120, inputs, compact, retune = previous.load_inputs()
    packets = previous.packets.build_conditional_wall_packets(v122)
    require(packets == v123["conditional_wall_packets"]
            and previous.projection_and_transport(inputs, packets, v122)
            == v123["marked_projection_and_transport"], "V123 projected fields changed")
    direct = trace.build_full_trace_check(v123, inputs, compact, retune, v120)
    mixed = character.build_mixed_normal_character(v123)
    parity = response.build_parity_normal_response(v123, mixed)
    affine = geometry.build_marked_affine_normal(v123)
    for point, packet in mixed["physical_packets"].items():
        require([nu for _, nu, _, _ in packet["weights_k_nu_r_p"]]
                == affine["intrinsic_packet_root_weights"][point],
                "the affine stratum and index weight disagree")
        require(direct["normal_linear_moments_by_physical_stratum"][point]["required_additional_Weyls"]
                == parity["physical_strata"][point]["additional_signed_normal_linear_moment"],
                "the tagged inverse misses the independently traced gravitational term")
    sources = [Path(module.__file__) for module in (trace, geometry, character, response)]
    sources += [Path(__file__), ROOT / "test_susy_v124_normal_holonomy_audit.py"]
    sources += [ROOT / ("test_"+Path(module.__file__).name) for module in (trace, geometry, character)]
    sectors = parity["sectors_for_a_common_independent_M_and_sigma"]
    orders = [4 // gcd(4, sectors[key]["common_normal_character_mod4"]) for key in sorted(sectors)]
    report = {
        "version": "V124", "schema": "susy_v124_normal_holonomy_v1", "parent_core_sha256": PARENT_CORE,
        "verified_additional_projected_modes": {
            name: row["additional_Weyl_modes"] for name, row in packets["four_quotient_sectors"].items()
        },
        "independent_full_trace": direct, "two_line_finite_normalization": mixed,
        "parity_tagged_inverse": parity, "marked_affine_normal": affine,
        "terminal_decision": {
            "V123_projected_wall_and_local_curvature_reproduced": True,
            "finite_effect_of_dressing_the_17_fields_on_independent_spin_tests": "trivial",
            "common_root_parity_tagged_inverse_orders_by_sector": orders,
            "primitive_C8_probe_is_a_rebased_marked_horizontal_root": False,
            "arbitrary_equivariant_H267_eta_or_microscopic_gluing_established": False,
            "closed_gates": [],
        },
        "gate_ledger": v123["gate_ledger"],
        "artifact_hashes": {path.name: common.file_sha(path) for path in sources},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    return "\n\n".join([
        "# V124 Normal holonomy and the four marked wall sectors",
        "The V123 projection and all six local curvature coefficients at each of the four "
        "cover points reproduce. Tracing the full matrices, with both symplectic halves, "
        "gives 267 complex halves and 240 odd under parity. The seventeen localized fields "
        "supply 0, 11, 11 and 12 surviving Weyl modes across the four sectors in the order "
        "(0,0), (0,1), (1,0), (1,1). The two exchanged order-two points count once.",
        "## Correction to the required normal charges",
        "At z00, z11 and the physical order-two stratum, all fields together must supply "
        "normal-charge sums of 3, 6 and 0. The seventeen dressed fields already supply "
        "24, −12 and −8. The required sums for additional fields are therefore "
        "**−21, 18 and 8**. V123 used the totals for its probe. The two lists agree "
        "modulo four, preserving its torsion phases.",
        "## Exact finite character of the localized fields",
        "Work on a closed spin five-manifold with ordinary determinant and normal-root "
        "lines L and M, and flat order-four and parity lines ρ and σ. Normalize each eta "
        "by subtracting its value with both finite tags set to one at the same L and M. "
        "Adding M extends the six V122 coordinates by six. Two independent sphere "
        "fluxes on S¹ × S² × S² distinguish the mixed cubic coordinates with ρ and σ. "
        "The twelve coordinates distinguish 2²⁰ characters generated by line twists. "
        "All six additional coordinates vanish at each of the three V123 packets. "
        "Thus varying M can change the ordinary connected response, while the finite "
        "phase of each packet stays fixed. [Dai–Freed eta invariants](https://arxiv.org/abs/hep-th/9405012)",
        "## What the order-eight probe detects",
        "Choose an inverse for the actual residual curvature built from signed Weyl lines. "
        "Give every line the same odd parity and trivial ρ. The finite change from this "
        "tagging is fixed by the curvature moments. In units of "
        "g = ξ((σ−1)(M−1)) the coefficients are 3, 2 and 0 modulo four at the three "
        "strata. With common horizontal lines the sector coefficients are **0, 2, 1, 3**. "
        "On RP³ × S² with parity along RP³ and unit normal flux through S², the phases "
        "are 1, −1, i, −i with the stated bounding spin orientation. V123’s order-eight "
        "disk detects their squares. The order-four mixed spin anomaly is known. This "
        "calculation determines its coefficient for these wall spectra. "
        "[Davighi, Lohitsiri and Poovuttikul](https://arxiv.org/abs/2311.18023)",
        "The flat factor exp(−2πi qg) cancels this tagging effect for coefficient q on "
        "independent spin tests. Each nontrivial ordinary central double cover of "
        "U(1) × C₂ leaves an order-two phase from a primitive g. A fourth root of M, "
        "or a square root of M together with a lift of parity to C₄, kills the character "
        "on backgrounds admitting those lifts. Realizing either construction with boundary "
        "fields and the tensor action on the original orbifold is an open problem.",
        "## Which normal holonomies occur on the marked square",
        "For oriented affine transitions on the square torus there are four allowed "
        "linear parts, all vertical quarter turns. The only extra translation exchanges "
        "the two individually marked order-four points. Removing the vertical rotation "
        "leaves the identity derivative. With the product flat connection and specified "
        "internal lift, two smooth spin lifts of the same rotation can differ "
        "horizontally only by a sign. A primitive order-eight horizontal root is therefore "
        "absent on this presentation. For a sign root each term in (σ−1)(M−1) is a real "
        "sign line or the unit, and g vanishes. On the fixed-point gerbe itself the "
        "primitive normal character has no ordinary equivariant square root at either "
        "even stabilizer.",
        "The ordinary curvature inverse itself can detect a comparison spin root of sign λ. "
        "Relative to the trivial root, take λ primitive on RP³ and the determinant L of "
        "unit degree on S². The inverse then gives phases **1, −1, −1, 1**. Its general "
        "sign exponent is (α+τ)∫(c₁(L) mod 2) λ³. It cancels in the normalized ratio "
        "when the horizontal finite tags alone vary at fixed root, determinant and spatial "
        "sector. This identifies precisely what needs checking in an absolute comparison.",
        "The tagged-inverse calculation concerns the extra curvature repair. The normal "
        "eta invariant of the original H267 operator on more general families and the "
        "microscopic rule that glues its determinant and tensor response across strata "
        "are still needed. G1–G8 remain open.",
        f"Certificate SHA-256 core `{report['core_sha256']}`.",
    ]) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="save the certificate and report")
    args = parser.parse_args()
    report = build_report()
    if args.write:
        OUT_JSON.write_text(json.dumps(report, indent=2, sort_keys=True)+"\n", encoding="utf-8", newline="\n")
        OUT_MD.write_text(render_markdown(report), encoding="utf-8", newline="\n")
    print(json.dumps({"version": report["version"], "core_sha256": report["core_sha256"],
                      "closed_gates": report["terminal_decision"]["closed_gates"]}))


if __name__ == "__main__":
    main()
