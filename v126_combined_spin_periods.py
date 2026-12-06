"""Six-dimensional periods on a Spin(T plus N) stratum with an independent gauge line."""

from math import lcm

import sympy as sp

from susy_v113_compact_wall_monodromy_audit import require


c, u, x, p1 = sp.symbols("c u x p1")
a, b = sp.symbols("a b")


def index(weight):
    return weight**3/6-weight*p1/24


# A, Q, B, I are degree-six forms with integral periods on the chosen category.
# A and B are genuine Spin-c index differences, even when x/2 is not integral.
BASIS = (x*c**2/2, c*x**2, x**3/2, index(x/2))
WITNESSES = {
    "unit_external_flux": (a, b),
    "topologically_trivial_external_line": (a+2*b, sp.Integer(0)),
}


def basis_coordinates(polynomial):
    expression = sp.expand(polynomial)
    i = -48*expression.coeff(p1).coeff(x)
    rest = sp.expand(expression-i*BASIS[3])
    coeff = (2*rest.coeff(c, 2).coeff(x), rest.coeff(c).coeff(x, 2),
             2*rest.coeff(x, 3), i)
    reconstructed = sum(z*f for z, f in zip(coeff, BASIS, strict=True))
    require(sp.expand(reconstructed-expression) == 0, "unexpected independent six-form")
    return coeff


def cp2_sphere_period(polynomial, normal, determinant):
    """On CP2 x CP1 only a²b pairs to one, and p1(T)=3a²."""
    value = polynomial.subs({x: normal, c: determinant, p1: 3*a**2}, simultaneous=True)
    return sp.expand(value).coeff(a, 2).coeff(b)


def periods_row(polynomial, integral_indices):
    """Remove the displayed whole Spin-c indices before simplifying the periods."""
    twist_indices = sum(index(x/2+t) for t in integral_indices)
    coeff = basis_coordinates(polynomial-twist_indices)
    level = lcm(*(int(sp.denom(v)) for v in coeff))
    periods = {key: cp2_sphere_period(polynomial, normal, determinant)
               for key, (normal, determinant) in WITNESSES.items()}
    witness_level = lcm(*(int(sp.denom(value)) for value in periods.values()))
    require(level == witness_level, "the witnesses fail to saturate the integral basis bound")
    return {
        "density": str(sp.expand(polynomial)),
        "subtracted_genuine_Spin_c_twist_weights": [str(t) for t in integral_indices],
        "remaining_coefficients_A_Q_B_I": list(map(str, coeff)),
        "scaled_integer_coefficients_A_Q_B_I": [int(level*v) for v in coeff],
        "CP2_times_S2_periods": {k: str(v) for k, v in periods.items()},
        "CP2_times_S2_residues_mod_one": {k: str(v % 1) for k, v in periods.items()},
        "minimum_positive_stack": level,
    }


