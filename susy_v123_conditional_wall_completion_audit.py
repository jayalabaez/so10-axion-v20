"""Check one character-activated field assignment on the marked orbifold."""

from __future__ import annotations

import argparse
from itertools import product
import json
from pathlib import Path

import sympy as sp

import susy_v122_marked_parity_eta_audit as previous
import v123_conditional_wall_packets as packets
import v123_fixed_stratum_curvature as local
import v123_normal_root_torsion_probe as normal_probe


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V123_CONDITIONAL_WALL_COMPLETION_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
TEST_PATH = ROOT / "test_susy_v123_conditional_wall_completion_audit.py"
PARENT_CORE = "165cee3d66789cc9d2cf608474c4dcc334072f6b9a3fc09da719b69c2d536bc9"
common, require = previous.common, previous.require


def load_inputs():
    v122 = common.load_bound(previous.OUT_JSON, PARENT_CORE)
    pins = {
        "generator": previous.__file__,
        "test": previous.TEST_PATH,
        "projected_spectrum": previous.spectrum.__file__,
        "flat_character": previous.flat.__file__,
        "v114_quotient_method": previous.v114_audit.__file__,
    }
    for name, path in pins.items():
        require(common.file_sha(Path(path)) == v122["artifact_hashes"][name + "_sha256"],
                "a pinned V122 method changed: " + Path(path).name)
    v121, v120, _, inputs, compact, retune, _, _ = previous.load_inputs()
    require(previous.shared_field_responses(v121) == v122["shared_wall_field_across_spatial_twists"]
            and previous.monodromic_eta_reduction() == v122["marked_monodromic_cover_reduction"],
            "the marked phase or deck transport differs from the V122 certificate")
    return v122, v120, inputs, compact, retune


