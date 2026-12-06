"""Normalized boundary lines for the V124 inverse restricted to a comparison sign."""

from fractions import Fraction
from math import comb

from susy_v113_compact_wall_monodromy_audit import require
from v125_marked_wall_descent import root_sum_on_rp3_circle


def sq2_sign_monomial(s, h):
    """Sq²(s^i h^j), with deg(s)=1 and h the mod-two reduction of c1."""
    monomials = []
    if s >= 2 and comb(s, 2) % 2:
        monomials.append((s+2, h))
    if h % 2:
        monomials.append((s, h+1))
    return monomials


def relative_degree_four_bordism():
    """Compute the total-degree-four spin AHSS for (BU1 x BC2, BU1)."""
    # Rows pair targets with incoming source cycles. In degree five the
    # integral cycles RP5, RP3 x CP1, RP1 x CP2 reduce to this mod-two basis.
    source5 = [(5, 0), (3, 1), (1, 2)]
    incoming31 = [[int(m in sq2_sign_monomial(*target)) for m in source5]
                  for target in [(3, 0), (1, 1)]]
    source4 = [(4, 0), (2, 1)]
    incoming22 = [[int(m in sq2_sign_monomial(2, 0)) for m in source4]]
    require(incoming31 == [[1, 0, 0], [0, 0, 1]] and incoming22 == [[1, 0]],
            "The relative degree-four d2 images changed")
    return {
        "d2_into_3_1_from_integral_5_0": incoming31,
        "d2_into_2_2_from_mod_two_4_1": incoming22,
        "relative_spin_bordism_group_in_degree_four": "0",
        "argument": (
            "For (BU(1) x BC2, BU(1)) write s=lambda and h=c1(L) mod two. "
            "The relative mod-two cohomology basis consists of monomials with positive "
            "s-power. Integral relative H4 vanishes by Kunneth since BC2 has reduced "
            "integral homology in positive odd degrees and BU(1) has free even homology. "
            "The spin coefficients through degree four are Z,F2,F2,0,Z. The only possible "
            "total-four terms are (3,1) dual to s^3,sh and (2,2) dual to s². On the first "
            "two homology rows d2 is dual to Sq² with reduction of an integral source. "
            "Sq²(s³)=s⁵ and Sq²(sh)=sh² are detected by integral RP5 and RP1 x CP2 "
            "homology. Sq²(s²)=s⁴ is detected by the mod-two RP4 cycle. Each target is "
            "exhausted, giving zero relative bordism. The section lambda=0 of the "
            "forgetful map therefore induces an isomorphism in degree four. The two free "
            "ordinary generators may be detected by signature/16 and c1(L)^2/2."
        ),
    }


def clutching_eta(lines, winding):
    """Twist the normal root by the RP3 sign on the mapping torus RP3 x T²."""
    # Sphere positivity on the RP3 cover fixes xi(sign)-xi(unit)=1/4.
    # On the two-torus the twisted spin index equals c1(L^k)[T²].
    return sum((Fraction(winding*k*count*(nu % 2), 4)
                for k, nu, count in lines), Fraction(0)) % 1


def three_corner_number(sign_around_circle, determinant_degree):
    """Characteristic number ∫ lambda (c1 mod two) on S¹ x S²."""
    return (sign_around_circle*determinant_degree) % 2


def higgs_sign_wall_numbers(higgs_sign, comparison_sign):
    """Evaluate b³ lambda and b lambda³ on RP³ x S¹, in that order."""
    def cubic_pair(u, v):
        # u,v have coordinates on RP³ and S¹. The only top monomial is a³ t.
        a, t = u
        return (a**3*v[1] + 3*a*a*t*v[0]) % 2
    return [cubic_pair(higgs_sign, comparison_sign), cubic_pair(comparison_sign, higgs_sign)]


