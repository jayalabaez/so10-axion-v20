"""Compute the split H267 phase and test the shared wall on different sign lifts."""

from __future__ import annotations

import argparse
from fractions import Fraction
import json
from pathlib import Path

import susy_v121_quantized_wall_response_audit as finite_wall
import susy_v122_marked_parity_eta_audit as marked
import susy_v124_normal_holonomy_audit as previous
import v125_bulk_spin_character as bulk
import v125_higgs_bulk_phase as higgs
import v125_marked_wall_descent as descent
import v125_round_bulk_eta as round_probe
import v125_vacuum_spin_lifts as lifts


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V125_BULK_PHASE_AND_WALL_DESCENT_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
PARENT_CORE = "971e183a6c7f932c0f5f74562e9f49bb485fc811481093d5138ee7703d3c5757"
common, require = previous.common, previous.require


def load_parents():
    v124 = common.load_bound(previous.OUT_JSON, PARENT_CORE)
    for filename, digest in v124["artifact_hashes"].items():
        require(common.file_sha(ROOT / filename) == digest, "a pinned V124 file changed: " + filename)
    require(previous.OUT_MD.read_text(encoding="utf-8") == previous.render_markdown(v124),
            "the saved V124 narrative differs from its certificate")
    v123 = previous.load_parent()
    require(v124["parent_core_sha256"] == v123["core_sha256"], "V123 ancestor changed")
    v122 = common.load_bound(marked.OUT_JSON, v123["parent_core_sha256"])
    v121 = common.load_bound(finite_wall.OUT_JSON, v122["parent_core_sha256"])
    return v121, v122, v123, v124


