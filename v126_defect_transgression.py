"""Recover the connected part of the H267 phase across a transverse Higgs zero."""

from fractions import Fraction

import sympy as sp

from susy_v113_compact_wall_monodromy_audit import require
from v121_wall_topological_lifts import square_root_sum


def families_flux_check(bulk_rows, defect_rows, turns):
    """Vary the S¹ holonomy on S¹ x CP¹ x CP¹ with L of bidegree (1,1)."""
    # On the surface the twisted spin index is k². On the smooth (2,2)
    # divisor curve L has degree four and the twisted spin index is 4k.
    from_bulk = sum(w["multiplicity"]*w["L2_exponent"]**3 for w in bulk_rows)*turns
    from_sheets = sum(4*n*k*k for k, _, _, n in defect_rows)*turns
    return tuple(v % 1 for v in (from_bulk, from_sheets, from_bulk-from_sheets))


def build_defect_transgression(v122, v125, defect):
    h, p1, p1d = sp.symbols("h p1 p1d")
    projected = v125["absolute_projected_H267_operator"]["four_sectors"]
    rows = {}
    for sector in v122["projected_H267_spectra"]["spatial_sectors"]:
        name = f"A{sector['alpha']}_T{sector['tau']}"
        packet = defect["H267_spin_Thom_packets"][name]
        rank = sp.Integer(packet["signed_rank"])
        squared = sp.Integer(packet["signed_squared_charge_sum"])
        k1, k3 = projected[name]["APS_linear_and_cubic_moments"]
        p4 = (squared/2 + rank/6)*h**2 - rank*p1/24
        defect_index = squared*h**2/2-rank*p1d/24
        require(sp.expand(2*h*p4-k3*h**3/6+k1*h*p1/24) == 0
                and sp.expand(p4-defect_index+rank*(p1-p1d-4*h*h)/24) == 0,
                "Bulk and defect index densities differ by more than the normal correction")
        probe = families_flux_check(sector["H267_modes"], packet["rows_k_r_p_count"], Fraction(1, 32))
        require(probe[2] == Fraction(2*(rank+squared), 32) % 1,
                "The flux benchmark disagrees with the transgression variation")
        hopf_plus = -Fraction(k3, 6)*Fraction(1, 2)**3
        saved_hopf = Fraction(v125["Higgs_reduction_and_connection_transgression"]["four_sectors"]
                              [name]["S5_contact_exponent_at_half_mod_one"])
        require((-hopf_plus) % 1 == saved_hopf,
                "The translation between the V125 Hopf connection conventions changed")
        rows[name] = {
            "P4_on_filling": str(p4),
            "defect_index_on_divisor": str(defect_index),
            "bulk_defect_and_correction_variations_mod_one": [str(v) for v in probe],
            "S5_exponents_d_plus_and_d_minus_pi_i_theta": [str(hopf_plus % 1), str(saved_hopf)],
        }
    return {
        "four_sectors": rows,
        "unitary_connection_convention": (
            "For the positively oriented complex divisor use h=i F_nabla/(2 pi), as in "
            "Freed-Lott (2-4). The normalized transgression from a sign-flat reference "
            "is therefore -(nabla-nabla0)/(2 pi i). For the literal V125 connection "
            "d+2 pi i t theta, the cubic Hopf exponent at t=1/2 is -K3/48. The entries "
            "printed in V125 instead apply to d-2 pi i t theta. They are conjugate. "
            "The parallel-Higgs result, mod-two signs and the K3 sign witness agree "
            "in the two conventions."
        ),
        "full_formula": (
            "Choose a spin six-filling W of the closed base Y over BU(1) extending the "
            "determinant line L, with product collars for the boundary connections and "
            "metrics. Omega5Spin(BU(1)) vanishes. Extend B0 to a transverse section of "
            "L² relative to its boundary, giving a four-divisor D with boundary Z. Use "
            "the actual finite-tagged packet F on Z and its finite-neutral version F0 "
            "on D. Let h be the normalized determinant Chern form, R the virtual rank "
            "and S the signed squared-charge sum. With P4=(S/2+R/6)h²-R p1(TW)/24, "
            "the full H267 exponent is xi_Z(F) + integral_W 2h P4 minus "
            "integral_D (S h²/2 - R p1(TD)/24), modulo one. The finite tags do not "
            "need to extend flat over W. Their rank-zero contribution is computed by "
            "the flat spin pushforward. Apply APS separately to the ordinary eF0 on Y "
            "and F0 on Z for the remaining difference. Changing either filling changes "
            "the corresponding index integral by an integer. The formula also applies "
            "with a transverse perturbation of B0 while keeping the original bulk "
            "operator fixed. It gives no physical spectrum for a singular vortex core."
        ),
        "intrinsic_boundary_transgression": (
            "Away from Z put b=B0/|B0| and Gamma=-(b^-1 nabla_(L²) b)/(2 pi i). "
            "This gauge-invariant angular form is locally integrable at a transverse "
            "zero. Its meridian integral tends to -1 around a positively oriented sheet; "
            "its distributional derivative is 2h-delta_Z. Extend the same construction "
            "over W and its transverse zero divisor D. On D compare the ambient tangent "
            "connection with TD plus the complex normal connection induced from L². Define "
            "d CS_p1=p1(TW)|D-p1(TD)-4h². Stokes gives the connected correction "
            "integral_Y Gamma P4 - (R/24) integral_Z CS_p1. With product collars this "
            "uses only Y, the given Higgs and connection, the intrinsic metric on Z, and "
            "the tangent splitting via the normal derivative of the section. Transfer the "
            "normal unitary connection using its polar isometry. The two filling integrals "
            "fix the orientation and normalization of the expression. For empty Z the "
            "current is smooth and equals twice the geometrically normalized gamma."
        ),
        "nonzero_transgression_witness": (
            "Take Y=S¹ x CP¹ x CP¹ with its product spin structure. L has bidegree (1,1); "
            "choose B0 with smooth bidegree (2,2) zero curve, so Z is S¹ times that curve. "
            "Hold the intrinsic metrics, spin structures and finite lines fixed and increase "
            "the determinant holonomy along the first circle by 1/32 turn in the V125 APS "
            "orientation. On the four-dimensional surface the spin index of L^k is k². "
            "On the curve it is 4k since deg(L|curve)=4. Multiplying each index by its "
            "circle shift k/32 computes both variations independently by product Dirac. "
            "The bulk-minus-defect correction has exponents 1/2,0,0,7/8 in sector order."
        ),
    }


