"""Project the reconstructed H267 coefficient bundles in all four marked parity sectors."""

from collections import Counter
from itertools import product

import sympy as sp

import susy_v113_compact_wall_monodromy_audit as compact
import v92_singlet_projector_certificate as projectors


require = compact.require
PHASES = (1, sp.I, -1, -sp.I)


def coefficient_block(block, rotation, r_flavor, parity):
    """Recover geometric, determinant and horizontal actions on Weyl flavors."""
    af, uf, vf, external = (compact.matrix(block["underlying_flavor"][key])
                            for key in ("A", "U", "V", "external_k"))
    n, k = block["hyper_count"], block["q_magnitude"]//2
    identity = sp.eye(2*n)
    clean = projectors.clean
    u, v = (clean(translation*external**2) for translation in (uf, vf))
    dr = clean(external*af.inv()*rotation*r_flavor.inv())
    a = clean(af/compact.ZETA)
    require(clean(rotation*uf-vf*rotation).is_zero_matrix
            and clean(rotation*vf-uf.inv()*rotation).is_zero_matrix
            and clean(rotation**4+identity).is_zero_matrix
            and clean(af*rotation-rotation*af).is_zero_matrix
            and clean(parity+r_flavor**2).is_zero_matrix
            and dr**4 == parity**2 == identity
            and all(dr*g == g*dr and parity*g == g*parity for g in (a, u, v)),
            "a horizontal or geometric flavor relation changed")

    # The actual SMW hyperino coefficients use dual flavor. On the chosen
    # vertical spin half, swapping the symplectic halves gives precisely the
    # left Weyl coefficients. The other spin half is its conjugate.
    flip = sp.zeros(2*n)
    flip[:n, n:] = flip[n:, :n] = sp.eye(n)
    hyperino_a = sp.kronecker_product(
        sp.diag(compact.ZETA, compact.ZETA**-1), af.inv().T
    )
    require(clean(hyperino_a) == compact.matrix(block["strata"]["z00"]["hyperino_matrix"]),
            "the V92 hyperino rotation no longer agrees with its geometric lift")
    d_charge = sp.diag(*([k]*n+[-k]*n))
    require(all(clean(candidate-expected).is_zero_matrix for candidate, expected in (
        (flip*hyperino_a[2*n:, 2*n:]*flip, a), (flip*u.inv().T*flip, u),
        (flip*v.inv().T*flip, v), (flip*dr.inv().T*flip, dr),
        (flip*parity.inv().T*flip, parity), (-flip*d_charge*flip, d_charge),
    )), "the actual left Weyl hyperino and scalar coefficients disagree")
    require(a == sp.diag(*(compact.matrix(block[key]["A"]) for key in ("effective_plus", "effective_minus_column")))
            and u == sp.diag(*(compact.matrix(block[key]["U"]) for key in ("effective_plus", "effective_minus_column")))
            and v == sp.diag(*(compact.matrix(block[key]["V"]) for key in ("effective_plus", "effective_minus_column"))),
            "the V92 scalar geometric matrices changed")
    require(all(x.is_diagonal() for x in (d_charge, dr, parity))
            and all(e in PHASES for e in dr.diagonal())
            and all(e in (-1, 1) for e in parity.diagonal()),
            "the finite tag basis no longer has valid characters")
    weights = tuple((int(kq), PHASES.index(r), (1-int(p))//2)
                    for kq, r, p in zip(d_charge.diagonal(), dr.diagonal(), parity.diagonal(), strict=True))
    return (a, u, v, dr, parity, weights)


def inherited_variants(inputs, compact_lift, retune, replacement_counts):
    """Recover every retuned inherited block and account for removed copies."""
    given = inputs["v92_route"]["smooth_singlet_projectors"]["eleven_mode_normal_aligned_witness"][
        "direct_sum_blocks"
    ]
    r_rows = inputs["v93_route"]["smooth_R_and_wall_mass_extension"]["singlet_R_extension"][
        "compressed_direct_sum_blocks"
    ]
    parity_rows = inputs["v102_route"]["finite_VEV_stabilizer"]["locked_flavor_parity_and_frozen_projectors"][
        "compressed_blocks"
    ]
    flavor_rows = compact_lift["flavor_checks"]["all_H267_block_rows"]
    changes = retune["changed_single_copies"]
    frozen = Counter()
    yielded = []
    removed = Counter()
    for item, r_item, p_row, saved in zip(given, r_rows, parity_rows, flavor_rows, strict=True):
        block, r_block = item["certificate"], r_item["certificate"]
        n, k = block["hyper_count"], block["q_magnitude"]//2
        total, kind, name = item["copies"], block["kind"], saved["name"]
        require(total == r_item["copies"] == p_row["copies"] == saved["copies"]
                and 2*k == p_row["q_magnitude"] == saved["charge_magnitude"] == r_block["q_magnitude"]
                and kind == p_row["kind"] == saved["kind"] == r_block["kind"]
                and n == saved["hypermultiplets_per_copy"] == r_block["hyper_count_per_block"]
                and block["m"] == r_block["m"] == p_row["m"],
                "the frozen flavor sources do not align")
        if kind == "four_orbit" and k == 0:
            name = "q0_four_orbit"
        change = changes.get(name)
        shifted = [(int(change["symplectic_shift_exponent"]), 1)] if change else []
        for shift, count in [(0, total-int(change is not None)), *shifted]:
            af = compact.matrix(block["underlying_flavor"]["A"])
            d_plus = projectors.clean(sp.I**shift*compact.matrix(saved["D_flavor_plus"]))
            bf = projectors.clean(af*projectors.symplectic_embed(d_plus))
            rf = compact.matrix(r_block["R_flavor"])
            p_matrix = compact.matrix(p_row["P265_matrix"])
            coefficients = coefficient_block(block, bf, rf, p_matrix)
            weights = coefficients[-1][:n]
            for weight in weights:
                frozen[weight] += count
            if kind == "four_orbit":
                require(len(set(weights)) == 1 and weights[0][2] == 1,
                        "an old replaced orbit no longer has uniform finite tags")
                key = k, weights[0][1]
                replace = replacement_counts.get(key, 0)
                require(replace <= count and (not replace or removed[key] == 0),
                        "a replacement is no longer supported by its source copy bucket")
                count -= replace
                if replace:
                    removed[key] += replace
            if count:
                yielded.append((count, coefficients))
    require(removed == replacement_counts and sum(frozen.values()) == 267,
            "the V120 replacement inventory no longer matches the ancestor")
    return yielded, frozen


def added_variants(v120):
    """Bind each antiperiodic line to the actual V120 B and R matrices."""
    matter = v120["empty_orbit_reconstruction"]
    contract = projectors.source_contract(projectors.load_parents())
    replacement_counts = Counter()
    yielded = []
    for row in matter["replacement_orbits"]:
        k, old_r = row["L2_exponent"], row["old_rho_exponent_mod4"]
        replacement_counts[k, old_r] += 1
        require([line["m"] for line in row["lines"]] == list(range(4)),
                "the replacement no longer has one of each rotation phase")
        for line in row["lines"]:
            m, r, p = line["m"], line["rho_exponent_mod4"], line["sigma_exponent"]
            block = projectors.block_certificate(2*k, "line", m, -1, contract)
            coefficients = coefficient_block(
                block, compact.matrix(line["B_flavor"]), compact.matrix(line["R_flavor"]),
                (-1)**p*sp.eye(2)
            )
            require(coefficients[-1] == ((k, r, p), (-k, (-r) % 4, p)),
                    "a saved replacement has different determinant or finite tags")
            yielded.append((1, coefficients))
    require(len(yielded) == 28 and sum(replacement_counts.values()) == 7,
            "the reconstructed orbit count changed")
    return yielded, replacement_counts


def projected_weights(variants, alpha, tau):
    """Use actual simultaneous projectors rather than local eigenphase counts."""
    census = Counter()
    for copies, (a, u, v, dr, parity, weights) in variants:
        ap, up, vp = (a*parity**alpha, u*parity**tau, v*parity**tau)
        projectors.assert_square_relations(ap, up, vp)
        projector = projectors.constant_projector(ap, up, vp)
        require(projector*dr == dr*projector and projector*parity == parity*projector,
                "a spatial twist conflicts with a horizontal finite projection")
        for weight in sorted(set(weights)):
            select = sp.diag(*(int(w == weight) for w in weights))
            require(projector*select == select*projector,
                    "the physical joint gauge and finite weights cannot be projected")
            multiplicity = (projector*select).rank()
            if multiplicity:
                census[weight] += copies*multiplicity
    return census


def census_rows(counter):
    return [{"L2_exponent": k, "rho_exponent_mod4": r, "sigma_exponent": p, "multiplicity": int(n)}
            for (k, r, p), n in sorted(counter.items()) if n]


def build_marked_parity_spectrum(inputs, compact_lift, retune, v120, v118=None):
    """Compute all four physical projected singlet spectra on a marked product."""
    added, removal = added_variants(v120)
    inherited, frozen = inherited_variants(inputs, compact_lift, retune, removal)
    if v118 is not None:
        bound = v118["all_background_ordinary_smooth_index_response"]["tagged_H267"]
        require(frozen == {(row["L2_exponent"], row["rho_exponent_mod4"], row["sigma_exponent"]):
                            row["complex_halves"] for row in bound},
                "the ordinal unprojected ancestor tags differ from V118")
    variants = inherited+added
    full = Counter()
    for copies, coefficients in variants:
        for k, r, p in coefficients[-1][:len(coefficients[-1])//2]:
            full[k, r, p] += copies
    matter = v120["empty_orbit_reconstruction"]
    require(sum(full.values()) == 267
            and sum(n for (_, _, p), n in full.items() if p) == matter["remaining_H267_parity_odd_count"]
            and [sum(n for (q, _, _), n in full.items() if q == k) for k in range(5)]
            == matter["continuous_charge_counts_k0_through_k4"],
            "the reconstructed bulk census differs from V120")

    phi = Counter({(-4, 0, 0): 1, (4, 0, 0): 1})
    selected = Counter({(1, 0, 1): 2, (1, 1, 1): 1, (2, 0, 1): 3,
                        (3, 0, 1): 2, (3, 3, 1): 1})
    shifted = Counter({(-2, 0, 1): 1, (-3, 3, 1): 1, (3, 1, 1): 1})
    expected = {(0, 0): phi+selected, (0, 1): phi, (1, 0): phi, (1, 1): phi+shifted}
    if v118 is not None:
        require(sorted(k for (k, _, p), n in selected.items() if p for _ in range(n))
                == v118["parity_external_and_split_wall"]["retuned_split_joint_wall"][
                    "light_P_odd_L2_exponents"
                ], "the projected V118 parity spectrum changed")
    rows = []
    baseline = None
    for alpha, tau in product(range(2), repeat=2):
        census = projected_weights(variants, alpha, tau)
        require(census == expected[alpha, tau], "an actual spatial parity spectrum changed")
        if baseline is None:
            baseline = census
        diff = Counter(census)
        diff.subtract(baseline)
        rows.append({
            "alpha": alpha, "tau": tau,
            "local_isotropy_P_exponents": {"z00": alpha, "z11": alpha ^ tau, "z10": tau, "z01": tau},
            "H267_modes": census_rows(census),
            "delta_to_untwisted_H267_modes": census_rows(diff),
            "left_Weyl_count": int(sum(census.values())),
            "L2_first_and_third_chiral_moments": [
                int(sum(n*k**power for (k, _, _), n in census.items())) for power in (1, 3)
            ],
        })
    return {
        "spatial_action": "A becomes A P^alpha and both U and V gain P^tau, independently of the horizontal flat rho and sigma.",
        "physical_weyl_normalization": (
            "The actual hyperino uses dual flavor and both normal spin weights. In the "
            "left Weyl half, exchanging the conjugate coefficient halves matches the "
            "V92 plus and minus scalar matrices. The minus half reverses the determinant "
            "and D_R weight; the real P sign is unchanged. Each projected physical Weyl "
            "is counted once before any vacuum masses."
        ),
        "full_bulk_H267_complex_half_tags": census_rows(full),
        "spatial_sectors": rows,
        "scope": (
            "Marked split product with flat vertical gauge data and the given spatial "
            "parity decorations. All original and reconstructed H267 blocks are "
            "included. The unaltered nonsinglets and explicit preexisting wall fields "
            "are outside this singlet census."
        ),
    }