def projection_and_transport(inputs, packet, v122):
    """Extend the ordinary invariant field projection to compensated marked covers."""
    frozen = inputs["v101_route"]["frozen_space_group_cover_obstruction"]["bound_actual_frozen_data"]
    fixed = frozen["saved_fixed_strata"]
    require([r["word"] for r in fixed] == ["A", "U*A", "U*A^2", "V*A^2"],
            "the marked isotropy words changed")
    normal_exponents = [r["normal_N_exponent_mod8"] for r in fixed]
    determinant_exponents = [(2*r["C_exponent_mod8"]) % 8 for r in fixed]
    require(normal_exponents == [2, 2, 4, 4] and determinant_exponents == [0, 4, 4, 4],
            "the old external and normal characters changed")
    for n, d, s in zip(normal_exponents, determinant_exponents, [0, 2, 1, 1], strict=True):
        require((d-n*s) % 8 == 0, "the wall determinant decoration no longer descends")

    # z10 and z01 form one C4 orbit induced from the order-two stabilizer.
    # On the source stalk the geometric sign is -1, then U P^tau multiplies by (-1)^tau.
    induced_ranks = []
    for alpha, tau in product((0, 1), repeat=2):
        local_sign = -(-1)**tau
        generator = (-1)**alpha * sp.Matrix([[0, local_sign], [1, 0]])
        projector = sum((generator**j for j in range(4)), sp.zeros(2))/4
        require(generator**4 == sp.eye(2) and projector**2 == projector
                and projector.rank() == tau,
                "the order-two orbit has the wrong invariant physical count")
        row = packet["four_quotient_sectors"][f"A{alpha}_T{tau}"]
        require(("z10" in row["active_quotient_packets"]) == bool(tau),
                "the induced eigenspace differs from the packet activation")
        induced_ranks.append(int(projector.rank()))

    kernels = frozen["old_kernel_generators"]
    tangent = (1, 0, 0, 0, 0, 0, 0)
    spin_R = (1, 1, 0, 1, 0, 0, 0)
    tangent_check = {key: sum(x*y for x, y in zip(tangent, v, strict=True)) % 2
                     for key, v in kernels.items()}
    combined_check = {key: sum(x*y for x, y in zip(spin_R, v, strict=True)) % 2
                      for key, v in kernels.items()}
    require(tangent_check["D_geom"] == 1 and not any(combined_check.values()),
            "the tangent-only or normal/R spin descent changed")
    require(v122["marked_monodromic_cover_reduction"]["effective_horizontal_holonomies"]["P"]
            == "p+alpha*r2(t)", "the bound marked deck shift changed")
    return {
        "field_on_each_marked_stratum": (
            "On the stratum with isotropy C_n use the coefficient L_j^k rho^r Q_j "
            "with Q_j=N_j^(n/2)*sigma_orb. Here N_j is the equivariant normal line, "
            "sigma_orb includes the marked spatial parity and horizontal parity, "
            "and L_j is L2' N_j^-s_j with the effective horizontal rho removed. "
            "The ordinary tangent Spin bundle is pulled back from the base. On the "
            "fixed-stratum gerbe take invariant sections by the normalized finite "
            "projector. The stabilizer action of Q_j is (-1)^(1+delta_j) with "
            "delta_j=alpha, alpha xor tau, tau at the physical strata. A surviving "
            "bundle has trivial inertia and descends. A nontrivial sign has zero "
            "invariant sections. This is a rule on separate marked sectors."
        ),
        "normal_exponents_mod8_z00_z11_z10_z01": normal_exponents,
        "physical_determinant_exponents_mod8_z00_z11_z10_z01": determinant_exponents,
        "local_determinant_normal_corrections": [0, 2, 1, 1],
        "C2_orbit_projection_ranks": induced_ranks,
        "ambient_spin_lift": {
            "primary_marked_choice": "Independent tangent Spin structure on the base, pulled back to the stratum gerbe.",
            "coordinate_order": frozen["coordinate_order"],
            "tangent_only_kernel_parities": tangent_check,
            "normal_R_compensated_kernel_parities": combined_check,
            "conditional_local_lift": (
                "A normal half-angle factor Sigma and the selected R-line r have "
                "opposite phases zeta and zeta^-1 at C4, i and -i at C2. With the "
                "tangent spin representation use (Sigma*r) or its inverse to kill "
                "the old central kernel; the center parities agree for the two choices. "
                "The horizontal normal/R line must be trivialized for the spectrum in "
                "this computation. This is a local compatibility check."
            ),
        },
        "compensated_deck_extension": (
            "On the marked product cover use deck B_R=A D_R. Rebase by the global "
            "vertical A P^alpha, which acts as the identity on the invariant subspace, "
            "giving the horizontal factor D_R P^alpha at every physical stratum. At "
            "z11 the covering representative uses U P^tau on both sides of this "
            "comparison, so no extra tau survives. The induced order-two orbit gives "
            "one physical copy. In this rebased, normal-flat presentation L_j uses "
            "rho(a+t)^-1, so the remaining common determinant is L2 and the actual "
            "finite arguments are a+t,p+alpha*r2(t)."
        ),
        "descended_line_on_rebased_gerbe": (
            "For Weyl weight (k,r), the horizontal factor is L2^k rho(a+t)^r "
            "sigma(p+alpha*r2(t)); the inertia factor is sign^(1+delta_j). "
            "This expression uses an independent tangent spin module. It also applies "
            "to the compensated ambient module when the horizontal Sigma*r factor "
            "is fixed trivial. Its determinant is the ordinary projected Dai-Freed "
            "line; the determinant of the inactive zero module is the canonical unit."
        ),
        "finite_chiral_superfield_assignment": (
            "In an N=1 line multiplet one can take Rtilde charges 1 on the scalar "
            "and 0 on its Weyl fermion with external charge 2k. The old relation "
            "P=Rtilde^2*k_external^4*f then gives odd parity on both. The "
            "compensated D_R action is trivial on theta. This is a representation "
            "check for the finite action, with no choice of superpotential or "
            "full continuous R and flavor completion."
        ),
        "restoration_on_marked_monodromic_covers": (
            "The packet equality of connected and finite characters holds for every "
            "horizontal pair of finite arguments on product backgrounds. Apply it "
            "to the effective deck-shifted arguments and separately to the effective "
            "reference t,alpha*r2(t). It therefore holds for their relative ratio "
            "on the marked cover with that compensated lift and flat normal geometry. "
            "The original V121 wall theory can keep its basic coupling on this domain."
        ),
        "scope": (
            "This constructs the projected fields and their marked anomaly ratio. "
            "An honest general ambient lift, arbitrary normal and R transport, "
            "the regulator at changing stabilizers, and the global tensor action "
            "require additional data."
        ),
    }


