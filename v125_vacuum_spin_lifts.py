"""Classify the horizontal sign lifts in the specified finite vacuum symmetry."""

from itertools import product
from pathlib import Path

import sympy as sp

import v102_full_vev_finite_stabilizer_audit as finite
from susy_v90_external_c8_quotient_daifreed_rees_equivariance_audit import load_bound
from susy_v113_compact_wall_monodromy_audit import matrix, require


ROOT = Path(__file__).resolve().parent
PARENTS = {
    "V101": ("SUSY_V101_COVER_LIFT_HIGGS_SECTION_SOLVABILITY_AUDIT.json",
             "a2c321a1889b312305dca187fda511892a2d0e9b3e9e9b18fbcd0a2b9cba42b6"),
    "V102": ("SUSY_V102_CUBIC_EXCLUSION_COMMON_TENSOR_TARGET_AUDIT.json",
             "3d3f664328d8e92b069ff75f2f9599287e65703fa37c565e998351e07ea6e79e"),
    "V103": ("SUSY_V103_NORMAL_PARITY_QUARTIC_TARGET_AUDIT.json",
             "cb5074dae5e38ea34c167d869050abd1926053c6bda229edf919b7d7f2e16e53"),
    "V120": ("SUSY_V120_GLOBAL_COVER_AND_BOUNDARY_AUDIT.json",
             "07c02e476e216e8b42bf1f7dbb69a050f4675734b3bf5f6612cb9a5c9c24c427"),
}


def vacuum_classification(v101, v102, v103):
    frozen = v101["frozen_space_group_cover_obstruction"]["bound_actual_frozen_data"]
    old = frozen["old_kernel_generators"]
    normal_descent = v103["normal_frame_tensor_representations"]["geometric_normal_descent"]
    require(old["D_geom"] == [1, 1, 0, 0, 0, 0, 0]
            and [old[name] for name in ("D_geom", "KT", "KS")] == normal_descent["kernel_generators_D_KT_KS"]
            and normal_descent["checks"]["D_geom_is_literal_identity_in_Spin6"],
            "The ambient tangent/normal center relation changed")
    record = v102["finite_VEV_stabilizer"]
    group = record["known_finite_subgroup"]
    require(group["coordinate_moduli"] == list(finite.MODULI)
            and group["generators"] == {"f_tangent_2pi": list(finite.FERMION), "k": list(finite.KGEN),
                                        "Rtilde": list(finite.RTILDE)}
            and finite.portable_sha(Path(finite.__file__)) == v102["artifact_hashes"][Path(finite.__file__).name],
            "The V102 generator representation or pinned methods changed")
    normal = (0, 1, 0, 0, 0, 0, 0, 0, 0)
    require(finite.quotient(normal) == finite.quotient(finite.FERMION)
            and not any(finite.quotient(finite.torus_add(normal, finite.FERMION))),
            "The normal sign does not equal the tangent spin sign in the quotient")
    action = record["written_action_and_full_VEV_stabilizer"]
    vevs = action["VEV_order"]
    registry = action["bound_V90_operator_registry"]
    charges = [(registry[name]["U1_8"], registry[name]["Z4R"]) for name in vevs]
    require(vevs == list(finite.VEVS) and charges == [(8, 0), (-8, 0), (4, 0), (6, 0), (-6, 0)],
            "The frozen five-VEV slice changed")
    saved = {tuple(row["f_k_R"]): row for row in action["all_64_VEV_tests"]}
    locked = tuple(group["P265_coordinates"])
    gauge = finite.torus_scale(finite.KGEN, 4)
    labels = {finite.quotient(locked): "P",
              finite.quotient(finite.torus_add(locked, gauge)): "P*k^4"}
    candidates = []
    for k, r in product(range(8), range(4)):
        word = (1, k, r)
        phases = [finite.component_exponent(word, q, charge) for q, charge in charges]
        require(phases == saved[word]["VEV_phase_exponents_mod8"], "A VEV character changed")
        if not any(phases) and not finite.theta_exponent(word):
            lift = finite.quotient(finite.lift_element(word))
            require(lift in labels and not any(finite.quotient(finite.torus_scale(lift, 2))),
                    "A vacuum lift differs from the two indicated central involutions")
            candidates.append({"f_k_R": list(word), "quotient_word": labels[lift]})
    require(candidates == [{"f_k_R": [1, 0, 2], "quotient_word": "P*k^4"},
                           {"f_k_R": [1, 4, 2], "quotient_word": "P"}],
            "The number of vacuum-preserving lifts changed")
    return candidates


