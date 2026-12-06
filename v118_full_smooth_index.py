"""Spin filling and signed index for the connected smooth gauge restriction."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product

import sympy as sp

import susy_v113_compact_wall_monodromy_audit as compact
from v103_locked_parity_quantum_boundary_audit import rp7_complex_xi
from v116_smooth_dr_lens import charge_census


def tagged_singlets(inputs, compact_lift, retune):
    """Recover signed charge and the two finite tags on each complex half."""
    require = compact.require
    parity = inputs["v102_route"]["finite_VEV_stabilizer"][
        "locked_flavor_parity_and_frozen_projectors"
    ]["compressed_blocks"]
    frozen = compact_lift["flavor_checks"]["all_H267_block_rows"]
    changes = retune["changed_single_copies"]
    phases = (1, sp.I, -1, -sp.I)
    tags = Counter()
    matched = set()
    for block, locked in zip(frozen, parity, strict=True):
        n, q, copies = (block[key] for key in ("hypermultiplets_per_copy", "charge_magnitude", "copies"))
        sign = locked["P265_sign"]
        require(q % 2 == 0 and sign in (1, -1)
                and (n, q, copies, block["kind"]) ==
                (locked["hypers_per_copy"], locked["q_magnitude"], locked["copies"], locked["kind"])
                and compact.matrix(locked["P265_matrix"]) == sign*sp.eye(2*n),
                "the connected charge or parity tag does not descend")
        p = (1-sign)//2
        factor = compact.scalar_power(compact.ZETA, q-2*block["Rtilde_flavor_exponent_mod4"])
        d = compact.projectors.clean(factor*compact.matrix(block["D_flavor_plus"]))
        require(d.is_diagonal() and d.rows == n, "the finite tag basis changed")
        name = block["name"]
        if block["kind"] == "four_orbit" and q == 0:
            name = "q0_four_orbit"
        shift = changes.get(name)
        if shift is not None:
            require(name not in matched and copies > 1 and shift["positive_dimension"] == n,
                    "a shifted complex half no longer agrees with V117")
            matched.add(name)
        for j in range(n):
            r = phases.index(d[j, j])
            tags[q//2, r, p] += copies-int(shift is not None)
            if shift is not None:
                tags[q//2, (r+shift["symplectic_shift_exponent"]) % 4, p] += 1
    census = charge_census(inputs, compact_lift)
    smooth_hyper = [census["H3_complex_half"][r] + sum(n for (_, a, _), n in tags.items() if a == r)
                    for r in range(4)]
    require(matched == set(changes) and sum(tags.values()) == 267
            and sum(n for (_, _, p), n in tags.items() if p) == 265
            and smooth_hyper == retune["hyper_weights"], "the full index census differs from V117")
    return tags, census


def mod2_rank(bit_rows):
    """Rank of a matrix with columns represented as bit vectors."""
    pivots = {}
    for row in bit_rows:
        while row:
            pivot = row.bit_length()-1
            if pivot not in pivots:
                pivots[pivot] = row
                break
            row ^= pivots[pivot]
    return len(pivots)


def spin_filling_certificate():
    """Verify exactness at total degree seven in the spin AHSS."""
    e, c, k, a, b, e2, c2, c3 = variables = sp.symbols("e c k a b e2 c2 c3")
    weights = (1, 1, 1, 1, 1, 2, 2, 3)
    # Sq² on mod-two Chern classes, plus the Cartan rule (Sq¹ is zero here).
    squares = (e**2, c**2, k**2, a**2, b**2, e*e2, c*c2+c3, c*c3)

    def basis(degree):
        return [exponents for exponents in product(*(range(degree//w+1) for w in weights))
                if sum(w*j for w, j in zip(weights, exponents, strict=True)) == degree]

    def differential(lower, upper):
        target = {exponents: i for i, exponents in enumerate(upper)}
        vectors = []
        for exponents in lower:
            monomial = sp.prod(v**j for v, j in zip(variables, exponents, strict=True))
            image = sum(sq*sp.diff(monomial, v) for v, sq in zip(variables, squares, strict=True))
            terms = sp.Poly(image, *variables, modulus=2).terms()
            vectors.append(sum(1 << target[power] for power, coefficient in terms if coefficient))
        return vectors

    h4, h6, h8 = (basis(i) for i in (2, 3, 4))
    outgoing_cohomology = differential(h4, h6)
    incoming_cohomology = differential(h6, h8)
    rank_in = mod2_rank(incoming_cohomology)
    rank_out = mod2_rank(outgoing_cohomology)
    compact.require(rank_in+rank_out == len(h6), "the spin AHSS leaves unfilled smooth bundles")
    return {
        "cohomology_dimensions_mod2_H4_H6_H8": [len(h4), len(h6), len(h8)],
        "AHSS_total_degree_7_only_entry": [6, 1],
        "homology_incoming_d2_rank": rank_in,
        "homology_outgoing_d2_rank": rank_out,
        "middle_homology_dimension": len(h6)-rank_in-rank_out,
        "bordism_Omega7": 0,
        "assumptions": "Independent ordinary spin structure with gauge U(2)×U(3)×U(1) and both finite lines extended as ordinary U(1) lines. Even free integral homology makes the integral reduction on the incoming d2 surjective.",
    }


def signed_index_density(tags, census, inputs):
    """Calculate the polynomial relative to the same gauge data with trivial finite lines."""
    h, a, b, s1, s2, lam = sp.symbols("h a b s1 s2 lambda")
    d2 = -2*a*s1+5*a**2
    # For SO(11), on the vector roots ±x_i,0 use Tr_ad F²=9 Tr_v F²
    # and Tr_ad F⁴=3 Tr_v F⁴+3(Tr_v F²)².
    require = compact.require
    require(census["H3_compensated_hyper_shifts"] == [1, 0, 3]
            and inputs["v91"]["quantized_scout"]["bulk_vector_charge_magnitudes"] == [6, 4, 6],
            "the gauge hypermultiplet shifts changed")
    gauge_ch2 = 6*d2-11*a**2
    gauge_ch4 = ((s2-11*h**2-a**2)*d2+d2**2/2
                 -sp.Rational(99, 2)*h**2*a**2-a**2*s2-sp.Rational(11, 12)*a**4)
    # Check the compact gauge polynomial by literal exterior-square weights.
    roots = sp.symbols("x1:6")
    v = [0, *roots, *(-x for x in roots)]
    twisted = [0, *(x-a for x in roots), *(a-x for x in roots)]
    adjoint = [(x+y) for x, y in combinations(v, 2)]
    twisted_adjoint = [(x+y) for x, y in combinations(twisted, 2)]
    plain_hypers = [weight+k*h for k in (3, 2, 3) for weight in v]
    twisted_hypers = [weight+k*h+r*a for k, r in ((3, 1), (2, 0), (3, -1)) for weight in twisted]
    for power, denominator, compact_formula in ((2, 2, gauge_ch2), (4, 24, gauge_ch4)):
        signed = (sum(x**power for x in twisted_adjoint)-sum(x**power for x in adjoint)
                  -sum(x**power for x in twisted_hypers)+sum(x**power for x in plain_hypers))
        expanded = denominator*compact_formula.subs({s1: sum(roots), s2: sum(x**2 for x in roots)})
        require(sp.expand(signed-expanded) == 0, "the trace polynomial differs from the literal roots")

    # Use -1 rather than 3 when extending the charge-three flat line.
    singlet_terms = [(n, k*h, k*h+(r if r != 3 else -1)*a+p*b) for (k, r, p), n in tags.items()]
    singlet_ch2 = sum(n*(t**2-x**2)/2 for n, x, t in singlet_terms)
    singlet_ch4 = sum(n*(t**4-x**4)/24 for n, x, t in singlet_terms)
    ch2 = sp.expand(gauge_ch2-singlet_ch2)
    ch4 = sp.expand(gauge_ch4-singlet_ch4)
    density = sp.expand(ch4-lam*ch2/12)
    require(density.subs({a: 0, b: 0}) == 0, "the density is not relative to the same gauge data")
    return {
        "variable_degrees": {"h": 2, "a": 2, "b": 2, "s1": 2, "s2": 4, "lambda": 4},
        "geometric_classes": "h=c1(L2)=2c1(K)+s1, a and b extend c1 of rho and sigma, s_j is the jth root power sum of E_w+E_c, and lambda=p1(TW)/2.",
        "smooth_signed_convention": "Positive-chirality vectors minus negative-chirality hypermultiplets, using the complex half of each quaternionic trace and the same-gauge trivial finite-field subtraction. Purely finite-neutral gravitational/tensor terms cancel in the relative ratio.",
        "relative_ch2": str(ch2),
        "relative_ch4": str(ch4),
        "bare_APS_density_I8": str(density),
        "inverse_APS_density_I8": str(-density),
        "quantization": "On a closed spin eight-manifold the signed density integrates to a difference of twisted complex Dirac indices. On a filling use connections extending the specified flat boundary lines and the prescribed gauge data. The exponentiated inverse is independent of the filling and exactly matches the ordinary smooth fermion ratio.",
    }


def triple_RP7_witness(tags):
    """Hold external gauge data fixed and isolate finite/gauge inclusion-exclusion."""
    rows = []
    for spin in range(2):
        unit = rp7_complex_xi(1, spin)-rp7_complex_xi(0, spin)
        joint = []
        for gauge_bit in range(2):
            # The flat C4 class restricts along the square generator; its line
            # and the C2 parity line both have sign holonomy on RP7.
            coeff = -sum(n*(((gauge_bit*k+r+p) % 2)-((gauge_bit*k+r) % 2)
                            -((gauge_bit*k+p) % 2)+((gauge_bit*k) % 2))
                         for (k, r, p), n in tags.items())
            joint.append(coeff*unit % 1)
        isolated = (joint[1]-joint[0]) % 1
        compact.require(isolated == Fraction(1, 2), "the three-way sign changed")
        rows.append({"RP7_spin_lift": spin, "mixed_finite_on_trivial_gauge": str(joint[0]),
                     "mixed_finite_on_sign_gauge": str(joint[1]),
                     "isolated_external_gauge_correction_mod1": str(isolated)})
    return {
        "background": "Ordinary RP7 with rho and sigma both the sign line. Compare L2 trivial to L2 the sign line pulled back as E_c=L2+1+1 and E_w=1+1, with K trivial.",
        "phases": rows,
        "normalization": "First subtract the two finite axes at fixed gauge data, then subtract the result for the trivial gauge bundle. Gauge and H3 Weyl terms cancel from this subtraction because their parity tag is zero.",
    }


def build_full_smooth_index(inputs, compact_lift, retune):
    tags, census = tagged_singlets(inputs, compact_lift, retune)
    return {
        "connected_gauge_group": "The connected Spin^c(11) pullback over U(2)×U(3). The ordinary vacuum character K combines the external charge-one factor with the Spin(11) Fock vacuum and descends through KS. Its square is L2(det(E_w+E_c))^-1. Projection to (E_w,E_c,K) is a group isomorphism onto U(2)×U(3)×U(1): on the kernel of the vector projection K is the central circle isomorphism, and adjusting that circle reaches any K.",
        "tagged_H267": [{"L2_exponent": k, "rho_exponent_mod4": r, "sigma_exponent": p, "complex_halves": n}
                        for (k, r, p), n in sorted(tags.items()) if n],
        "spin_filling": spin_filling_certificate(),
        "all_smooth_mixed_inverse": signed_index_density(tags, census, inputs),
        "three_way_RP7_sign": triple_RP7_witness(tags),
        "scope": "A quantized APS response on the ordinary smooth connected-gauge and independent finite slice. The construction does not identify it with the inherited tensor couplings, establish compatibility on nonsplit orbifold backgrounds, or promote it to a microscopic six-dimensional action.",
        "primary_sources": [
            "https://arxiv.org/abs/hep-th/9405012",
            "https://arxiv.org/abs/1808.01334",
            "https://arxiv.org/abs/2011.10102",
        ],
    }
