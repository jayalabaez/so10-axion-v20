"""Reconstruct empty orbits to cancel the ordinary smooth relative anomaly."""

from collections import Counter
from itertools import combinations, product
from math import comb

import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form

import susy_v113_compact_wall_monodromy_audit as compact
import v92_singlet_projector_certificate as projectors
from v118_full_smooth_index import tagged_singlets
from v120_determinant_reduction import parse_polynomial


REPLACEMENTS = (
    (0, 0, ((1, 0), (1, 0), (2, 0), (2, 0))),
    (2, 2, ((0, 0), (0, 1), (1, 0), (1, 0))),
    (3, 3, ((0, 0), (0, 0), (0, 0), (0, 0), (1, 0), (1, 1), (1, 1), (3, 0))),
    (4, 0, ((0, 0),)*10+((2, 0),)*2),
)
require = compact.require


def hypers_after_reconstruction(inputs, compact_lift, retune):
    """Bind the replacement inventory to the physical V118 signed spectrum."""
    frozen, census = tagged_singlets(inputs, compact_lift, retune)
    phases = (1, sp.I, -1, -sp.I)
    orbits = Counter()
    for row in compact_lift["flavor_checks"]["all_H267_block_rows"]:
        if row["kind"] != "four_orbit":
            continue
        k = row["charge_magnitude"]//2
        factor = compact.ZETA**(2*k-2*row["Rtilde_flavor_exponent_mod4"])
        positive = projectors.clean(factor*compact.matrix(row["D_flavor_plus"]))
        require(positive == positive[0, 0]*sp.eye(4)
                and row["Rtilde_flavor_exponent_mod4"] % 2 == 0,
                "the source orbit has nonuniform finite tags")
        r = phases.index(positive[0, 0])
        copies = row["copies"]
        name = "q0_four_orbit" if k == 0 else row["name"]
        change = retune["changed_single_copies"].get(name)
        orbits[k, r] += copies-int(change is not None)
        if change is not None:
            orbits[k, (r+change["symplectic_shift_exponent"]) % 4] += 1
    require(orbits == {(0, 0): 35, (0, 1): 1, (2, 2): 4, (3, 3): 2, (4, 0): 22},
            "the bound empty-orbit inventory changed")

    new = frozen.copy()
    for k, old_r, pairs in REPLACEMENTS:
        require(len(pairs) % 4 == 0 and len(pairs)//4 <= orbits[k, old_r],
                "the replacement exceeds the bound empty blocks")
        new[k, old_r, 1] -= len(pairs)
        new.update((k, r, p) for r, p in pairs)
    require(min(new.values()) >= 0 and sum(new.values()) == 267
            and all(sum(n for (charge, _, _), n in new.items() if charge == k)
                    == sum(n for (charge, _, _), n in frozen.items() if charge == k)
                    for k in range(5)),
            "the reconstructed continuous charge moments changed")
    return frozen, new, census


def line_block(k, m, r, p, contract):
    """Pair the suggested finite tags with the literal rank-one V92 matrices."""
    block = projectors.block_certificate(2*k, "line", m, -1, contract)
    af, uf, vf, external = (compact.matrix(block["underlying_flavor"][key])
                            for key in ("A", "U", "V", "external_k"))
    j = 1-p
    rf = projectors.symplectic_embed(sp.Matrix([[sp.I**j]]))
    bf = projectors.symplectic_embed(sp.Matrix([[
        af[0, 0]*sp.I**(r+j)*compact.ZETA**(-2*k)
    ]]))
    identity = sp.eye(2)
    jf = projectors.symplectic_form(1)
    d = projectors.clean(af.inv()*bf)
    dr = projectors.clean(external*d*rf.inv())
    require(projectors.zero(bf**4+identity) and projectors.zero(d**4-identity)
            and projectors.zero(dr-projectors.symplectic_embed(sp.Matrix([[sp.I**r]])))
            and projectors.zero(-rf**2-(-1)**p*identity)
            and projectors.zero(uf*external**2+identity)
            and projectors.zero(vf*external**2+identity)
            and bf*uf == vf*bf and bf*vf == uf.inv()*bf
            and all(x*y == y*x for x, y in combinations((af, bf, rf, external), 2)),
            "the reconstructed finite line fails a space-group or fourth-power relation")
    require(all(projectors.zero(x.T*jf*x-jf)
                and projectors.zero(x.conjugate().T*x-identity)
                and projectors.zero(jf*x.conjugate()-x*jf)
                for x in (bf, rf, dr))
            and all(projectors.zero(compact.matrix(block["constant_projectors"][key]))
                    for key in ("plus", "minus", "complex_hyperino")),
            "the reconstructed finite line fails SMW reality or has a zero mode")
    return block, {
        "m": m, "rho_exponent_mod4": r, "sigma_exponent": p,
        "B_flavor": projectors.matrix_json(bf),
        "R_flavor": projectors.matrix_json(rf),
    }


