"""Rebuild the retuned C4 and locked P265 joint smooth character census."""

from fractions import Fraction
from itertools import product

import sympy as sp

import susy_v113_compact_wall_monodromy_audit as compact
import v102_full_vev_finite_stabilizer_audit as parity
from v103_locked_parity_quantum_boundary_audit import rp7_complex_xi
from v116_smooth_dr_lens import charge_census
from v92_c4_section_eta_certificate import reduced_dirac_xi, u_wcs_relative_action


def tagged_census(inputs, compact_lift, retune):
    """Count physical SMW halves with both finite characters from the saved blocks."""
    frozen_parity = inputs["v102_route"]["finite_VEV_stabilizer"]["locked_flavor_parity_and_frozen_projectors"]
    require = compact.require
    require(frozen_parity["P265_on_other_old_smooth_sectors"] ==
            "identity on H3 vector hypers and the gauge sector; the full H267 action is the displayed involution, not merely a sign on nine arbitrarily added fields",
            "the inherited H3 or gauge parity changed")
    changes = retune["changed_single_copies"]
    require(set(changes) == {"S2", "S6", "q0_four_orbit"}
            and retune["quotient_fourth_power_kernel_preserved"], "the finite retune changed")
    require(parity.quotient(parity.lift_element((1, 4, 2))) == parity.quotient(parity.P265)
            and parity.quotient(parity.torus_scale(parity.P265, 2)) == parity.ZERO
            and len({parity.quotient(parity.torus_add(parity.torus_scale(parity.FERMION, f),
                                                   parity.torus_scale(parity.P265, p)))
                     for f, p in product(range(2), repeat=2)}) == 4,
            "the locked involution or its distinction from spin parity changed")
    phases = (1, sp.I, -1, -sp.I)
    old = charge_census(inputs, compact_lift)
    hyper = [old["H3_complex_half"].copy(), [0]*4]
    vector = [old["vector"].copy(), [0]*4]
    with_shift = set()
    for row, locked in zip(compact_lift["flavor_checks"]["all_H267_block_rows"],
                           frozen_parity["compressed_blocks"], strict=True):
        n, q, copies = (row[key] for key in ("hypermultiplets_per_copy", "charge_magnitude", "copies"))
        require((n, q, copies, row["kind"]) ==
                (locked["hypers_per_copy"], locked["q_magnitude"], locked["copies"], locked["kind"]),
                "the frozen finite and locked parity blocks no longer align")
        sign = locked["P265_sign"]
        p_matrix = compact.matrix(locked["P265_matrix"])
        require(sign in (1, -1) and p_matrix == sign*sp.eye(2*n),
                "locked parity is not the saved quaternionic block sign")
        factor = compact.scalar_power(compact.ZETA, q - 2*row["Rtilde_flavor_exponent_mod4"])
        d = compact.projectors.clean(factor*compact.matrix(row["D_flavor_plus"]))
        require(d.rows == n and d.is_diagonal(), "compensated finite matrix is not diagonal on the complex half")
        tag = row["name"]
        if row["kind"] == "four_orbit" and q == 0:
            tag = "q0_four_orbit"
        changed = changes.get(tag)
        shift = changed["symplectic_shift_exponent"] if changed else 0
        p = (1-sign)//2
        for k in range(n):
            exponent = phases.index(d[k, k])
            hyper[p][exponent] += copies - int(changed is not None)
            if changed:
                hyper[p][(exponent+shift) % 4] += 1
        if changed:
            require(copies > 1 and changed["positive_dimension"] == n
                    and changed["updated_space_group_relators_verified"]
                    and tag not in with_shift, "one-copy retune is not the verified block shift")
            with_shift.add(tag)
        if tag == "q0_four_orbit":
            require(sign == -1 and shift == 1 and d == sp.eye(n)
                    and changed["constant_N1_rank"] == 0,
                    "the pair of equally tagged neutral orbits has lost the primitive phase probe")
    require(with_shift == set(changes)
            and [sum(a) for a in zip(*hyper, strict=True)] == retune["hyper_weights"]
            and vector[0] == retune["vector_weights"], "joint census differs from V117")
    difference = [[h-v for h, v in zip(hrow, vrow, strict=True)]
                  for hrow, vrow in zip(hyper, vector, strict=True)]
    require(difference == [[-13, 1, -10, 1], [235, 5, 16, 9]],
            "the expected joint hyper-minus-vector weights changed")
    return {
        "parity_row_order": [0, 1],
        "C4_column_order": [0, 1, 2, 3],
        "hyper": hyper,
        "vector": vector,
        "hyper_minus_vector": difference,
        "independence": "An unchanged and retuned q=0 four-orbit copy have identical spin, gauge, R and P265 actions and differ by i under D_R. Thus any relation with a power of D_R forces that power to be 0 mod4. The F102 quotient separately distinguishes P265 from the spin and gauge centers.",
        "parity_square_and_center_relation": "P265^2=1; P265=Rtilde^2 k^4 f in the frozen quotient.",
    }