def build_sign_line_gluing(v124, v125):
    strata = v124["parity_tagged_inverse"]["physical_strata"]
    sign = v124["marked_affine_normal"]["ordinary_curvature_inverse_on_horizontal_sign_root"]
    sectors = v125["wall_coboundary_and_descent_test"]["four_sectors"]
    local = sign["local_eta_coordinate_on_xi_(L-1)(M-1)_mod4"]
    probes = {}
    for point, data in strata.items():
        value = clutching_eta(data["inverse_signed_lines_k_nu_count"], 1)
        require(value == Fraction(local[point], 4), "The independent determinant clutching eta disagrees")
        probes[point] = value
    loops = {}
    for name, row in sectors.items():
        a, t = int(name[1]), int(name[-1])
        bits = {"z00": a, "z10": t, "z11": a ^ t}
        eta = sum((bit*probes[point] for point, bit in bits.items()), Fraction(0)) % 1
        d = row["z11_activation_bit"]
        cochain_exponent = Fraction(d, 2)
        require(2*eta == d and eta == Fraction(sign["four_sectors"][name]["eta_coordinate_mod4"], 4),
                "The mapping torus differs from the closed character")
        require(row["retuned_root_sum_at_effective_parity_zero_lambda_trivial_or_primitive"][0] == "2",
                "The unmodified finite wall normalization changed")
        loops[name] = {
            "ordinary_inverse_ratio_eta_mod_one": str(eta),
            "invertible_cup_transgression_mod_one": str(cochain_exponent),
            "combined_boundary_loop_holonomy": (-1)**int(2*(eta+cochain_exponent)),
        }
    return {
        "relative_degree_four": relative_degree_four_bordism(),
        "ratio_functor": (
            "Fix the marked spatial sector d=alpha+tau mod two and a sign reduction of "
            "the common horizontal normal root M. Write E(M) for the signed V124 lines of "
            "the ordinary inverse, summed over active physical strata. Use the relative "
            "Dai–Freed theory DF(E(M))/DF(E(1)). Multiply it by the invertible cochain "
            "theory obtained by transgressing the universal cocycle d H lambda³. The "
            "result R is a functor on spin five-bordisms with closed four-dimensional "
            "boundaries equipped with L and lambda. On any such closed five-manifold its "
            "value is one by the V124 identity. Flat sign twists leave each ordinary "
            "Chern-character form unchanged, so the local index density of the ratio "
            "vanishes. Their four-dimensional Dirac indices agree as integers, so the "
            "ratio determinant lines are even. The cohomological theory is also even."
        ),
        "cochain_boundary_line": (
            "Pull back a universal cocycle representative of d H lambda³. Its transgressed "
            "line on X has generators given by fundamental cycles. Shifting a cycle by the "
            "boundary of a five-chain multiplies the generator by the cocycle sign on that "
            "chain. A bordism acts by evaluating the cocycle on a relative fundamental "
            "chain with the prescribed endpoint cycles. Cocycle closure gives independence "
            "of representatives with the corresponding line identifications and composition "
            "under gluing. This is an invertible background theory; the V121 sum over ell "
            "keeps its original weights."
        ),
        "normalized_section_on_all_closed_four_walls": (
            "Write x=(X,L,lambda) and x0=(X,L,0). Relative degree-four bordism gives a "
            "five-bordism W from x0 to x extending L and the flat sign. Interpolate "
            "connections and metrics from the prescribed product collars; lambda is a "
            "discrete bundle. R(x0) has the canonical comparison unit and its transport "
            "along W defines a unit of R(x). For two bordisms with the same boundaries, "
            "glue one to the reverse of the other and close the remaining boundary. "
            "The trace of the resulting comparison is one from the closed character. "
            "Unitary even lines therefore give equal maps. For a morphism x to y, "
            "compare its composition with W_x to W_y composed with that morphism at "
            "lambda=0; both have the same endpoints. The units are natural under this "
            "map, under symmetries and under disjoint union. The normalization at all "
            "lambda=0 inputs fixes the section uniquely. For two choices of sign lift the "
            "unit-to-unit identifications compose transitively. This supplies a normalized "
            "trivialization on this ordinary bordism category, including nonbounding "
            "individual X. Physical spectator backgrounds can be pulled back along the "
            "forgetful functor because R only involves the spin background, L and lambda; "
            "they need not extend across an auxiliary W."
        ),
        "RP3_times_T2_clutching_test": {
            "geometry": (
                "On X=RP³ x S¹_y take the RP³ generator for lambda and a trivial L. "
                "Clutch L over a time circle by a unit winding gauge transformation on "
                "S¹_y. On the mapping torus RP³ x T² the T² Dirac index of L^k is k. "
                "The round RP³ reduced eta of the sign minus the unit is 1/4 in the "
                "V125 spin orientation. The actual signed Weyls thus give sum k*n*(nu "
                "mod 2)/4, while the cup term pairs y t lambda³ to one."
            ),
            "local_Dai_Freed_exponents": {point: str(x) for point, x in probes.items()},
            "four_sectors": loops,
        },
        "V121_partition_on_V125_witness_for_two_representatives": [
            int(root_sum_on_rp3_circle(0, 0, lam)) for lam in (0, 1)
        ],
        "transverse_section_on_a_comparison_bordism": (
            "If the boundary data include transverse B0 sections of L², copy them to the "
            "product collars of the comparison five-bordism W. Extend them as a smooth "
            "section of the extended L² using a cutoff, then perturb in the interior "
            "relative to the collars to achieve transversality. Its zero set is a compact "
            "oriented three-bordism between the two boundary zero surfaces. The derivative "
            "identifies the oriented normal plane with L² there; its specified square root "
            "L and the ambient spin structure give the induced spin structure on the defect. "
            "This extension permits zeros in the interior. Extra defect data or a requirement "
            "of a nowhere-zero interpolation would require their own extension tests."
        ),
        "nonvanishing_Higgs_bridge_test": {
            "spin_wall": "RP³ x S¹, a the RP³ generator and t the S¹ generator",
            "ordered_pairings": ["integral(b³ lambda)", "integral(b lambda³)"],
            "b_a_lambda_t": higgs_sign_wall_numbers((1, 0), (0, 1)),
            "b_t_lambda_a": higgs_sign_wall_numbers((0, 1), (1, 0)),
            "zero_lambda_at_either_reference": higgs_sign_wall_numbers((1, 0), (0, 0)),
            "interpretation": (
                "The unit phase of a nowhere-zero B0 in L² determines a sign reduction b "
                "of L. The endpoint examples take L to be the sign line b with its flat "
                "connection and B0 the parallel unit section of its square. If B0 remains "
                "nonzero along a comparison five-bordism, both b and lambda extend. "
                "The two displayed characteristic numbers must then be equal at its ends "
                "by Stokes' theorem. Each witness has one nonzero number; both vanish "
                "at lambda=0. Thus every bridge to the zero-sign reference for either "
                "example must leave this everywhere-nonzero Higgs subcategory. A transverse "
                "extension allowing interior zeros is still available."
            ),
        },
        "three_corner_bridge_test": {
            "spin_corner": "S¹ x S² with determinant degree one on the sphere",
            "pairing_for_trivial_and_primitive_circle_sign": [
                three_corner_number(sign, 1) for sign in (0, 1)
            ],
            "reason": (
                "The mod-two characteristic number integral(lambda H) on the closed spin "
                "three-corner is invariant under four-bordism of these bundles by Stokes' "
                "theorem. A primitive comparison sign along the circle gives one; the zero "
                "sign gives zero. Therefore the bridge-to-zero construction used for "
                "four-walls cannot be repeated on every three-corner. Other choices of "
                "corner data and other extended trivializations require a separate analysis."
            ),
        },
        "scope": (
            "The restricted invertible counterterm and its determinant lines are specified "
            "as an effective relative theory. The lift-dependent modification of the V121 "
            "root sum tested in V125 remains excluded. The construction applies to ordinary "
            "five-bordisms between closed four-walls in a fixed marked sector. A theory of "
            "corners, a regulator where isotropy changes, an extension to unrestricted normal "
            "connections and realization by the original tensor or defect action need "
            "additional structure."
        ),
        "sources": ["https://arxiv.org/abs/hep-th/9405012",
                    "https://arxiv.org/html/2311.18023#S3",
                    "https://arxiv.org/abs/1905.05391"],
    }