def trace_reconstruction(inputs):
    """Check all unrefined geometric cyclic traces of each replacement quartet."""
    projector_parents = projectors.load_parents()
    require(all(report == inputs[name] for name, report in projector_parents.items() if name in inputs),
            "a V92 projector parent differs from the same-action lineage")
    contract = projectors.source_contract(projector_parents)
    rows = []
    for k, old_r, pairs in REPLACEMENTS:
        orbit = projectors.block_certificate(2*k, "four_orbit", None, None, contract)
        for offset in range(0, len(pairs), 4):
            lines, data = zip(*(line_block(k, m, r, p, contract)
                                for m, (r, p) in enumerate(pairs[offset:offset+4])), strict=True)
            for point, old in orbit["strata"].items():
                local = [line["strata"][point] for line in lines]
                for key in ("plus_matrix", "minus_matrix", "hyperino_matrix"):
                    old_matrix = compact.matrix(old[key])
                    line_matrices = [compact.matrix(row[key]) for row in local]
                    require(all(sp.simplify(sp.trace(old_matrix**power)
                                            -sum(sp.trace(x**power) for x in line_matrices)) == 0
                                for power in range(old["order"])),
                            "a replacement changed an unrefined local cyclic trace")
            rows.append({"L2_exponent": k, "old_rho_exponent_mod4": old_r, "lines": list(data)})
    return rows


def signed_reference_weights(census, singlets, preserve_lifts=False):
    """Use the literal reference vector roots and exterior-square adjoint."""
    vector = [(0, 0), (1, -1), (-1, 1), *([(0, -1)]*4), *([(0, 1)]*4)]
    adjoint = [(k+l, r+t, 0) for (k, r), (l, t) in combinations(vector, 2)]
    signed = Counter([*adjoint, (0, 0, 0)])
    require(census["H3_compensated_hyper_shifts"] == [1, 0, 3],
            "the reference charged matter shifts changed")
    signed.subtract((k+l, r+t, 0) for k, r in ((3, 1), (2, 0), (3, -1)) for l, t in vector)
    signed.subtract({(k, -1 if r == 3 else r, p): n for (k, r, p), n in singlets.items()})
    if preserve_lifts:
        return signed
    normalized = Counter()
    for (k, r, p), n in signed.items():
        if k < 0:
            k, r = -k, -r
        normalized[k, r % 4, p] += n
    return normalized


def binomial(n, k):
    """Integer coefficients for positive or negative line powers."""
    if n < 0:
        return (-1)**k*comb(k-n-1, k)
    return comb(n, k)


def dual_power_coefficient(n, k):
    """Coefficient of x^k in ((1+x)^-1-1)^n."""
    return sum((-1)**(n-i)*comb(n, i)*binomial(-i, k) for i in range(n+1))


def mixed_character_lattice(signed):
    """Verify the gauge-dependent polynomial lies in the zero-phase lattice."""
    all_powers = list(product(range(4), range(4), range(1, 4)))
    basis = [(a, b, c) for a, b, c in all_powers if a+b and a+b+c <= 4]
    multipliers = [(a, b, c) for a, b, c in all_powers if a+b+c <= 3]
    relations = []
    rho_relation = (0, 4, 6, 4, 1)
    sigma_relation = (0, 2, 1)
    for g, i, j in multipliers:
        relations.append([rho_relation[a-g] if b == i and c == j and 0 <= a-g < len(rho_relation)
                          else 0 for a, b, c in basis])
        relations.append([sigma_relation[b-i] if a == g and c == j and 0 <= b-i < len(sigma_relation)
                          else 0 for a, b, c in basis])
    for g, i, j in basis:
        relations.append([dual_power_coefficient(g, a)*int(i == b)*dual_power_coefficient(j, c)
                          - int((g, i, j) == (a, b, c)) for a, b, c in basis])
    lattice = hermite_normal_form(sp.Matrix(relations).T)
    coefficient = sp.Matrix([sum(n*binomial(r, a)*binomial(p, b)*binomial(k, c)
                                 for (k, r, p), n in signed.items()) for a, b, c in basis])
    require(lattice.shape == (16, 16), "the zero-phase relation lattice did not have full rank")
    coordinates = lattice.inv()*coefficient
    require(all(v.is_Integer for v in coordinates) and lattice*coordinates == coefficient,
            "the reconstructed mixed index has a residual character")
    return {
        "basis_powers_x_y_z": [list(item) for item in basis],
        "coefficient_vector": list(map(int, coefficient)),
        "relation_lattice_hermite_columns_in_basis": [
            list(map(int, lattice.col(i))) for i in range(lattice.cols)
        ],
        "coordinates_in_relation_lattice": list(map(int, coordinates)),
        "relations": (
            "For x=rho−1, y=sigma−1 and z=L2−1, impose (1+x)^4=1 and (1+y)^2=1 "
            "on the flat boundary, with their polynomial multiples. The spin-seven "
            "Dirac spectrum is invariant under simultaneous charge conjugation, giving "
            "x→(1+x)^−1−1, y→y and z→(1+z)^−1−1. Terms of total degree at least "
            "five have no eight-form index density on the common spin filling, since each "
            "difference of lines starts in degree two. Inverses can be expanded with a "
            "finite polynomial remainder containing five factors. Each relation has zero "
            "relative phase on every ordinary smooth background in scope."
        ),
    }


