"""Integral instanton-string incidence and a marked source determinant."""

from fractions import Fraction
from itertools import product


def mixed_packet(level):
    """(chirality, M charge, determinant charge), with signed multiplicities."""
    return [(1, level, 1), (1, 0, 0), (-1, level, 0), (-1, 0, 1)]


def chiral_moments(rows):
    return {
        "rank": sum(s for s, m, h in rows),
        "M_square": sum(s*m*m for s, m, h in rows),
        "L_square": sum(s*h*h for s, m, h in rows),
        "mixed": sum(s*m*h for s, m, h in rows),
    }


def circle_relative_eta(rows, root_turns, flux=1, periodic=True):
    """Reduced eta on circle times sphere; orient the circle for positive cup holonomy."""
    spin = 0 if periodic else Fraction(1, 2)
    def xi(q):
        # Spectrum n - (q+spin); the zero at integral twist contributes 1/2.
        return Fraction(1, 2) - ((-q-spin) % 1)
    return sum(s*h*flux*(xi(m*root_turns)-xi(0)) for s, m, h in rows) % 1


def origin_gauge_cups(plane_signs, k_sign):
    """Evaluate integral differential products on the origin S² times gamma_4.

    The sphere has degrees (1,0,0,0,0) on the gauge planes and zero on K.
    The C8 characters evaluate on the order-two cycle as zero or half turns.
    """
    half = Fraction(1, 2)
    c2 = half*sum(plane_signs[1:])
    s_k = half*k_sign
    ell = -c2-2*s_k
    h_square = 2*half*(sum(plane_signs)+2*k_sign)
    return ell % 1, h_square % 1


