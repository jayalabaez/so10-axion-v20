"""Integral combined-spin refinements of the corrected ordinary normal inverse."""

from fractions import Fraction
from itertools import product

import sympy as sp

import v124_mixed_normal_character as mixed
import v126_combined_spin_periods as periods


MINIMAL_CUPS = {"z00": (-1, 2), "z11": (0, -2), "z10": (1, 0)}


def cup_at(normal_half, a, b):
    return a*periods.c*normal_half**2 + b*normal_half**3


def comparison_coordinates(lines, a, b, change_tangent):
    """Old Weyl lines pick up lambda^(nu+t); the extra cup adds 2a g(L,lambda)."""
    if b % 2:
        raise ValueError("an odd normal cube requires its own torsion calculation")
    coords = list(mixed.spectrum_coordinates(
        (k, nu, 0, (nu+int(change_tangent)) % 2, n) for k, nu, n in lines))
    coords[4] = (coords[4]+2*a) % 4
    if any(value for i, value in enumerate(coords) if i not in (4, 8)):
        raise ValueError("another finite comparison character survived")
    return [coords[4], coords[8]]


def solve_site(density, lines, representative):
    old = sp.sympify(density)
    u, x = periods.u, periods.x
    original_periods = [periods.cp2_sphere_period(old, norm, det)
                        for norm, det in periods.WITNESSES.values()]
    # On CP² × S² the two tests evaluate (c m²,m³) to (1/4,0) and (0,3/4).
    tests = [[periods.cp2_sphere_period(cup_at(x/2, *choice), norm, det)
              for choice in ((1, 0), (0, 1))] for norm, det in periods.WITNESSES.values()]
    admissible = []
    for a, b in product(range(4), repeat=2):
        values = [p+a*r[0]+b*r[1] for p, r in zip(original_periods, tests, strict=True)]
        if all(value.is_Integer for value in values):
            admissible.append([a, b])
    a, b = representative
    if admissible != [[a % 4, b % 4]]:
        raise ValueError("the two necessary period tests selected unexpected shifts")
    corrected = sp.expand(old+cup_at(x/2, a, b))
    basis = periods.basis_coordinates(corrected)
    if not all(n.is_Integer for n in basis):
        raise ValueError("the corrected density has no integral V126 Spin-c refinement")
    coords_fixed = comparison_coordinates(lines, a, b, False)
    coords_same = comparison_coordinates(lines, a, b, True)
    # At a flat reference N0 of the same topology, the spin-c Dirac with
    # determinant N0 is the spin Dirac twisted by M0 on a spin presentation.
    # Its g(M0,lambda) coefficient is one. It has no G(L,lambda) term.
    normalized = [coords_fixed[0], (coords_fixed[1]-int(basis[3])) % 4]
    if normalized != [0, 0]:
        raise ValueError("reference spin-c subtraction failed to cancel the remaining character")
    u0 = sp.Symbol("u0")
    difference = a*periods.c*(u+u0) + b*(u**2+u*u0+u0**2)
    if sp.expand((u-u0)*difference-cup_at(u, a, b)+cup_at(u0, a, b)) != 0:
        raise ValueError("flat-reference transgression has wrong curvature")
    return {
        "unique_coefficients_mod4": admissible[0], "chosen_coefficients": [a, b],
        "corrected_Spin_c_basis_A_Q_B_I": list(map(int, basis)),
        "corrected_density": str(corrected),
        "new_periods_on_two_V126_witnesses": [str(periods.cp2_sphere_period(corrected, n, d))
                                             for n, d in periods.WITNESSES.values()],
        "coefficient_of_alpha_in_new_cup_transgression": str(sp.expand(difference)),
        "residual_gL_gM_at_fixed_tangent_spin": coords_fixed,
        "residual_gL_gM_for_two_presentations_of_same_Spin_c": coords_same,
        "reference_spin_c_eta_copies_to_subtract": int(basis[3]),
        "after_reference_spin_c_subtraction_at_fixed_tangent": normalized,
    }


def lens_character_turns(weights, alpha):
    """Deck vs zero effective holonomy on the bounding L³(8;1) spin structure."""
    return sum((Fraction(count*k*((2*r+4*alpha*p) % 8)**2, 16)
                for k, r, p, count in weights), Fraction(0)) % 1