def check_existing_mass_symbol(v115, defect):
    old = v115["defect_symbol_and_relative_response"]
    require(old["rank_two_bundle"].startswith("F=E_w tensor L2^-1")
            and old["normal_weights"]["normal_line"] == 2
            and "rho^-1" in old["mass_map"], "The original weak-doublet mass symbol changed")
    sheet = Fraction(defect["comparison_sign"]["two_vortex_test"]["one_sheet_eta_relative_mod_one"])
    possible = [(2*rank*sheet) % 1 for rank in (0, 2)]
    require(possible == [0, 0] and (2*sheet) % 1 == Fraction(1, 2),
            "The two-sheet mass-symbol diagnostic changed")
    return {
        "two_sheet_doublet_exponents_for_unit_or_scalar_minus_one": list(map(str, possible)),
        "required_two_sheet_exponent": str((2*sheet) % 1),
        "test": (
            "Fix effective parity and take rho trivial on the unit-flux RP³ x S² probe. "
            "The pre-existing B0 H_uB H_dSigma mass has one weak doublet defect bundle, "
            "E_w L^-1. On each of the two RP³ sheets it is two trivial complex lines "
            "before any extra sign. A sign automorphism natural for the full U(2) weak "
            "group is scalar on the fundamental doublet. A uniform sign on both "
            "components would give exponent 2*(2/4)=1 in total; leaving both unchanged "
            "gives zero. Neither supplies the required half-integer. The original locked "
            "P action leaves these two mass partners parity even. A selected weak line "
            "or an additional surface sector would require further data. This rules out "
            "using this written mass symbol alone with the determinant and gauge bundle fixed."
        ),
    }


def free_surface_test():
    """Compare a dynamical free chiral pair to its invertible anomaly theory."""
    # A flat complex chiral spinor on a torus has one constant zero mode
    # exactly when both boundary conditions are periodic. A bit 1 is antiperiodic.
    tangent_bits = (1, 0)
    degree_l = 2
    sheets = 2*degree_l
    finite_sum = square_root_sum((1, 2), bool(degree_l % 2), False)
    rows = []
    for comparison in ((0, 0), (1, 0)):
        charged_bits = tuple(a ^ b for a, b in zip(tangent_bits, comparison, strict=True))
        charged_zero = int(charged_bits == (0, 0))
        neutral_zero = int(tangent_bits == (0, 0))
        rows.append({
            "charged_kernel_complex_dimension_all_sheets": sheets*charged_zero,
            "neutral_kernel_complex_dimension_all_sheets": sheets*neutral_zero,
            "free_surface_partition_vanishes_without_insertions": bool(charged_zero or neutral_zero),
            "unchanged_finite_wall_sum": str(finite_sum),
        })
    return {
        "comparison_trivial_then_primitive": rows,
        "geometry_and_scope": (
            "In a singly decorated sector take X=T² x S², the determinant line pulled back "
            "with degree two on S² and a transverse section of its square with four simple "
            "positive zeros. The induced spin structure on each flat T² sheet is the base "
            "one because the normal root is pulled back from the sphere. Choose it antiperiodic "
            "on the first circle and periodic on the second. Hold the old effective parity "
            "zero and the other finite data trivial. A minimal free realization as a "
            "dynamical charged chiral fermion and an opposite neutral one has no kernel at "
            "trivial comparison sign. A sign on the first circle makes the charged fermion "
            "periodic on both cycles on all four sheets. Its partition with no insertions "
            "then vanishes; the uncharged fermion stays invertible. Reversing both chiralities "
            "has the same kernel test. The original finite groupoid weight is 2 for both "
            "representatives since H=0 and the insertion vanishes. This distinguishes "
            "equality of effective anomaly lines from equality of a new dynamical free "
            "determinant. It excludes this elementary free addition at fixed backgrounds."
        ),
    }
