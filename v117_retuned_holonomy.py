"""Retune the compensated lift on one protected mass pair and one empty orbit."""

from fractions import Fraction

import sympy as sp

import susy_v113_compact_wall_monodromy_audit as compact
from v92_c4_section_eta_certificate import fermion_lens_test
from v116_smooth_dr_lens import charge_census


def check_shift(block, r_block, finite_row, parity, shift, baseline_phase):
    """Check the block-level shift on the actual space group representation."""
    projectors, matrix = compact.projectors, compact.matrix
    dimension = block["hyper_count"]
    identity = sp.eye(2 * dimension)
    phase = sp.I**shift
    twist = projectors.symplectic_embed(phase * sp.eye(dimension))
    generator = matrix(block["underlying_flavor"]["A"])
    translations = [matrix(block["underlying_flavor"][key]) for key in ("U", "V")]
    external = matrix(block["underlying_flavor"]["external_k"])
    r_lift = matrix(r_block["R_flavor"])
    commutes = [generator, *translations, external, r_lift, matrix(parity["P265_matrix"])]
    normal_projector = sp.diag(*(matrix(block["constant_projectors"][key]) for key in ("plus", "minus")))
    d_plus = matrix(finite_row["D_flavor_plus"])
    old_d = projectors.symplectic_embed(d_plus)
    new_d = projectors.clean(twist * old_d)
    j = projectors.symplectic_form(dimension)
    require = compact.require
    require(all(twist * operation == operation * twist for operation in (*commutes, old_d, normal_projector))
            and twist**4 == new_d**4 == identity and twist.conjugate().T * twist == identity
            and twist.T * j * twist == j and j * twist.conjugate() == twist * j,
            "retuned block fails space-group, projector or quaternionic descent")
    b_retuned = projectors.clean(generator * new_d)
    u, v = translations
    require(projectors.zero(b_retuned * u - v * b_retuned)
            and projectors.zero(b_retuned * v - u.inv() * b_retuned)
            and projectors.zero(b_retuned**4 + identity),
            "retuned compensated rotation changes the inherited relators")
    require(projectors.zero(normal_projector.applyfunc(sp.conjugate) - normal_projector)
            and normal_projector**2 == normal_projector, "constant projection changed")
    factor = compact.scalar_power(
        compact.ZETA, block["q_magnitude"] - 2 * r_block["flavor_rho_mod4"])
    actual = projectors.clean(factor * d_plus)
    require(actual == baseline_phase * sp.eye(dimension), "old spectral weight changed")
    return {
        "positive_dimension": dimension,
        "old_phase": str(baseline_phase),
        "new_phase": str(phase * baseline_phase),
        "constant_N1_rank": int(normal_projector.rank()),
        "symplectic_shift_exponent": shift % 4,
        "updated_space_group_relators_verified": True,
    }


def split_pair_correction():
    """Use the exact V114 flat-K reduction with the retuned mass pair."""
    x, y, h, beta = sp.symbols("x y h beta")
    # L^3-L^-1 through degree four, for x=L-1 on a five-complex.
    low = (1 + 3*x + 3*x*x) - (1-x+x*x)
    # u times 4x=-6uyx from the order-four geometric sum. y has c1=-beta.
    reduced = sp.expand(low - x*(4 + 6*y))
    minus_c2 = sp.expand(reduced.subs({x: h, y: -beta}))
    compact.require(reduced == 2*x*x - 6*x*y and minus_c2 == 2*h*h + 6*h*beta,
                    "retuned split K-theory class changed")
    return {
        "retuned_pair_representations": ["L2 tensor rho", "L2^3 tensor rho^-1"],
        "new_flat_K_term": "(rho^-1-1)([L2]^3-[L2]^-1)",
        "degree_four_minus_c2": str(minus_c2),
        "physical_exponent": "Reduce -(a_D/4)*(2*h^2+6*h*beta). The h^2 pairing vanishes by the spin Wu relation.",
        "retune_sign": "(-1)^<a_bar h_bar beta_bar,[Y]>",
        "total_retuned_sign": "(-1)^<a_bar h_bar c1(E_c)_bar,[Y]>",
        "Bockstein_only_witness_new_phase": 1,
        "old_flux_witness_new_phase": -1,
    }


