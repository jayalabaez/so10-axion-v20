"""Ordinary hyperbolic tensor action upstairs on the V129 smooth lens family."""

from fractions import Fraction
from math import comb

import sympy as sp

from susy_v70_spin11_localized_parent_spin_flavor_completion_audit import VECTOR_SECTORS


def mapping_torus_linking(monodromy):
    """Compute the self-linking of the first translation in the mapping torus."""
    relation = monodromy - sp.eye(2)
    generator = sp.Matrix([1, 0])
    rational_sweep = relation.inv() * generator
    order = int(sp.ilcm(*(entry.q for entry in rational_sweep)))
    sweep = order * rational_sweep
    # Sweep the integral one-cycle along the mapping circle. Its boundary is
    # order*generator and its transverse intersection is the fibre intersection.
    intersection = int(sp.Matrix.hstack(sweep, generator).det())
    return {
        "monodromy_minus_identity": [[int(n) for n in row] for row in relation.tolist()],
        "translation_coinvariant_order": abs(int(relation.det())),
        "first_translation_order": order,
        "swept_integral_cycle": list(map(int, sweep)),
        "linking_turns": str(Fraction(intersection, order) % 1),
    }


def source_projection(b, tau, odd_planes):
    """Keep coefficients of terms that can survive integration over the torus."""
    # e_i=e_i0+n_i*d; s=sum(e_i), h'=s+2k.  The class
    # ell=-c2(E)-2*s*k-2*k² is integral even with two-torsion.
    # Consequently the d² coefficient of ell is -choose(odd_planes,2) mod 2.
    # Mixed basic*d terms push to zero since pi_!d is its fibre degree, zero.
    determinant_bit = odd_planes % 2
    return [(bb*comb(odd_planes, 2) + tt*determinant_bit) % 2
            for bb, tt in zip(b, tau, strict=True)]


def lens_family_check(multiple, lift_weight, sphere_flux=1):
    """C8-root pullback on L³(8*multiple;1), with positive linking."""
    if multiple <= 0:
        raise ValueError("the lens order must be positive")
    order = 8*multiple
    root = multiple*lift_weight % order
    normal = 2*root % order
    return {
        "lens_order": order,
        "root_C8_weight": lift_weight % 8,
        "pi_push_second_source_lens_coefficient": 2*normal % order,
        "Q_turns": str(Fraction(sphere_flux*normal**2, order) % 1),
    }