def wide_charge_check(packet):
    """Compare the inherited-alphabet minimum to the same unrestricted line ansatz."""
    modulus = 27
    buckets = [set() for _ in range(modulus)]
    for a, b in product(range(modulus), repeat=2):
        buckets[(a+b) % modulus].add((a**3+b**3) % modulus)
    cubes = {}
    for linear, target in [(10, 58), (8, 50)]:
        possible = {(x+y) % modulus for j, bucket in enumerate(buckets)
                    for x in bucket for y in buckets[(linear-j) % modulus]}
        require(target % modulus not in possible, "four unrestricted Weyls reach the target moment")
        cubes[str(linear)] = sorted(possible)

    wide = [(-32, 0, 1, 1), (-23, 1, 1, 1), (13, 0, 1, 1), (19, 0, 1, 1), (33, 3, 1, 1)]
    wide_coordinate = list(previous.flat.reduce_split_flat_character(wide))
    require(packets.moments(wide) == [10, 58]
            and wide_coordinate == packet["packet_data"]["z00"]["six_relative_eta_coordinates"],
            "the comparison with a wider charge alphabet changed")
    return {
        "four_line_cube_residues_mod27_by_linear_moment": cubes,
        "wide_replacement_exponents": [k for k, _, _, _ in wide],
        "minimum_Weyls_in_same_ansatz_with_unrestricted_integer_charges": 15,
        "scope": (
            "No packet can have four or fewer fields, by reducing all charges modulo 27 "
            "and padding omitted fields by zero. Each of the two six-field packets "
            "can be replaced by the displayed five-field packet with the same connected "
            "moments and finite coordinates. The five-field z11 packet is unchanged. "
            "This comparison leaves the inherited charge alphabet and is not the "
            "candidate used for the local-curvature calculation."
        ),
    }