def build_retuned_lift(inputs, group, compact_lift):
    """Return a frozen-representation witness and its pure and split tests."""
    require = compact.require
    source = inputs["v92_route"]["smooth_singlet_projectors"]
    blocks = source["eleven_mode_normal_aligned_witness"]["direct_sum_blocks"]
    r_blocks = inputs["v93_route"]["smooth_R_and_wall_mass_extension"]["singlet_R_extension"][
        "compressed_direct_sum_blocks"
    ]
    parity_blocks = inputs["v102_route"]["finite_VEV_stabilizer"][
        "locked_flavor_parity_and_frozen_projectors"
    ]["compressed_blocks"]
    flavor = compact_lift["flavor_checks"]
    require(compact_lift["R_compensated_variant"]["B_R_theta"] == "1"
            and compact_lift["full_cover_power_and_relator_bits"]["D4"] == [0, 0, 1, 0, 0, 0, 1]
            and group["mass_bundle_action"]["W_wall"] == "Phi_- * (S2^T S6 + S4^T S4/2)",
            "the frozen supersymmetry, group kernel or mass tensor changed")
    operators = inputs["f102_driver"]["source_bound_operator_network"]
    require({row["id"] for row in operators if row["include_in_constant_tensor_system"]
             and set(row["factors"]) & {"S2", "S4", "S6"}} == {"V93_kappa", "V93_lambda"},
            "a further written operator restricts the retuned phase")
    affected = {}
    empty_orbit_count = 0
    parity_odd_count = 0
    q6_probes = {}
    for item, r_item, row, parity in zip(blocks, r_blocks, flavor["all_H267_block_rows"], parity_blocks,
                                         strict=True):
        block = item["certificate"]
        name = row["name"]
        require(item["copies"] == r_item["copies"] == row["copies"] == parity["copies"]
                and block["q_magnitude"] == row["charge_magnitude"] == parity["q_magnitude"]
                and block["kind"] == row["kind"] == parity["kind"]
                and block["m"] == parity["m"], "retune source blocks differ")
        parity_odd_count += (1 - parity["P265_sign"]) * row["copies"] * block["hyper_count"] // 2
        if row["kind"] == "four_orbit":
            proj = compact.matrix(block["constant_projectors"]["plus"])
            partner = compact.matrix(block["constant_projectors"]["minus"])
            require(proj.is_zero_matrix and partner.is_zero_matrix, "an orbit is populated")
            empty_orbit_count += row["copies"]
        if name in ("S2", "S6") or (row["kind"] == "four_orbit" and row["charge_magnitude"] == 0):
            shift = -1 if name == "S6" else 1
            affected[name or "q0_four_orbit"] = check_shift(block, r_item["certificate"], row, parity, shift, 1)
            require(row["copies"] > 1, "cannot retune one copy while leaving the others unchanged")
        if row["charge_magnitude"] == 6:
            q6_probes[row["kind"]] = compact.matrix(row["D_flavor_plus"])
    require(set(affected) == {"S2", "S6", "q0_four_orbit"} and empty_orbit_count == 64 and parity_odd_count == 265
            and [affected[key]["constant_N1_rank"] for key in ("S2", "S6", "q0_four_orbit")] == [1, 1, 0],
            "the modified copies do not have the planned zero-mode support")
    require(q6_probes["four_orbit"] == sp.eye(4) and q6_probes["line"] == sp.Matrix([[sp.I]]),
            "an original q6 independence witness cannot be retained")
    modes = flavor["selected_constant_mode_phases"]
    require(sum(row["multiplicity"] for row in modes.values()) == 11
            and all(row["B_R_scalar_phase"] == "1" for row in modes.values())
            and modes["S6"]["multiplicity"] == 3, "the old constant-mode phases changed")
    # Choose corresponding basis entries in the written identity S2-S6 tensor.
    s2, s6 = sp.diag(sp.I, 1, 1), sp.diag(-sp.I, 1, 1)
    require(s2.T * s6 == sp.eye(3), "a retuned pair violates the protected mass")

    old_census = charge_census(inputs, compact_lift)
    hyper = old_census["hyper"].copy()
    for entry in affected.values():
        weight = int(entry["symplectic_shift_exponent"])
        hyper[0] -= entry["positive_dimension"]
        hyper[weight] += entry["positive_dimension"]
    vector = old_census["vector"]
    delta = [h-v for h, v in zip(hyper, vector, strict=True)]
    o, e = delta[1] + delta[3], delta[2]
    lenses = [fermion_lens_test({"hyper_minus_vector": delta}, 4, shift) for shift in (0, 2)]
    require((o, e) == (16, 6) and all(Fraction(row["MM_bare_fermion_phase_exponent_mod1"]) == 0 for row in lenses)
            and sum(hyper) == 300 and sum(vector) == 56
            and inputs["v91"]["quantized_scout"]["H_V_T"] == [300, 56, 1],
            "the new finite weights fail anomaly or rank matching")
    return {
        "changed_single_copies": affected,
        "independent_C4": "An unchanged S6 copy still differs from q6 four-orbits by relative phase i. Their common gauge and R characters agree. The q0 modified and unmodified empty orbits give a second independent check.",
        "protected_constant_modes": 11,
        "unchanged_P265_odd_hypers": parity_odd_count,
        "P265_pure_test": "The F103 P265-only anomaly is unchanged: the three shifts commute with its saved matrices.",
        "mass_and_VEVs": "Phi_± and all other VEVs retain their phases. In the written S2^T S6 tensor one matched pair has phases i,-i, and S4 is unchanged.",
        "coefficient_change": "The new lift keeps A,U,V, external charges, the gauge part of D_R and all boson ranks. These finite characters do not change the inherited ordinary smooth gauge-gravity polynomial.",
        "quotient_fourth_power_kernel_preserved": True,
        "H_V_T": [300, 56, 1],
        "hyper_weights": hyper,
        "vector_weights": vector,
        "odd_and_charge_two_difference": [o, e],
        "lens_eta_tests": lenses,
        "pure_ordinary_inverse_required": False,
        "split_pair_correction": split_pair_correction(),
        "scope": "Smooth finite matrices and written mass operators on the inherited compactification, with pure ordinary Spin x C4 and split-fermion anomaly tests. A quantum or nonlinear six-dimensional lift with arbitrary mixed gauge bundles remains unestablished.",
    }