def build_vacuum_spin_lifts(v122, v123, v124):
    old = {name: load_bound(ROOT / file, core) for name, (file, core) in PARENTS.items()}
    require(old["V103"]["input_core_hashes"]["v102_route"] == old["V102"]["core_sha256"]
            and old["V102"]["input_core_hashes"]["v101_route"] == old["V101"]["core_sha256"],
            "The center and vacuum lineage changed")
    candidates = vacuum_classification(old["V101"], old["V102"], old["V103"])
    geometry = v124["marked_affine_normal"]
    packet = v123["marked_projection_and_transport"]["ambient_spin_lift"]
    require(geometry["relative_horizontal_root_exponents_mod8"] == [0, 4]
            and not any(packet["normal_R_compensated_kernel_parities"].values())
            and packet["tangent_only_kernel_parities"]["D_geom"] == 1,
            "The V123/V124 comparison-root category changed")
    current = old["V120"]["empty_orbit_reconstruction"]
    tested = 0
    for orbit in current["replacement_orbits"]:
        for line in orbit["lines"]:
            r_flavor = matrix(line["R_flavor"])
            require(-r_flavor**2 == (-1)**line["sigma_exponent"]*sp.eye(2),
                    "A V120 replacement changed the locked parity relation")
            tested += 1
    census = v122["projected_H267_spectra"]["full_bulk_H267_complex_half_tags"]
    total = sum(row["multiplicity"] for row in census)
    odd = sum(row["multiplicity"]*row["sigma_exponent"] for row in census)
    require(tested == 28 and total == 267 and odd == current["remaining_H267_parity_odd_count"] == 240,
            "The reconstructed H267 comparison no longer distinguishes P from a common spin twist")
    return {
        "ancestor_cores": {name: core for name, (_, core) in PARENTS.items()},
        "vacuum_preserving_sign_lifts_inside_f_k_Rtilde": candidates,
        "number_of_fixed_f_one_generator_choices_tested": 32,
        "VEV_and_supercharge_test": (
            "Hold the base tangent and frozen vacuum frame fixed. A change of normal half-lift by "
            "a sign N equals f in the ambient quotient since N*f is D_geom. Test the words "
            "f*k^j*Rtilde^r. The five scalar charges are 8,-8,4,6,-6 with scalar R charge zero, "
            "so fixing their values permits j=0,4. Fixing theta then requires 4+2r=0 mod 8. "
            "The two remaining words differ by the Spin(11) gauge center k^4. This is an "
            "exhaustion for the named subgroup with the spectator holonomies held fixed."
        ),
        "actual_reconstruction": {"new_R_flavor_square_checks": tested,
                                  "H267_complex_halves": total, "P_odd_halves": odd,
                                  "P_even_halves": total-odd},
        "locked_branch": (
            "For the P choice use the V122 effective p shifted by lambda, the common horizontal "
            "comparison sign. The extra k^4 choice acts identically on all smooth fields of even "
            "external charge, including H267 and H3, but must be retained on odd-charge wall fields. "
            "Rtilde includes nontrivial flavor factors. It acts on the seventeen proposed lines "
            "through their specified finite charges where that reduced action is used."
        ),
        "pure_normal_diagnostic": (
            "A horizontal geometric sign at fixed base spin and internal lifts acts as the tangent "
            "spin sign on genuine ambient Weyls. In particular it multiplies both normal spin "
            "halves of each H267 hyperino by lambda. The unchanged vertical operators commute with "
            "this sign, so massive modes retain their paired spectrum. The tangent-only wall "
            "module instead needs a separately chosen base spin structure. Changing both tangent "
            "and normal lifts along the same lambda leaves all genuine ambient modules unchanged."
        ),
        "pure_normal_plus_R_center_diagnostic": (
            "With fixed base spin, multiplying the normal sign by the bare Sp(1)_R center keeps "
            "the chosen Sigma*r horizontal wall factor and theta fixed. Smooth H267 and H3 "
            "hyperinos are R singlets and still acquire lambda. R doublet spinors acquire two "
            "signs. The seventeen projected lines are insensitive to a sign through their even "
            "intrinsic normal powers when the compensated factor and other tags stay fixed. "
            "This bare pairing also reverses each smooth R-doublet hyperscalar, including the "
            "Phi VEVs, at otherwise fixed gauge and flavor holonomy. A nontrivial sign does not "
            "preserve the specified covariantly constant vacuum on that loop. It supplies an "
            "off-shell probe on the indicated marked reduction."
        ),
        "scope": (
            "These are horizontal twists after rebasing the marked oriented affine square and "
            "choosing compatible smooth spin lifts. The fixed compensated deck lift itself "
            "corresponds to no extra character. Relabeling a lift and varying the total spin "
            "structure are distinct operations. The classification concerns the given five "
            "VEV characters, fixed coefficients and the subgroup generated by f,k,Rtilde. "
            "General holonomy centralizers, nonlinear vacuum existence, and a common microscopic "
            "orbifold action remain open."
        ),
    }
