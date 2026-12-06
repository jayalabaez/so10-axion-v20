"""Auxiliary continuation of the V118 ordinary smooth fermion inverse."""

from collections import Counter
from itertools import combinations

import sympy as sp

import susy_v113_compact_wall_monodromy_audit as compact
from susy_v70_spin11_localized_parent_spin_flavor_completion_audit import (
    VECTOR_SECTORS,
    full_11_zero_modes,
)
from v116_smooth_dr_lens import charge_census


def translation_census(inputs, compact_lift, retune):
    """Verify fourth powers on all the physical complex-half coefficient bundles."""
    p = compact.projectors
    require = compact.require
    source = inputs["v92_route"]["smooth_singlet_projectors"]
    blocks = source["eleven_mode_normal_aligned_witness"]["direct_sum_blocks"]
    singlet = Counter()
    for item in blocks:
        block = item["certificate"]
        n = block["hyper_count"]
        raw = block["underlying_flavor"]
        k = compact.matrix(raw["external_k"])
        u, v = (p.clean(compact.matrix(raw[key])*k**2) for key in ("U", "V"))
        require(u.is_diagonal() and v.is_diagonal()
                and u**4 == v**4 == sp.eye(2*n),
                "the frozen H267 translations do not have the required fourth powers")
        for j in range(n):
            singlet[str(u[j, j]), str(v[j, j])] += item["copies"]
    require(singlet == {("I", "-1"): 64, ("-1", "I"): 64, ("-I", "-1"): 64,
                        ("-1", "-I"): 64, ("1", "1"): 11},
            "the effective H267 translation spectrum changed")

    # The vector weights are real on translations. The external phase and
    # the H_AC flavor phase cancel on each charged hyper complex half.
    states = [row["w"] for row in VECTOR_SECTORS for _ in range(row["dimension"])]
    gauge = Counter(left*right for left, right in combinations(states, 2))
    gauge[1] += 1
    w_source = inputs["v93_route"]["smooth_R_and_wall_mass_extension"][
        "old_smooth_bulk_R_extension"
    ]["H_AC_exponents_mod8"]
    charges = inputs["v91"]["quantized_scout"]["bulk_vector_charge_magnitudes"]
    h3 = Counter()
    for exponent, charge in zip(w_source[:3], charges, strict=True):
        factor = compact.scalar_power(compact.ZETA, exponent+2*charge)
        require(factor == 1, "the H3 flavor and external translation signs no longer cancel")
        h3.update(factor*entry for entry in states)
    require(gauge == {1: 26, -1: 30} and h3 == {1: 15, -1: 18},
            "the nonsinglet translation spectrum changed")
    require(retune["H_V_T"] == [300, 56, 1]
            and retune["quotient_fourth_power_kernel_preserved"]
            and all(row["updated_space_group_relators_verified"]
                    for row in retune["changed_single_copies"].values()),
            "the retuned homogeneous operators do not match the frozen split family")
    require(compact_lift["nonsinglet_relators"]["does_A_commute_with_B_outside_H267"],
            "the compensated nonsinglet rotation data changed")
    return {
        "count_convention": "Complex halves of the physical symplectic Majorana-Weyl operators.",
        "vector_joint_translation_counts": {str((q, q)): count for q, count in sorted(gauge.items())},
        "H3_joint_translation_counts": {str((int(q), int(q))): count for q, count in sorted(h3.items())},
        "H267_joint_translation_counts": {",".join(key): count for key, count in sorted(singlet.items())},
        "all_fourth_powers_identity": True,
        "coefficient_ranks_V_H3_H267": [sum(gauge.values()), sum(h3.values()), sum(singlet.values())],
    }