def build_report():
    v122, v120, inputs, compact, retune = load_inputs()
    packet = packets.build_conditional_wall_packets(v122)
    projection = projection_and_transport(inputs, packet, v122)
    curvature = local.build_fixed_stratum_curvature(inputs, compact, retune, v120, v122, packet)
    probe = normal_probe.build_normal_root_torsion_probe()
    report = {
        "version": "V123",
        "schema": "susy_v123_conditional_wall_completion_v1",
        "parent_core_sha256": PARENT_CORE,
        "conditional_wall_packets": packet,
        "marked_projection_and_transport": projection,
        "full_corner_curvature_and_relative_inverse": curvature,
        "independent_normal_root_torsion_probe": probe,
        "unrestricted_charge_comparison": wide_charge_check(packet),
        "terminal_decision": {
            "no_added_Weyls_in_the_undecorated_reference": True,
            "all_four_marked_sectors_restore_reference_connected_and_finite_anomalies": True,
            "restoration_extends_to_compensated_marked_flat_normal_covers": True,
            "fixed_V121_wall_response_suffices_for_the_restored_finite_marked_character": True,
            "full_connected_gauge_curvature_matches_at_each_physical_stratum_when_normal_curvature_zero": True,
            "all_three_physical_stratum_curvature_residues_have_quantized_spin_APS_inverses": True,
            "same_Weyls_alone_cancel_arbitrary_normal_curvature": False,
            "absolute_regulator_and_arbitrary_atlas_gluing_established": False,
            "same_action_microscopic_parent_accepted": False,
            "closed_gates": [],
        },
        "gate_ledger": {f"G{i}": "OPEN" for i in range(1, 9)},
        "artifact_hashes": {
            "generator_sha256": common.file_sha(Path(__file__)),
            "test_sha256": common.file_sha(TEST_PATH),
            "conditional_wall_packets_sha256": common.file_sha(Path(packets.__file__)),
            "fixed_stratum_curvature_sha256": common.file_sha(Path(local.__file__)),
            "normal_root_torsion_probe_sha256": common.file_sha(Path(normal_probe.__file__)),
        },
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    paragraphs = [
        "# V123 Character-activated wall fields on the marked orbifold",
        "One fixed assignment of seventeen localized Weyl fields restores the V122 reference anomaly in all four marked parity sectors. The assignment adds no projected mode in the undecorated reference and permits the original V121 finite wall coupling throughout the marked flat-normal domain. The full local check leaves quantized normal-curvature responses.",
        "## The projected field assignment",
        "Use one packet at each physical stratum. The order-four strata z00 and z11 contain six and five candidate fields. The single order-two stratum represented by z10 contains six, with its z01 image included in the induced orbit. Every field is parity odd and carries the opposite geometric sign under the original stabilizer. Thus the packets are retained when the spatial parity decoration of that stabilizer is odd. The four marked sectors retain 0, 11, 11 and 12 new Weyls, respectively. [Orbifolds as quotient stacks](https://arxiv.org/abs/hep-th/0102211)",
        "The six-field packets have determinant weights `(1,1,1,1,3,3)`. Two of the unit weights carry opposite C4 tags. The five-field packet has weights `(−1,2,2,2,3)` with opposite C4 tags on the −1 and 3 lines. The connected moments are `(10,58)` for the six-field packets and `(8,50)` for the five-field packet. Explicit projection and the six V122 spin-five eta coordinates restore both the neutral-reference APS polynomial and the horizontally normalized finite phase in every sector. Seventeen is minimal for the tested activation rule and inherited integer charge alphabet −4 through 4. The same tested rule allows a fifteen-field solution if the integer alphabet is unrestricted.",
        "## Local line descent and marked transport",
        "Dress the physical determinant at z00, z11 and the order-two stratum by the inverse normal powers 0, 2 and 1 respectively. The quotient line has trivial determinant inertia. The normal plane to the power half the stabilizer order supplies the activating sign. At the order-two point pair, the induced two-dimensional matrix has invariant rank zero or one, so the physical localized Weyls are counted exactly once.",
        "Choose an independent tangent spin structure on the marked base. The tangent spin representation alone fails the old ambient central kernel test. A paired normal half-angle and selected R-line factor kills the kernel and has trivial local phase. The corresponding horizontal factor must be fixed trivial to reproduce this calculation. The projected field determinant is taken on the invariant space. Inactive fields contribute the canonical unit, and active fields carry their ordinary relative determinant line. [Dai–Freed determinant lines](https://arxiv.org/abs/hep-th/9405012)",
        "With the specified compensated deck lift `B_R=A D_R`, use the same effective horizontal bundles `a+t,p+α r₂(t)` as in V122 and subtract the same-geometry reference. The packet equality is an identity for all horizontal lines and therefore survives this substitution. The normal and determinant dressings agree in the rebased marked flat-normal presentation. The original V121 finite wall field can keep its basic coupling for the restored phase.",
        "## Full fixed-stratum curvature and its inverse",
        "The local polynomial uses all reconstructed H267 blocks, including the nine parity-odd modes present before decoration. With flat normal geometry, the activated packet cancels the connected gauge curvature shift at each physical stratum, not just their sum. The independent half periods found for the reconstruction alone therefore do not describe the full marked change. [Fixed-point anomaly normalization](https://arxiv.org/abs/hep-th/0612212)",
        "Write `c=c₁(L₂)`, let `u` be the class of a genuine half-normal line, and put `J(v)=v³/6−v p₁/24`. With normal-neutral packet weights the two order-four residuals are `−5c²u+15cu²+6u³−3J(u)` and `−16c²u+12cu²+12u³−6J(u)`. The order-two residual is `5cu²` after summing its two cover densities. Treating half of it as a separate absolute response would give period 5/2 on CP³. There is just one physical quotient stratum there.",
        "Each physical residual is an integral sum of genuine line index densities. For example `J(v+w)+J(v−w)−2J(v)=v w²`. The actual normal dressings add differences of the same integral indices. These expressions give an explicit quantized APS inverse for each curvature term. Retagging the seventeen determinant lines with other integral normal weights cannot cancel all the normal curvature terms. An independent torsion probe also tests the effect of replacing the APS inverse by extra activated normal-charged Weyls.",
        "The field assignment is verified on marked quotient sectors with the stated spin and deck lift. The inverses fix physical local curvature as relative responses. Their torsion matching, the regulator where the stabilizer data change, and the common microscopic tensor and defect gluing law remain open. G1–G8 remain open.",
        f"Certificate SHA-256 core `{report['core_sha256']}`.",
    ]
    return "\n\n".join(paragraphs) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write the JSON certificate and Markdown report")
    args = parser.parse_args()
    report = build_report()
    if args.write:
        OUT_JSON.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8", newline="\n")
        OUT_MD.write_text(render_markdown(report), encoding="utf-8", newline="\n")
    print(json.dumps({"version": report["version"], "core_sha256": report["core_sha256"],
                      "closed_gates": report["terminal_decision"]["closed_gates"]}, indent=2))


if __name__ == "__main__":
    main()