def restriction(census, power, parity_bit, order, spin):
    """Return the rank-zero reduced xi exponent on one cyclic restriction."""
    if order == 4:
        weights = [reduced_dirac_xi(4, q, 2*spin) for q in range(4)]
        c4_step = 1
    else:
        weights = [rp7_complex_xi(q, spin)-rp7_complex_xi(0, spin) for q in range(2)]
        c4_step = 2
    counts = [0]*order
    for p, row in enumerate(census):
        for q, count in enumerate(row):
            exponent = (power*q+2*parity_bit*p) % 4
            compact.require(exponent % c4_step == 0, "cyclic bundle does not define the specified subgroup")
            counts[exponent//c4_step] += count
    return counts, (-sum(count*weight for count, weight in zip(counts, weights, strict=True))) % 1


def cyclic_witnesses(census):
    """Evaluate the axes and both diagonal restrictions with both spin lifts."""
    rows = {}
    for key, order, a, b in (("C4_diagonal", 4, 1, 1), ("C2_Klein_diagonal", 2, 2, 1)):
        lifts = []
        for spin in range(2):
            counts, bare = restriction(census, a, b, order, spin)
            _, c4 = restriction(census, a, 0, order, spin)
            _, p = restriction(census, 0, b, order, spin)
            lifts.append({
                "spin_lift": spin,
                "diagonal_hyper_minus_vector_by_charge": counts,
                "bare_exponent_mod1": str(bare),
                "C4_axis_exponent_mod1": str(c4),
                "P265_axis_exponent_mod1": str(p),
                "mixed_exponent_mod1": str((bare-c4-p) % 1),
            })
        rows[key] = lifts
    expected = {"C4_diagonal": (("3/4", "1/4"), ("1/2", "1/2")),
                "C2_Klein_diagonal": (("13/16", "3/16"), ("1/4", "3/4"))}
    for key, (bare, mixed) in expected.items():
        compact.require(tuple(r["bare_exponent_mod1"] for r in rows[key]) == bare
                        and tuple(r["mixed_exponent_mod1"] for r in rows[key]) == mixed,
                        "the mixed diagonal lens phases changed")
    c4_actions = {u_wcs_relative_action(4, label, linking_sign=orientation)
                  for label in product(range(4), repeat=2) for orientation in (1, -1)}
    # Same ordinary spin C2 as F103: lambda=half p1 is zero modulo two.
    c2_actions = {Fraction(a*b, 2) for a, b in product(range(2), repeat=2)}
    compact.require(c2_actions == {Fraction(0), Fraction(1, 2)}
                    and all(Fraction(row["mixed_exponent_mod1"]) not in c2_actions
                            for row in rows["C2_Klein_diagonal"]),
                    "an ordinary even-U refinement unexpectedly matches the Klein obstruction")
    return {
        "spin_lens_restrictions": rows,
        "all_even_U_C4_exponents_mod1": [str(v) for v in sorted(c4_actions)],
        "all_even_U_C2_exponents_mod1": [str(v) for v in sorted(c2_actions)],
        "even_U_fails_even_after_pure_axis_responses": True,
        "no_go_scope": "Standard even-U degree-four refinements on the ordinary smooth finite slice; no claim about full orbifold admissibility or extra invertible sectors.",
    }


def build_joint_parity(inputs, compact_lift, retune):
    census = tagged_census(inputs, compact_lift, retune)
    return {
        "smooth_joint_group": "Ordinary Spin x C4_D_R x C2_P265",
        "tagged_census": census,
        **cyclic_witnesses(census["hyper_minus_vector"]),
    }