def build_lens_tensor_response(v119, v120, v129):
    frozen = v119["tensor_lattice_and_tadpole_constraints"]["fixed_continuous_factorization"]["embeddings"]["even_U"]
    tau = frozen["source_signs"]["minus_b"]["h_square_coefficient"]
    inherited = v120["determinant_reduction"]["inherited_even_U"]
    probe = v129["combined_spin_refinement"]["normal_reference_lens8_times_sphere"]
    if (frozen["a"] != [2, 2] or frozen["b"] != [2, -1] or tau != [-60, -18]
            or inherited["relative_phase"] != "1"
            or "locked C2 parity has trivial tensor-source projection" not in inherited["reason"]
            or set(probe["sectors"]) != {"A0_T0", "A0_T1", "A1_T0", "A1_T1"}
            or "t=M0², a=p=0" not in probe["projected_fermion_method"]
            or "E_w=L+1, E_c=1³" not in v129["remaining_projected_lens_modes"]["fixed_gauge_background"]):
        raise ValueError("the connected tensor or the V129 product-gauge probe changed")
    sectors = {row["name"]: row for row in VECTOR_SECTORS}
    signs = [sectors[label]["w"] for label in ("weak_hol", "color_hol")
             for _ in range(sectors[label]["dimension"])]
    linking = mapping_torus_linking(sp.Matrix([[0, -1], [1, 0]]))
    push_bits = source_projection(frozen["b"], tau, signs.count(-1))
    if signs != [1, 1, -1, -1, -1] or linking["linking_turns"] != "1/2" or push_bits != [0, 1]:
        raise ValueError("the frozen vector translations or the lens pushforward changed")
    tadpole = v119["tensor_lattice_and_tadpole_constraints"]["three_sphere_tadpole_comparison"]
    if tadpole["normalization"] != "Use Bianchi [Y0]+PD[worldsheet charge]=0.":
        raise ValueError("the convention for magnetic source charge changed")
    # The lens Bockstein is injective on flat lens characters: H¹(L³;R)=0.
    source_image = [4*bit for bit in push_bits]
    required_current = [(-value) % 8 for value in source_image]
    # c(Y1) on the five-dimensional base is even. Pairing any 2z with
    # the lens character 4m vanishes, including torsion z.
    pairings = [str(Fraction(2*z*4, 8) % 1) for z in range(8)]
    return {
        "domain": "Smooth pre-orbifold torus family X=S² x ((S³ x T²)/C8) over "
                  "Y=L³(8;1) x S², product metric, frozen flat translations, B_R "
                  "quarter turn and the V129 sphere bundle. The diagonal C8 acts freely.",
        "ordinary_action": "exp(2πi integral_X Y1 Y2), with Yi=q1(TX)-bi ell+tau_i h'²",
        "gauge_translation_signs": signs,
        "flat_lines": "The fixed origin splits pi1(X)=Z² semidirect C8. Its abelianization "
                      "is C8 x C2. Write m for the primitive base lens line and d for "
                      "the sign on both translations with trivial deck value. Each "
                      "flat line differs from a pulled-back line by 0 or d; 2d=0 "
                      "as a differential character.",
        "mapping_torus": linking,
        "fiber_integrated_d_square": "4m",
        "linking_derivation": "Restrict to the torus mapping three-manifold above the lens "
                              "generator. Its torsion is C2 by the coinvariant calculation. "
                              "The flat sign is nontrivial on that generator, so its integral "
                              "Bockstein is the nonzero torsion class. Its differential "
                              "self-cup is the linking self-pairing. Positive and negative "
                              "orientation give the same half turn. This determines the "
                              "flat pushforward on Y, whose H1 is C8.",
        "spin_c_source": "For the five complex planes E and the reduced line K, put "
                         "s=c1(E), k=c1(K), h'=s+2k. The canonical integral Spin-c "
                         "half is ell=-c2(E)-2sk-2k²; this follows on the free "
                         "universal split torus, before evaluating torsion.",
        "source_projection": "Locally product tangent and normal connections pull back "
                             "from TY and the flat normal plane with root m. q1(TX) "
                             "pulls back. Changing a spin lift by a sign does not change "
                             "q1 (on Spin(2), 2(m+d)²=2m²). In each gauge plane the "
                             "flat translation part is 0 or d. In ell only -c2(E) "
                             "contributes to d² mod two. Its coefficient is minus "
                             "choose(3,2). Basic*d terms push to zero by the fibre "
                             "degree of d. Purely basic degree-four characters also push "
                             "to zero by the projection formula.",
        "fiber_integrated_sources_in_units_of_4m": push_bits,
        "first_source_even": "The first source is basic as a differential character: "
                             "both gauge coefficients kill all d terms. Its integral "
                             "class on Y is even: TY is the spin product tangent of a "
                             "3-manifold and S², and the normal contributes 2c1(m)². "
                             "Thus q1 has even characteristic and both gauge coefficients "
                             "are even. Differential divisibility of Y1 is unnecessary.",
        "base_pairings_for_all_even_characteristics_mod_one": pairings,
        "ordinary_smooth_turns_by_sector": {label: "0" for label in sorted(probe["sectors"])},
        "integral_tadpole": {
            "pi_push_cY_lens_Z8": source_image,
            "required_pi_push_magnetic_current_lens_Z8": required_current,
            "derivation": "Integration commutes with the integral characteristic map. "
                          "The Bockstein of 4m is 4u≠0 in H²(L³(8);Z)=Z8 since "
                          "u=c1(m) is primitive. Therefore the second integral source "
                          "on the smooth seven-manifold is itself nonzero.",
            "gauge_and_refinement_freedom": "Any additional basic line in E or K "
                         "contributes only basic or basic*d terms to a source. A d "
                         "shift in K is killed by the factors of two in ell and "
                         "h'. Any flat tensor refinement with unchanged integral "
                         "characteristic likewise preserves the integral obstruction.",
            "representative_for_required_projection": "For the origin section j, "
                         "J2=j_!(4u) realizes the required projected torsion charge "
                         "since pi_!j_! is the identity. Its dual is an oriented "
                         "base three-cycle S² times a lens one-cycle of class four "
                         "placed at the origin. Matching this projection is necessary; "
                         "the kernel of pi_! and physical string realization remain to check.",
            "split_t0_atlas_pi_push_cY_lens_Z8": [0, 0],
            "split_comparison": "With identity torus monodromy the family is Y x T². "
                         "The translation sign on T² lifts to a real character, so "
                         "its c1 and its differential self-cup are zero. Horizontal "
                         "basic deck twists leave the fibre pushforward zero. These "
                         "are two smooth-atlas pushforwards, not an invariant of a "
                         "choice of unmarked presentation.",
            "consequence": "If an equivariant source has the standard smooth pullback "
                         "on the quarter-turn atlas, a global source-free integral "
                         "trivialization would restrict to one there and is obstructed. "
                         "An extra source which vanishes on forgetting equivariance "
                         "cannot remove this obstruction. Off-shell evaluation of the "
                         "ordinary anomaly response is still defined. No compensating "
                         "microscopic source or class on the full quotient is constructed.",
        },
        "pointed_family_source_free_theorem": {
            "domain": "Pullbacks of the flat pointed square-torus family with structure "
                      "group C4 acting by J, frozen translation Wilson lines (two weak "
                      "planes even, three color planes odd), the ordinary inherited U "
                      "sources, and horizontal gauge bundles. Use compatible split "
                      "tangent connections, spin lifts where required, and no extra "
                      "vertical tensor-source characteristic. The Q statement assumes "
                      "a flat C8 lift M of the normal line N=2M.",
            "universal_fibre_integral": "pi_!(d²) is flat by fibre integration of "
                      "curvature and natural under pullback. The invariant sign on both "
                      "translations with trivial J lift descends on the universal flat "
                      "pointed family. Its pushforward is a character of C4. Restricting "
                      "to the circle with monodromy J gives the computed half turn, "
                      "which fixes that character uniquely as 2N. Hence pi_!Y2=2N. "
                      "The same d² coefficient applies for nonsplit horizontal gauge "
                      "bundles by c2(E_c tensor d)=c2(E_c)+2c1(E_c)d+3d².",
            "magnetic_condition": "Any allowed source current J with c(Y)+J=0 must "
                      "satisfy pi_!J2=-c1(2N). Vanishing of this projected magnetic "
                      "charge forces c1(2N)=0. This is necessary for a source-free "
                      "trivialization; other components may still obstruct it.",
            "differential_cup_proof": "With N=2M in differential cohomology, N²=M*(2N). "
                      "Since M is flat, its product with 2N is the flat character "
                      "associated to flat(M) cup c1(2N). Thus c1(2N)=0 implies N²=0 "
                      "as a differential character even if 2N has nonzero holonomy. "
                      "It follows that h*N² vanishes for every differential determinant "
                      "h, also after restriction to any fixed-point covering stratum. "
                      "The V129 ordinary-Q reference choices agree throughout this "
                      "subclass. The argument does not fix other fixed-stratum phases.",
            "unit_flux_lens_checks": [lens_family_check(k, j) for k, j in ((1, 1), (1, 2), (2, 1), (3, 1))],
        },
        "conclusion": "Projection formula pairs the basic Y1 with the flat order-two "
                      "4m, so the ordinary even-U factor is +1 for each decoration. "
                      "An absolute equivariant integration prescription on T²/C4, "
                      "including its stabilizer contributions, is still required. "
                      "A smooth-cover unit phase has multiple fourth roots.",
        "references": ["https://arxiv.org/abs/1808.01334", "https://arxiv.org/abs/math/0211216"],
    }