def reference_torsion_probe(rows, v122, v123):
    if v122["core_sha256"] != v123["parent_core_sha256"]:
        raise ValueError("the projected H267 parent is not the V123 ancestor")
    shifts = v122["marked_monodromic_cover_reduction"]["effective_horizontal_holonomies"]
    if (shifts["D_R"], shifts["P"]) != ("a+t", "p+alpha*r2(t)"):
        raise ValueError("the named compensated deck holonomies changed")
    # On the oriented lens space the primitive normal spin-root character
    # has self-pairing 1/8. The actual plane is its square, of order four.
    plane_square = Fraction(2**2, 8)
    flat_q = {s: (row["corrected_Spin_c_basis_A_Q_B_I"][1]*plane_square) % 1 for s, row in rows.items()}
    packets = v123["conditional_wall_packets"]
    spectra = {}
    for sector in v122["projected_H267_spectra"]["spatial_sectors"]:
        alpha = sector["alpha"]
        name = f"A{alpha}_T{sector['tau']}"
        active = packets["four_quotient_sectors"][name]["active_quotient_packets"]
        hyper = [(z["L2_exponent"], z["rho_exponent_mod4"], z["sigma_exponent"], z["multiplicity"])
                 for z in sector["H267_modes"]]
        hyper_turn = lens_character_turns(hyper, alpha)
        activated = {s: lens_character_turns([(*z, 1) for z in packets["packet_data"][s]["left_Weyl_weights_k_r_p"]],
                                              alpha) for s in active}
        spectra[name] = {
            "H267_turns": str(hyper_turn),
            "active_packet_turns_by_site": {s: str(turn) for s, turn in activated.items()},
            "H267_plus_active_packets_turns": str((hyper_turn+sum(activated.values())) % 1),
            "option_retaining_Q_reference_turns": str(sum(flat_q[s] for s in active) % 1),
            "option_subtracting_entire_reference_turns": "0",
        }
    return {
        "geometry": (
            "Use L³(8;1) x S² with the lens spin structure induced by its Euler-eight line disk, "
            "unit determinant flux on S², and the positive linking convention 1/8. A primitive "
            "flat smooth root M0 squares to an order-four plane N0. The flat Q=c x² evaluation "
            "is 2²/8=1/2. The reference is raw smooth-cover quarter-turn data."
        ),
        "Q_reference_turns_by_site": {s: str(v) for s, v in flat_q.items()},
        "projected_fermion_method": (
            "Use the particular V122/V123 compensated deck generator B_R=A D_R, with t=M0², "
            "a=p=0. The rebased effective tag exponent on the lens is q=2r+4 alpha p_line. "
            "Subtract zero effective finite holonomy at the same projected spectrum, determinant, "
            "metric and spin. A line of determinant weight k has sphere index k. The reduced "
            "lens eta minus its neutral value is q²/16 by the spin disk index with relative "
            "self-intersection 1/8. This diagnostic differs from subtracting the same-geometry "
            "effective reference (t,alpha*r2(t)) used for the inherited normalized finite variation."
        ),
        "sectors": spectra,
        "scope": (
            "The calculation uses the specified projected H267 and active V123 fields with "
            "trivial extra horizontal spin/R factor. It does not include every field, a "
            "six-dimensional tensor response, or a gluing law identifying unmarked orbifolds. "
            "An optional normal-reference term is not fixed by this subset of fermions."
        ),
    }