def build_report():
    v121, v122, v123, v124 = load_parents()
    spin = bulk.build_bulk_spin_character(v122, v123)
    vacuum = higgs.build_higgs_bulk_phase(spin, v122)
    wall = descent.build_marked_wall_descent(v121, v123, v124, spin)
    rd = round_probe.build_round_bulk_eta(v122, v123, v124)
    group = lifts.build_vacuum_spin_lifts(v122, v123, v124)

    round_rows = rd["four_sector_absolute_free_operator_subtotals"]["trivial"]["sectors"]
    for name, row in spin["four_sectors"].items():
        k1, _ = row["APS_linear_and_cubic_moments"]
        require(Fraction(round_rows[name]["H267_reduced_eta"]) == Fraction(-k1, 8),
                "the independent round product computation changed the absolute H267 value")
    modules = (bulk, higgs, round_probe, lifts)
    files = [Path(module.__file__) for module in (*modules, descent)]
    files.extend(ROOT / ("test_"+Path(module.__file__).name) for module in modules)
    files.extend([Path(__file__), ROOT / "test_susy_v125_bulk_phase_and_wall_descent_audit.py"])
    report = {
        "version": "V125", "schema": "susy_v125_bulk_phase_and_wall_descent_v1",
        "parent_core_sha256": PARENT_CORE,
        "bound_ancestor_cores": {r["version"]: r["core_sha256"] for r in (v121, v122, v123, v124)},
        "absolute_projected_H267_operator": spin,
        "Higgs_reduction_and_connection_transgression": vacuum,
        "finite_vacuum_lifts": group,
        "round_product_benchmark": rd,
        "wall_coboundary_and_descent_test": wall,
        "terminal_decision": {
            "absolute_projected_H267_phase_on_flat_marked_products_computed": True,
            "parallel_nonzero_B0_gives_unit_H267_phase_in_all_four_sectors": True,
            "nowhere_zero_B0_alone_forces_unit_H267_phase": False,
            "retuned_endpoint_term_matches_closed_sign_inflow_with_chosen_lift": True,
            "retuned_endpoint_partition_depends_only_on_effective_parity": False,
            "absolute_phase_of_full_microscopic_action_or_general_gluing_established": False,
            "closed_gates": [],
        },
        "gate_ledger": v124["gate_ledger"],
        "artifact_hashes": {p.name: common.file_sha(p) for p in files},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    return "\n\n".join([
        "# V125 The bulk fermion phase and the choice of normal spin lift",
        "On the flat marked square compactification, the H267 fermion phase is one in both "
        "singly decorated sectors for every allowed horizontal background. In all four sectors "
        "it is one whenever the horizontal charged field B₀ is everywhere nonzero and covariantly "
        "constant. A nonzero field with an unrestricted connection can give a different phase. "
        "These statements concern the projected H267 kinetic operator.",
        "## Absolute phase on the marked product",
        "For a closed spin five-manifold Y, let L be the determinant line. Set H = c₁(L) mod 2, "
        "A = a mod 2, T = β₄(a) mod 2, and let p be parity. On a spin filling W extend the "
        "metric and determinant connection with a product collar, and let h be its normalized "
        "Chern form. The exponent of the full projected H267 phase, in turns modulo one, is",
        "`∫_W (K₃ h³/6 − K₁ h p₁/24) + ½∫_Y H(b_R A T + b_P p³).`",
        "In sector order (0,0), (0,1), (1,0), (1,1), the linear and cubic moments "
        "(K₁,K₃) are (18,108), (0,0), (0,0), (−2,−8). The finite coefficients (b_R,b_P) "
        "are (1,1), (0,0), (0,0), (0,1). The positive vertical modes pair at every level. "
        "The two modes in either singly decorated sector carry opposite charges and conjugate "
        "bundles. Changing the filling changes the exponent by an integer index. "
        "[Dai–Freed](https://arxiv.org/abs/hep-th/9405012)",
        "For an independent check, take round RP³ × S², unit determinant flux on S² and trivial "
        "finite holonomies. The reduced H267 eta values, before exponentiation, are "
        "**−9/4, 0, 0, 1/4**. The two round RP³ spin structures give reduced eta −1/8 and "
        "+1/8 in the chosen orientation. Multiplication by the twisted Dirac index on S² reproduces "
        "each entry. The certificate includes the six other charged V114 modes and the existing "
        "A₀ mass partner as separately identified contributions. The flux precludes a globally "
        "nonvanishing B₀ on this test. [Bär and Schopka](https://www.math.uni-potsdam.de/fileadmin/user_upload/Prof-Geometrie/Dokumente/Publikationen/determinante.pdf)",
        "## What the vacuum condition buys",
        "A nowhere-zero B₀ is a section of L². Its unit phase selects a reference connection "
        "on L with sign holonomies. At that connection the projected spectrum is real or paired "
        "with its conjugate, and the finite characteristic signs all evaluate to one. For "
        "another connection on the same line, write its difference from the reference as "
        "2πi γ. The residual reduced eta is",
        "`(K₃/6)∫_Y γ(dγ)² − (K₁/24)∫_Y γ p₁(TY)   mod 1.`",
        "For a parallel nonzero B₀ this expression vanishes. With the same topologically trivial "
        "L and a nonparallel B₀, the half-strength Hopf connection on round S⁵ gives exponents "
        "1/4, 0, 0, 5/6. Even a flat connection can distinguish the two cases. On S¹ × K3 a "
        "determinant holonomy of one eighth of a turn yields phases −1, +1, +1, −1. "
        "Here the mixed gravitational term measures holonomy while the gauge curvature vanishes.",
        "## Physical spin lifts and the wall",
        "Within the specified finite subgroup, exactly two lifts of the horizontal normal sign "
        "preserve the supercharge and the five stated VEVs. They are the existing parity P "
        "and its product with the gauge center k⁴. They agree on the displayed smooth fields. "
        "For the P representative the effective horizontal parity is p + λ, where λ labels "
        "the comparison of spin lifts. All activated V123 wall fields carry P. A uniform spin "
        "twist on bulk hyperinos with fixed wall modules gives a different comparison.",
        "With the effective parity, the V121 wall cancels the restored V123 finite character. "
        "If the V124 ordinary curvature inverse also uses the comparison sign as its normal "
        "root, it contributes the extra sign with exponent (α+τ)∫Hλ³. This exponent vanishes "
        "on the nowhere-zero B₀ branch. More generally one can put (α+τ)ℓλ³ at the z11 endpoint "
        "of the existing shared root field. Its coboundary supplies the extra sign because "
        "δℓ = H. The coefficient α+τ mod two is the parity decoration measured at that endpoint. "
        "[Finite symmetry-extension boundaries](https://arxiv.org/html/1905.05391#S2.SS4)",
        "The boundary partition gives a stricter test. On a singly decorated spin wall RP³ × S¹, "
        "keep the determinant trivial and effective parity zero. With trivial comparison lift "
        "the modified root sum is **2**. With a primitive comparison sign on RP³ the sum is "
        "**0** at the same effective parity. An invertible phase cannot remove this discrepancy. "
        "The proposed endpoint term therefore requires a chosen lift as additional data.",
        "On the sign-reduced backgrounds one can instead multiply the ordinary inverse by its "
        "opposite closed sign and keep the original wall partition. An explicit spin filling "
        "of RP³ × S² rules out extending that sign by a curvature-free bordism character using "
        "only the two unrestricted ordinary lines. A regulator built from the original tensor "
        "and defect fields that glues across changes of stabilizer is still missing. G1–G8 remain open.",
        f"Certificate SHA-256 core `{report['core_sha256']}`.",
    ]) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="save the V125 report and certificate")
    args = parser.parse_args()
    report = build_report()
    if args.write:
        OUT_JSON.write_text(json.dumps(report, sort_keys=True, indent=2)+"\n", encoding="utf-8", newline="\n")
        OUT_MD.write_text(render_markdown(report), encoding="utf-8", newline="\n")
    print(json.dumps({"version": report["version"], "core_sha256": report["core_sha256"],
                      "closed_gates": report["terminal_decision"]["closed_gates"]}))


if __name__ == "__main__":
    main()