def build_empty_orbit_reconstruction(inputs, compact_lift, retune, v118, determinant_reduction):
    """Construct and verify a same-spectrum ordinary smooth cancellation."""
    old, new, census = hypers_after_reconstruction(inputs, compact_lift, retune)
    require(determinant_reduction["bare_fermion_phase_equals_same_determinant_reference"]
            and determinant_reduction["inherited_even_U"]["relative_phase"] == "1"
            and v118["joint_finite_character_and_inverse"]["representation_eta_character_factors"]
            == [32, 2, 16, 8, 2], "the determinant and finite response inputs changed")
    h, a, b, lam = sp.symbols("h a b lam")
    old_index = 0
    for (k, r, p), n in signed_reference_weights(census, old, preserve_lifts=True).items():
        base = k*h
        twisted = base+r*a+p*b
        old_index += n*(twisted**4-base**4-lam*(twisted**2-base**2))/24
    require(sp.expand(old_index) == parse_polynomial(
        determinant_reduction["reference_bare_APS_density"]
    ), "the literal signed reference weights disagree with V118")

    signed = signed_reference_weights(census, new)
    pure_odd = sum(n for (_, r, _), n in signed.items() if r % 2)
    pure_two = sum(n for (_, r, _), n in signed.items() if r == 2)
    parity = sum(n for (_, _, p), n in signed.items() if p)
    mixed_odd = sum(n for (_, r, p), n in signed.items() if p and r % 2)
    mixed_two = sum(n for (_, r, p), n in signed.items() if p and r == 2)
    residues = ((5*pure_odd+8*pure_two) % 32, (-3*pure_odd-8*pure_two) % 32,
                parity % 16, mixed_odd % 8, mixed_two % 2)
    require(not any(residues), "the reconstructed pure finite character is nonzero")
    mixed = mixed_character_lattice(signed)
    rows = trace_reconstruction(inputs)
    require(len(rows) == 7 and parity == -240, "the reconstructed witness census changed")
    return {
        "replacement_orbits": rows,
        "split_four_dimensional_zero_modes_preserved": True,
        "unchanged_geometric_cyclic_traces_at_all_four_strata": True,
        "continuous_charge_counts_k0_through_k4": [
            sum(n for (charge, _, _), n in new.items() if charge == k) for k in range(5)
        ],
        "same_H_V_T": [300, 56, 1],
        "remaining_H267_parity_odd_count": -parity,
        "signed_reference_fermion_weights": [
            {"L2_exponent": k, "rho_exponent_mod4": r, "sigma_exponent": p, "signed_count": n}
            for (k, r, p), n in sorted(signed.items()) if n
        ],
        "pure_finite_index": {
            "signed_counts_odd_r_r2_Podd_Podd_odd_r_Podd_r2": [
                pure_odd, pure_two, parity, mixed_odd, mixed_two
            ],
            "vanishing_residues": list(residues),
            "residue_moduli": [32, 32, 16, 8, 2],
        },
        "gauge_dependent_index": mixed,
        "relative_ordinary_smooth_anomaly_phase": "1",
        "why_determinant_reduction_still_applies": (
            "Retuned H267 contributions see only L2 and the two finite lines. Their change "
            "is identical on the general and reference bundles, so the V120 determinant "
            "reduction of the gauge and H3 terms survives. The inherited tensor action "
            "sees the same gauge projection."
        ),
        "scope": (
            "This exact coefficient branch keeps the continuous charge inventory, original "
            "eleven constant modes and their finite tags, and the unrefined geometric "
            "cyclic traces. It cancels the ordinary smooth phase with both independent "
            "flat lines. Traces with extra finite stabilizer insertions, anomaly "
            "inflow on general compact atlas backgrounds, and a same-action microscopic "
            "completion are separate obligations."
        ),
    }