def build_combined_spin_periods(v123, v124):
    physical = v123["full_corner_curvature_and_relative_inverse"]["physical_stratum_terms"]
    require(set(physical) == {"z00", "z11", "z10"}, "the physical corner count changed")
    virtual = v124["parity_tagged_inverse"]["physical_strata"]
    sectors = v123["conditional_wall_packets"]["four_quotient_sectors"]
    # Check two genuinely integral generators independently of Wu parity.
    require(sp.expand(index(x/2+c)+index(x/2-c)-2*index(x/2)-BASIS[0]) == 0
            and sp.expand(index(3*x/2)-3*index(x/2)-BASIS[2]) == 0,
            "the combined Spin-c index differences changed")

    dressed, bare, weights = {}, {}, {}
    for site, row in physical.items():
        dressed[site] = sp.sympify(row["quantized_relative_inverse"]).subs(u, x/2)
        ordinary = sum(n*index(k*c+nu*x/2) for k, nu, n in
                       virtual[site]["inverse_signed_lines_k_nu_count"])
        require(sp.expand(dressed[site]-ordinary) == 0,
                "the V124 signed inverse differs from the V123 target")
        bare[site] = -sp.sympify(row["H267_local_curvature_shift"]).subs(u, x/2)
        weights[site] = [sp.sympify(t).subs(u, x/2) for t in
                         row["geometric_packet_weight_in_spin_root_units"]]
        require(all(t.coeff(x).is_Integer and t.coeff(c).is_Integer for t in weights[site])
                and sp.expand(bare[site]-dressed[site]-sum(index(t) for t in weights[site])) == 0,
                "the packet's integer plane weights or curvature changed")

    categories = {}
    for label, polynomials, add_indices in (
        ("V124_actual_inverse", dressed, False), ("bare_H267_inverse", bare, True),
    ):
        groups = {site: [site] for site in physical}
        groups.update({k: v["active_quotient_packets"] for k, v in sectors.items()})
        groups["formal_all_three"] = list(physical)
        categories[label] = {
            name: periods_row(sum((polynomials[site] for site in sites), sp.Integer(0)),
                              [t for site in sites for t in weights[site]] if add_indices else [])
            for name, sites in groups.items()
        }
    sector_order = sorted(sectors)
    require([categories["V124_actual_inverse"][name]["minimum_positive_stack"] for name in sector_order]
            == [1, 4, 4, 2]
            and [categories["bare_H267_inverse"][name]["minimum_positive_stack"] for name in sector_order]
            == [1, 2, 2, 2], "the combined-spin sector levels changed")
    return {
        "smooth_test_category": (
            "W is a closed oriented six-manifold with a chosen spin structure on TW plus the "
            "real plane N, equivalently a Spin-c structure on TW of determinant N. Here "
            "x=c1(N) reduces to w2(TW). The determinant gauge line L is independent with "
            "c=c1(L). Substitute u=x/2 only in rational Chern-Weil forms. The common-line "
            "sector sums identify L and N at the three sites. This is a smooth test category."
        ),
        "spin_c_index_and_integral_basis": (
            "Write J(v)=v³/6-v p1/24 and J_N(t)=J(x/2+t), the genuine Spin-c Dirac index "
            "density twisted by the indicated ordinary line. Set A=x c²/2, Q=c x², B=x³/2, "
            "I=J_N(0). Then A=J_N(c)+J_N(-c)-2J_N(0), B=J_N(x)-3J_N(0). Integral "
            "periods of all four generators follow. On closed five-manifolds refine J_N by "
            "the exponentiated reduced eta of this Spin-c Dirac operator and Q by the "
            "integral differential cup of the three corresponding first Chern characters. "
            "At the stated multiple, the displayed integer combination (and the same "
            "multiple of the subtracted genuine indices) therefore gives an absolute "
            "closed response of the prescribed curvature. This construction fixes one "
            "refinement; independent flat terms and boundary data require separate checks."
        ),
        "witness_geometry": (
            "On CP² x S² take a,b as positive hyperplane and sphere classes, a³=b²=0, "
            "integral a²b=1, p1=3a² and w2=a mod 2. Both N choices a and a+2b "
            "are determinants of Spin-c structures. Indeed the almost complex "
            "determinant has class 3a+2b, which differs from either by twice a line "
            "class. The indicated c is realized by E_w=L plus 1, E_c trivial of rank "
            "three and K trivial in the connected reduced gauge group. The combined "
            "tangent-normal sign descends by D_geom and the gauge spin and external "
            "signs descend by KS. With other internal bundles trivial these data push "
            "to the old connected quotient. The normal is nonflat here. Realization "
            "by marked square-orbifold families, their stabilizer lifts, and a vacuum "
            "with these bundles is a separate geometric condition."
        ),
        "witnesses_x_and_c": {name: [str(normal), str(det)]
                              for name, (normal, det) in WITNESSES.items()},
        "classifications": categories,
        "residue_formulae": (
            "Let E=integral x³ (even), Q=integral c x². In the order z00,z11,z10 the "
            "actual inverse residues modulo one are (Q-E)/4, E/4, -Q/4. The formal "
            "sum over all three is integral. Only the activated pairs occur in the "
            "three decorated sectors. The corresponding bare negative H267 residues "
            "are E/4, 0, Q/2. Any genuine added Spin-c Weyl representation shifts the "
            "bare period by an integer. For the actual inverse all four sector periods "
            "are integral on a given W precisely when E and Q both vanish modulo four."
        ),
        "domain_limit": (
            "These levels test a proposed extension retaining the given polynomial, "
            "with free smooth combined-spin normal data. The marked affine flat normal "
            "calculation remains valid on its original backgrounds. New curvature "
            "terms from further internal structures or restricted geometry require a "
            "new test. The minimal multiples describe quantization of the indicated "
            "response and do not authorize changing the matter multiplicities."
        ),
        "sources": ["https://web.math.ucsb.edu/~dai/book.pdf", "https://arxiv.org/abs/hep-th/9405012"],
    }