def build_quantized_normal_repair(v123, v124, v126, v122):
    original = v126["combined_tangent_normal_spin_periods"]["classifications"]["V124_actual_inverse"]
    virtual = v124["parity_tagged_inverse"]["physical_strata"]
    rows = {site: solve_site(original[site]["density"], virtual[site]["inverse_signed_lines_k_nu_count"], ab)
            for site, ab in MINIMAL_CUPS.items()}
    if any(row["residual_gL_gM_for_two_presentations_of_same_Spin_c"] != [0, 0] for row in rows.values()):
        raise ValueError("the combined structure still depends on its decomposition")
    disk = v123["independent_normal_root_torsion_probe"]["normal_root_C8_spin_disk"]
    generator = Fraction(disk["xi_of_flat_product_(sigma-1)(M-1)"])
    if generator != Fraction(1, 2):
        raise ValueError("the order-eight mixed character probe changed")
    activations = v123["conditional_wall_packets"]["four_quotient_sectors"]
    sectors = {}
    for name, packet in activations.items():
        active = packet["active_quotient_packets"]
        coeff = [sum(rows[s]["residual_gL_gM_at_fixed_tangent_spin"][i] for s in active) % 4
                 for i in range(2)]
        if coeff[0] != 0:
            raise ValueError("a comparison sign survives on the rebased marked atlas")
        sectors[name] = {
            "corrected_integral_A_Q_B_I": [sum(rows[s]["corrected_Spin_c_basis_A_Q_B_I"][i] for s in active)
                                            for i in range(4)],
            "residual_gL_gM_at_fixed_tangent_spin": coeff,
            "C8_disk_L_trivial_M_primitive_lambda_M4_fixed_tangent_turns": str(coeff[1]*generator % 1),
            "C8_disk_same_combined_Spin_c_turns": "0",
            "C8_disk_after_additional_flat_reference_spin_c_subtraction": "0",
        }
    return {
        "domain": "smooth combined Spin(T plus N) = Spin-c(T) with determinant N, independent gauge line L",
        "ansatz": "On an ordinary spin presentation use m=c1(M)=x/2 and add a c m² + b m³ to the frozen ordinary inverse P, c=c1(L), x=c1(N).",
        "sites": rows, "sectors": sectors,
        "quantization": (
            "The two spin-c CP² x S² periods constrain (a,b) modulo four. Their solution "
            "is sufficient since P+C is an integer combination of the V126 indices A,B,I "
            "and the ordinary integral cup Q. These give an absolute exponentiated eta/cup "
            "response on closed manifolds carrying the combined spin-c data without a "
            "separately specified equivariant square root. The chosen cup corrections sum "
            "to zero in the formal all-three-strata combination. Only the activated strata "
            "enter a physical sector."
        ),
        "lifted_equivalence_and_torsion": (
            "On independent spin backgrounds with ordinary lines L,M the old APS inverse "
            "times the displayed differential cup and the pulled-back combined refinement "
            "have equal index density. Their flat ratio is trivial: in degree five of "
            "spin bordism of BU(1)^2 the sole entry is H4 with mod-two coefficients. Its "
            "outgoing d2, dual to Sq² of each degree-two variable, removes both square "
            "directions. The incoming d2 from integral H6 removes the cross term since "
            "Sq²(c m)=c²m+c m². The relative phases thus agree on all closed such backgrounds."
        ),
        "comparison": (
            "A flat sign delta has order two as a differential character. The change of "
            "a c m² under m -> m+delta is a c delta². Its closed exponent is "
            "(a/2) integral H lambda³. The even b normal cubes have no variation. The "
            "forced a parities at z00,z11,z10 are 1,0,1. The old g(L,lambda) comparison "
            "therefore cancels site by site. At fixed tangent spin the remaining "
            "g(M,lambda) terms vanish for a rebased sign-only M, since the coefficients "
            "are real sign lines. At arbitrary M this change can change the spin-c "
            "structure. On the V123 order-eight disk M primitive, lambda=M^4, the mixed "
            "generator is one half. A simultaneous spin and M shift describes the same "
            "spin-c structure and cancels identically, also on that disk."
        ),
        "absolute_phase_with_flat_reference": (
            "Give the same normal plane a chosen flat reference connection N0. Put "
            "alpha=i(nabla_N-nabla_N0)/(4 pi), with d alpha=u-u0 for the normalized "
            "half-plane curvature forms. Subtract from the absolute P+C phase the "
            "transgression alpha [a c(u+u0)+b(u²+u u0+u0²)]. Its derivative is "
            "C(u)-C(u0). The resulting closed effective model has curvature P+C(u0)=P "
            "on families where the specified reference is flat. The remaining reference "
            "phase is specified by the genuine spin-c refinement and can carry torsion. "
            "Holding both connections and the same combined structure fixed avoids a "
            "choice of any half-normal line. On general curved-normal families without "
            "such reference the corrected local polynomial is P+C, leaving C as a local "
            "difference from the inherited matter cancellation. This construction does "
            "not produce an original-action derivation or an extension to all orbifold stabilizers."
        ),
        "optional_reference_spin_c_subtraction": (
            "On a family with a flat reference N0, further subtract i_s times the reduced "
            "reference spin-c Dirac eta with trivial gauge twist. Here i_s is the integer "
            "coefficient of I in the corrected basis. Its local six-form J(x0/2) is zero "
            "because x0=0 as a curvature form. On independent spin presentations with a "
            "root M0 at the reference connection, a change of M0 by Lambda at fixed tangent "
            "changes that eta by g(M0,lambda): the pure eta of the real virtual sign "
            "Lambda-1 vanishes. The mixed eta g(M,lambda) agrees with g(M0,lambda) since "
            "the roots differ only in connection and its virtual flat factor has zero "
            "Chern-character form. The integers i_s reduce modulo four to the remaining "
            "g(M,lambda) coefficients. Thus the modified model is invariant even under "
            "a fixed-tangent sign change on these lifted tests, including the primitive "
            "order-eight disk. Simultaneous tangent/root changes also preserve the "
            "reference operator as the spin-c structure is unchanged. This is an added "
            "flat normalization chosen here. Absolute torsion phases independent of that "
            "comparison, and variation on general non-spin backgrounds with no separate "
            "spin presentation, are not determined by this test."
        ),
        "normalization_retaining_ordinary_Q": (
            "Subtract at N0 all the genuine index factors A,B,I of the corrected absolute response, "
            "retaining its integer ordinary Q=c x² factor. Comparing the two index connections "
            "on a cylinder gives the original geometric transgression of P times the exponentiated "
            "ordinary Q term at N0, with coefficient from the chosen integral basis. This expression "
            "is independent of the spin-c presentation even on a non-spin tangent bundle admitting "
            "the stated combined structure. It fixes a different absolute torsion value from "
            "subtracting the entire reference; both choices have the same local curvature on "
            "flat-reference families. The retained term can be shifted by an ordinary integer "
            "normal-plane cup. The microscopic theory has not selected the coefficient."
        ),
        "normal_reference_lens8_times_sphere": reference_torsion_probe(rows, v122, v123),
        "references": ["https://arxiv.org/abs/hep-th/9405012", "https://arxiv.org/abs/math/0211216"],
    }