def naive_sign_witness(inputs, compact_lift):
    """Test the single sign twist without first untwisting the physical translations."""
    require = compact.require
    seed = inputs["v88"]["B_neutral_Gammahat_lift"]["projector_reconstruction"]["rows"]
    shifts = charge_census(inputs, compact_lift)["H3_compensated_hyper_shifts"]
    charges = inputs["v91"]["quantized_scout"]["bulk_vector_charge_magnitudes"]
    roots = {row["name"]: row["q_exp_mod4"] for row in VECTOR_SECTORS}
    fields = []
    for entry, shift, charge in zip(seed, shifts, charges, strict=True):
        zero = full_11_zero_modes(entry["m"], -1)
        for sign, key in ((1, "plus_zero_sectors"), (-1, "minus_column_sectors")):
            for sector in zero[key]:
                fields.append({"hyper": entry["hyper"], "side": sign,
                               "L2_exponent": sign*charge//2,
                               "D_R_charge_mod4": sign*(shift-roots[sector]) % 4,
                               "bundle": "E_c" if (sector == "color_hol") == (sign == 1) else "E_c^dual"})
    require(fields == [
        {"hyper": "A", "side": 1, "L2_exponent": 3, "D_R_charge_mod4": 0, "bundle": "E_c"},
        {"hyper": "B", "side": -1, "L2_exponent": -2, "D_R_charge_mod4": 3, "bundle": "E_c"},
        {"hyper": "C", "side": 1, "L2_exponent": 3, "D_R_charge_mod4": 0, "bundle": "E_c^dual"},
    ], "the sign-flipped H3 zero-mode bundle changed")

    states = [(row["name"], row["q_exp_mod4"], row["w"])
              for row in VECTOR_SECTORS for _ in range(row["dimension"])]
    v_count = 0
    sigma = []
    for (left, ql, wl), (right, qr, wr) in combinations(states, 2):
        if wl*wr == -1:
            if (ql+qr) % 4 == 0:
                v_count += 1
            if (ql+qr) % 4 == 3:
                sigma.append((left, right, (-ql-qr) % 4))
    require(sigma == [("singlet", "color_anti", 1)]*3 and v_count == 12,
            "the sign-flipped adjoint zero-mode bundle changed")
    # Both sphere generators square to zero, and their mixed product pairs to one.
    u, v = sp.symbols("u v")
    twice_character = 6*u**2-2*u*v  # ch_2(E_c (L2^-2 - 1))
    index = int(sp.Poly(twice_character, u, v).coeff_monomial(u*v))
    require(index % 4 == 2, "the sign-only auxiliary choice became invisible")
    return {
        "H3_zero_modes_of_epsilon_times_frozen_lift": fields,
        "adjoint_D_R_neutral_zero_mode_complex_dimension": v_count,
        "charged_adjoint_zero_mode": "E_c^dual tensor rho",
        "surviving_relative_flat_K_factor": "(rho^-1-1)[E_c]([L2]^-2-1)",
        "witness": "S1 x S2 x S2, primitive rho on S1, h=u, c1(E_c)=v, c1(E_w)=u-v.",
        "characteristic_terms_in_index": str(twice_character),
        "sphere_product_index": index,
        "relative_phase": "-1",
        "scope": "A test of the sign-only lift with unchanged physical coefficient matrices, not an obstruction to other auxiliary lifts.",
    }


def build_auxiliary_compact_index(inputs, compact_lift, retune):
    """Build the formal split-trivial extension with the actual horizontal tags."""
    require = compact.require
    counts = translation_census(inputs, compact_lift, retune)
    rot = sp.Matrix([[0, -1], [1, 0]])
    scale = 4*sp.eye(2)
    parity = sp.Matrix([[1, 1]])
    require(rot**4 == sp.eye(2) and scale*rot == rot*scale
            and all(int(entry) % 2 == 0 for entry in parity*rot-parity),
            "the multiplication map or auxiliary sign fails a space-group relation")
    d4 = compact_lift["full_cover_power_and_relator_bits"]["D4"]
    require(d4 == [0, 0, 1, 0, 0, 0, 1]
            and compact_lift["R_compensated_variant"]["B_R_theta"] == "1",
            "the horizontal compensated quotient data changed")
    # Product Dirac block on one nonzero paired vertical level.
    lam, mu = sp.symbols("lambda mu", real=True)
    block = sp.Matrix([[lam, mu], [mu, -lam]])
    require(block.trace() == 0 and block**2 == (lam**2+mu**2)*sp.eye(2),
            "the paired block does not have symmetric spectrum")
    return {
        "frozen_translation_spectrum": counts,
        "sign_only_projection_test": naive_sign_witness(inputs, compact_lift),
        "coefficient_pullback": {
            "space_group_endomorphism": "U->U^4, V->V^4, A->A on the vertical coefficient action.",
            "geometric_model": "Pull the coefficient bundle back by the fiber map z->4z on the marked square torus; keep the original geometry, tangent spinor and base bundle.",
            "labels": "The affine lift preserving z00 sends A by a translation of even parity, and the quarter-turn preserves the sign on the translation lattice.",
            "horizontal_transport": "The V118 reduced G bundle and the independent D_R,P265 actions are unchanged. In a lifted chart B_R=A*D_R retains its rotation and horizontal factor.",
            "quotient_kernel": "The central kernel still annihilates the full spinor modules. The scalar sign is trivial on the kernel and real, so it preserves the quaternionic coefficient structures.",
            "epsilon": {"U": -1, "V": -1, "A": 1, "B_R": 1},
            "auxiliary_effective_translation_phases": [-1, -1],
            "vertical_zero_mode_count": 0,
            "opposite_sign_spectral_pair_eigenvalues": ["sqrt(lambda^2+mu^2)", "-sqrt(lambda^2+mu^2)"],
            "reference": "With the same tangent and G data and identical auxiliary vertical lift, set the two independent horizontal flat bundles to trivial. Both signed eta values vanish after split projection.",
            "normalization": "Use the opposite signed physical SMW determinant combination H3+H267−V. On the ordinary smooth slice with no spatial data this is V118: charge-conjugate seven-dimensional twists have identical spectrum, so halving the full traces returns the complex halves. On split, pairing holds before taking the SMW half.",
            "smooth_limit": "The ordinary smooth restriction of the auxiliary phase is the V118 full inverse for the reduced G bundle and both finite lines.",
            "split_relative_phase": "1",
        },
        "background_scope": "Marked product-metric split square torus/orbifold families with no vertical gauge curvature and with independent base gauge and finite data as in V118.",
        "microscopic_action_constructed": False,
        "nonsplit_phase_evaluated": False,
        "primary_sources": [
            "https://arxiv.org/abs/hep-th/9405012",
            "https://arxiv.org/abs/1808.01334",
            "https://arxiv.org/pdf/0901.0381",
        ],
    }
