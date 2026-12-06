"""Absolute free Dirac eta values on the round RP3 times two-sphere probe."""

from fractions import Fraction

import susy_v114_compensated_kk_anomaly_audit as v114
import susy_v115_b0_defect_inflow_audit as v115


def round_product_xi(index, sign):
    """Real reduced eta for sphere index times the chosen round lens spinor."""
    if sign not in (0, 1):
        raise ValueError("The RP3 line must be trivial or the flat sign")
    return Fraction(index*(2*sign-1), 8)


def charged_sphere_indices(kernel):
    """Use E_w=F+1, E_c=1³, L2=F, deg(F)=1 and ordinary spin on S²."""
    gauge_degree = {"1": 0, "E_w": 1, "E_w^dual": -1}
    indices = {}
    for name, field in kernel["charged_bulk_fields"].items():
        q = field["external_charge"]
        if q % 2:
            raise ValueError("The smooth line no longer factors through the determinant")
        index = gauge_degree[field["gauge_bundle_without_external_line"]] + field["multiplicity"]*(q//2)
        indices[name] = index
    if (set(indices) != {"H_uA", "A0", "B0", "H_uB", "H_dC", "H_dSigma"}
            or kernel["D_R_neutral_Spin11_vector_gaugino_components"] != 13
            or not kernel["D_R_neutral_external_abelian_gaugino"]):
        raise ValueError("The V114 compact charged kernel changed")
    return indices


def build_round_bulk_eta(v122, v123, v124):
    parent = v114.common.load_bound(v114.OUT_JSON, v115.PARENT_CORE)
    kernel = parent["smooth_zero_mode_holonomy"]
    indices = charged_sphere_indices(kernel)
    pa = parent["existing_wall_mass_cancellation"]["P_A_line"]
    if pa["representation"] != "L_2^3 tensor rho for the scalar and Weyl gauge/D_R factors.":
        raise ValueError("The V114 localized A0 mass partner changed")
    projected = v122["projected_H267_spectra"]["spatial_sectors"]
    packet = v123["conditional_wall_packets"]
    inverse = v124["parity_tagged_inverse"]["physical_strata"]
    marked_inverse = v124["marked_affine_normal"]["ordinary_curvature_inverse_on_horizontal_sign_root"]

    # Half-normal sign, R-center compensation, and physical parity act differently.
    # Values here are the actions on bulk hyperinos, gauginos, the independent
    # physical P line, and the horizontal half-normal used by the ordinary inverse.
    cases = {
        "trivial": (0, 0, 0, 0),
        "uniform_smooth_spin": (1, 1, 0, 1),
        "matched_normal_and_R": (1, 0, 0, 1),
        "physical_P_trivial_root": (0, 0, 1, 0),
        "physical_P_and_sign_root": (0, 0, 1, 1),
    }
    result = {}
    for name, (hyper_sign, vector_sign, physical_p, root) in cases.items():
        others = {field: round_product_xi(n, vector_sign if field == "H_dSigma" else hyper_sign)
                  for field, n in indices.items()}
        pa_xi = round_product_xi(3, hyper_sign)
        if others["A0"] + pa_xi != 0:
            raise ValueError("A0 and its covariantly matched P_A no longer pair")
        sectors = {}
        for item in projected:
            key = f"A{item['alpha']}_T{item['tau']}"
            active = packet["four_quotient_sectors"][key]["active_quotient_packets"]
            h267 = sum(round_product_xi(row["L2_exponent"]*row["multiplicity"],
                                        hyper_sign ^ (physical_p*row["sigma_exponent"]))
                       for row in item["H267_modes"])
            wall = sum((round_product_xi(k, physical_p*p) for site in active
                        for k, _, p in packet["packet_data"][site]["left_Weyl_weights_k_r_p"]),
                       Fraction(0))
            inv = sum((round_product_xi(k*n, root*(nu % 2)) for site in active
                       for k, nu, n in inverse[site]["inverse_signed_lines_k_nu_count"]),
                      Fraction(0))
            expected = Fraction(marked_inverse["four_sectors"][key]["RP3_x_S2_exponent_mod1"])
            if inv % 1 != root*expected:
                raise ValueError("The absolute inverse differs from the V124 normalized sign")
            smooth = h267+sum(others.values())
            subtotal = smooth+wall+inv
            sectors[key] = {
                "H267_reduced_eta": str(h267),
                "all_displayed_smooth_reduced_eta": str(smooth),
                "V123_packet_reduced_eta": str(wall),
                "ordinary_inverse_mod_one": str(inv % 1),
                "smooth_plus_packet_and_inverse_mod_one": str(subtotal % 1),
                "adding_covariant_PA_mod_one": str((subtotal+pa_xi) % 1),
            }
        result[name] = {
            "V114_non_H267_contributions": {k: str(v) for k, v in others.items()},
            "covariant_PA_reduced_eta": str(pa_xi), "sectors": sectors,
        }
    return {
        "parent_V114_core": parent["core_sha256"],
        "sphere_indices_on_unit_determinant_flux": indices,
        "spin_and_product_formula": (
            "Take round RP3 in the spin orientation for which the flat sign minus the unit "
            "has reduced eta +1/4. The spherical Dirac eta values are ±1/4 and their "
            "kernels vanish, giving reduced eta -1/8 for the unit and +1/8 for the sign. "
            "On RP3 times S², the nonzero sphere levels pair exactly. Each external "
            "bundle pulled back from S² multiplies the lens reduced eta by its integral "
            "first Chern number. V114's positive vertical KK pairing then gives the "
            "compact smooth result. The thirteen centralizer vector gauginos have zero "
            "first Chern number in the adjoint, as does the Abelian gaugino singlet."
        ),
        "background": (
            "Use unit sphere line F, E_w=F+1, E_c=1³, L2=F, K=1. Set D_R holonomy to "
            "one throughout. The flux obeys the connected quotient constraint. L2² "
            "has degree two, so this tests an off-shell background."
        ),
        "four_sector_absolute_free_operator_subtotals": result,
        "transport_conventions": (
            "Uniform smooth spin twists every smooth spinor. Matched normal and R twists "
            "bulk hyperinos but cancels on gauginos. In these two comparisons the V123 "
            "fields use the independent tangent module or the specified trivialized "
            "horizontal spin/R factor when available. The separately tabulated P_A "
            "follows A0 to preserve their written constant mass. The physical P cases "
            "use the actual sigma charges of H267 and the activated V123 fields, with "
            "P-even nonsinglets and P_A. The second P row evaluates the same field "
            "actions with an independently specified comparison root for the ordinary "
            "inverse. Identifying this root with an allowed lift of the physical "
            "operator network requires the corresponding representation data."
        ),
        "scope": (
            "These are absolute eta values for the indicated free projected Dirac "
            "operators in the round product metric and for the chosen ordinary index "
            "inverse. They exclude other localized matter, a microscopic tensor/WCS "
            "phase, the full neutral supergravity/ghost sector and general metrics or "
            "orbifold gluings. On this odd-flux probe V121 supplies an anomaly character "
            "at physical P; a root cochain for H cannot be assumed to exist globally. "
            "A partition function or a physical vacuum on this background is a different "
            "calculation."
        ),
        "primary_spherical_eta_source": (
            "https://www.math.uni-potsdam.de/fileadmin/user_upload/Prof-Geometrie/"
            "Dokumente/Publikationen/determinante.pdf"
        ),
    }