def build_string_response(v83, v119, v130):
    local = v83["instanton_string_and_compact_source_audit"]
    quiver = local["known_local_0_4_worldsheet"]
    frozen = v119["tensor_lattice_and_tadpole_constraints"]["fixed_continuous_factorization"]["embeddings"]["even_U"]
    a, b = frozen["a"], frozen["b"]
    tau = frozen["source_signs"]["minus_b"]["h_square_coefficient"]
    if (a != [2,2] or b != [2,-1] or tau != [-60,-18]
            or local["action_derived_sector"]["b_Spin11"] != b
            or quiver["k_string_UV_gauge_group"] != "Sp(k)"
            or quiver["orbifold_HGamma_descent_constructed"]):
        raise ValueError("the inherited charge, string action or tensor source changed")
    smooth = v130["smooth_tensor"]
    image = smooth["integral_tadpole"]["pi_push_cY_lens_Z8"]
    projected_charge = [q*image[1] % 8 for q in b]
    if (image != [0, 4] or projected_charge != smooth["integral_tadpole"]["required_pi_push_magnetic_current_lens_Z8"]
            or smooth["gauge_translation_signs"] != [1,1,-1,-1,-1]):
        raise ValueError("the primitive magnetic current or compact family changed")
    weights = ((a[0]+2*a[1])//2, -(b[0]+2*b[1]), tau[0]+2*tau[1])
    if weights != (3, 0, -96):
        raise ValueError("the component transverse to the instanton charge changed")
    # In the off-diagonal U pairing b.Y = -Y1+2Y2.
    polarized = [(-a[0]+2*a[1])//2, b[0]-2*b[1], -tau[0]+2*tau[1]]
    ordinary_turns = set()
    for signs in product(range(2), repeat=6):
        ell, h_square = origin_gauge_cups(signs[:5], signs[5])
        ordinary_turns.add((polarized[1]*ell+polarized[2]*h_square) % 1)
    if polarized != [1, 4, 24] or ordinary_turns != {Fraction(0)}:
        raise ValueError("the smooth polarized string inflow changed")
    sector_checks = {}
    for site, row in v130["quotient_atlas_comparison"]["sectors"].items():
        # On a charge-b string J2=-W, so its signed level is minus the raw level.
        level = -row["sum_Q_levels"]
        packet = mixed_packet(level)
        value = circle_relative_eta(packet, Fraction(image[1],8))
        if ((value+Fraction(row["raw_Q_turns"])) % 1
                or chiral_moments(packet) != {"rank":0, "M_square":0, "L_square":0, "mixed":level}):
            raise ValueError("the string determinant fails the V130 mixed phase")
        sector_checks[site] = {"string_level_before_mod_8": level,
                               "root_charge_mod8": level % 8, "unit_flux_turns": str(value)}
    return {
        "bound_cores": {v["version"]:v["core_sha256"] for v in (v83,v119,v130)},
        "inherited_charge": b,
        "V83_scope": "The h=0 rank-one SO(11) gauge sector with three vectors has a local instanton string of charge b and an Sp(k) quiver. Its couplings to the full determinant, compensated C8, orbifold, and regulator on the present probe have not been constructed.",
        "transverse_source_lambda_ell_h_squared": list(weights),
        "ordinary_string_inflow_at_origin": {
            "linear_coefficients_lambda_ell_h_squared": polarized,
            "linear_and_Euler_turns": ["0", "0"],
            "derivation": "Polarization of the ordinary U cross action along b gives b.Y=-Y1+2Y2=lambda+4ell+24h'^2. On S² times a loop in class four at the origin, the flat C8 holonomies on that loop are at most signs. Gauge lines are products of sphere lines with these flat lines. Only a sphere Chern class times a circle character contributes to the integral products; all such terms have order at most two and the displayed coefficients are even. The spin tangent class splits into terms pulled from the sphere and circle, both too small for a degree-four differential class. In the product metric the entire rank-four normal bundle with its induced connection pulls from the circle. Its Euler character is zero there, hence the self term (b.b/2)e=-2e is zero. This computes the two ordinary terms on the specified cycle; other string currents, fixed-stratum corrections and nonordinary refinements require their own evaluation.",
        },
        "pure_b_incidence": {
            "projected_current": projected_charge,
            "full_integral_source_in_charge_b_direction": True,
            "general_criterion": "In any integral degree-four cohomology group, char(Y)+b W=0 iff char(Y1)+2char(Y2)=0 and W=char(Y2). This uses the unit coefficient b2=-1 and holds in the presence of torsion.",
            "lens_derivation": "TX stably pulls back the stably trivial lens and sphere tangents and the spin vertical plane N; its integral spin half is 2c1(M)^2, pulled from a three-manifold and zero. The class h' is a multiple of the sphere generator plus a flat class on the five-dimensional lens-torus factor. Its flat characters have exponent eight by H1=C8 x C2. The sphere generator squares to zero, so 8h'^2=0. Thus char(Y1)+2char(Y2)=3lambda-96h'^2=0 before any integration.",
            "representability": "The oriented bordism coefficients in degrees 1,2,3 vanish, hence every degree-three integral homology class comes from a map of a closed oriented three-manifold. In dimension seven a general-position representative map is an embedding. Poincare dual to W is therefore a geometric charge-b anomaly cycle; the normal is spin since its tangent and TX are spin. The sign and orientation of the cycle supply the signed current. No BPS embedding or boundary dynamics follow from this existence argument.",
        },
        "marked_worldsheet_fermions": {
            "unit_packet": [list(r) for r in mixed_packet(1)],
            "unit_packet_moments": chiral_moments(mixed_packet(1)),
            "virtual_class": "(M^ell-1)(L-1), two complex Weyls of each chirality; ell=-k on each charge-b string if the raw reference has level k.",
            "eta_proof": "The degree-four spin index density of the virtual class is ell c1(M)c1(L). Its rank, pure squares and gravitational term vanish. The continuous line bundles on any closed spin three-manifold extend over a common spin filling: in the spin AHSS for BU(1)^2 the sole candidate H2(BU(1)^2;Z2) is killed by d2 from H4, dual to the two independent squares of the degree-two generators. Extend connections without requiring flatness on the filling. APS gives the differential cup on the boundary. For flat M the latter equals ell times <flat(M) cup c1(L),[W]>.",
            "boundary": "The chiral determinant on a spin surface is a section of its anomaly line. Dai-Freed assigns a vector for a spin three-bordism with the given M,L; gluing uses determinant-line contraction. This gives a marked relative worldsheet model for the required inflow with a chosen inverse-line convention. It supplies no supersymmetric completion or identification with the inherited Sp(k) fields.",
            "lower_bound": "Within free complex Weyl realizations with integral U(1) determinant weights and C8 root characters, no extra anomalies or counterterms, an odd mixed level requires at least four fields. Zero gravitational anomaly requires equal chirality counts. A single opposite-chirality pair must have equal absolute determinant weights for the local U(1)^2 anomaly to cancel. At determinant zero a bounding-spin L(8,1) test forces the difference of the two squared C8 weights to vanish mod 16, hence identical parities. The mixed coefficient is then even. The displayed four fields attain odd level with vanishing pure anomalies.",
            "isolated_root_change": "Replacing M by M times a flat sign Lambda changes a single cycle's phase by (-1)^(ell integral lambda r2(c1(L))). On S1 x S2 with sign on S1 and unit sphere flux this is negative for odd ell. On a closed balancing ensemble projection of W equals 4u on the lens and more generally is 4c1(M) in the V130 pointed family, so ambient root changes pair trivially. Root independence on arbitrary separate string boundaries or general junctions needs a descent law.",
            "checks_on_class_four_cycle": sector_checks,
        },
        "primary_sources": ["https://arxiv.org/abs/1804.09694", "https://arxiv.org/abs/1608.05894",
                            "https://arxiv.org/abs/hep-th/9405012", "https://arxiv.org/abs/0907.3508"],
    }
