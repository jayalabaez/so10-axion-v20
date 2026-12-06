"""Reduced eta and its horizontal spin-structure variation for the marked H267 tower."""

from fractions import Fraction

from v122_split_flat_character import reduce_split_flat_character


def spin_response(weights):
    """Compute the common sign twist on a spectrum of (k,r,p,multiplicity) rows."""
    linear = sum(k*n for k, _, _, n in weights)
    # In the expansion of (lambda-1)L^k rho^r sigma^p, the other possible
    # surviving terms have coefficients r, kr, kp, rp modulo two.
    sums = (sum(r*n for _, r, _, n in weights), sum(k*r*n for k, r, _, n in weights),
            sum(k*p*n for k, _, p, n in weights), sum(r*p*n for _, r, p, n in weights))
    if any(value % 2 for value in sums):
        raise ValueError("Horizontal finite tags enter the spin twist of this spectrum")
    return linear % 4


def lens_twist(weights, order, determinant_flux, determinant_flat, rho_flat, parity_flat):
    """Direct eta change on L(order,1) x S² under the nontrivial spin twist."""
    if order <= 0 or order % 2 or 4*rho_flat % order or 2*parity_flat % order:
        raise ValueError("The lens holonomies or spin twist do not have the required orders")
    total = Fraction(0)
    for k, r, p, count in weights:
        power = k*determinant_flat + r*rho_flat + p*parity_flat
        shift = order//2
        total += count*k*determinant_flux * Fraction((power+shift)**2 - power**2, 2*order)
    return total % 1


def build_bulk_spin_character(v122, v123):
    """Compute the product spin-five zero-mode phases from the saved geometric projection."""
    packet = v123["conditional_wall_packets"]
    sectors = {}
    for sector in v122["projected_H267_spectra"]["spatial_sectors"]:
        name = f"A{sector['alpha']}_T{sector['tau']}"
        bulk = [(w["L2_exponent"], w["rho_exponent_mod4"], w["sigma_exponent"],
                 w["multiplicity"]) for w in sector["H267_modes"]]
        k1 = sum(n*k for k, _, _, n in bulk)
        k3 = sum(n*k**3 for k, _, _, n in bulk)
        if [k1, k3] != sector["L2_first_and_third_chiral_moments"]:
            raise ValueError("The neutral H267 APS density differs from the projected census")
        coordinates = reduce_split_flat_character(bulk)
        a, b, u, v, w, q = coordinates
        if any((a, b, v, q, u % 4, w % 2)):
            raise ValueError("The H267 finite ratio is not a sum of the two characteristic signs")
        angle = spin_response(bulk)
        active = packet["four_quotient_sectors"][name]["active_quotient_packets"]
        localized = [(k, r, p, 1) for site in active
                     for k, r, p in packet["packet_data"][site]["left_Weyl_weights_k_r_p"]]
        localized_angle = spin_response(localized)
        controls = [str(lens_twist(bulk, 2, 1, 0, rh, ph)) for rh in (0, 1) for ph in (0, 1)]
        if controls != [str(Fraction(angle, 4))]*4:
            raise ValueError("The independent RP3 product calculation differs from the spin response")
        sectors[name] = {
            "projected_H267_Weyls": sum(n for _, _, _, n in bulk),
            "APS_linear_and_cubic_moments": [k1, k3],
            "absolute_finite_sign_coefficients_AHT_Hp3": [u//4, w//2],
            "bulk_spin_twist_mod4": angle,
            "localized_if_also_spin_twisted_mod4": localized_angle,
            "common_bulk_and_localized_spin_twist_mod4": (angle+localized_angle) % 4,
            "RP3_x_S2_bulk_exponents_finite_tags_00_01_10_11": controls,
        }
    if set(sectors) != {"A0_T0", "A0_T1", "A1_T0", "A1_T1"}:
        raise ValueError("The marked H267 sector labels changed")
    baseline = sectors["A0_T0"]["bulk_spin_twist_mod4"]
    for row in sectors.values():
        row["bulk_spin_twist_relative_to_A0_T0_mod4"] = (row["bulk_spin_twist_mod4"]-baseline) % 4

    return {
        "four_sectors": sectors,
        "absolute_H267_reduced_eta_on_closed_product": (
            "On the marked split quotient the V122 commuting vertical projection pairs every "
            "positive Kaluza-Klein mode with its opposite. Its full H267 reduced eta modulo one "
            "is the projected five-dimensional complex Weyl sum. Let W bound the spin base Y "
            "and extend L and its connection. Such a filling exists since Omega5Spin(BU1)=0. "
            "Write h=c1(L), H=h mod 2, A=a mod 2, T=beta4(a) mod 2. The eta is "
            "integral_W(K3*h^3/6-K1*h*p1/24) + <b_R*A*H*T+b_P*H*p^3,[Y]>/2 mod 1. "
            "The filling uses product collars and extensions of the boundary metric and "
            "connection. Closed filling changes give integral Dirac indices. The two saved "
            "coefficients b_R,b_P come from 4 xi((rho-1)(L-1)) and 2 xi((sigma-1)(L-1)) "
            "in V122. In either singly decorated sector the two remaining Weyls are conjugates "
            "and the full H267 phase equals one."
        ),
        "common_spin_twist": (
            "Twisting every five-dimensional spinor by the flat sign lambda changes its "
            "spin structure from s to s+lambda. The characteristic-number signs in the "
            "H267 formula have the same values on both spin structures. It suffices to twist "
            "the neutral determinant lines, for which the V122 coordinates with lambda as "
            "the parity line give k*g, g=xi((lambda-1)(L-1)) of order four. Thus the eta "
            "difference at fixed L,rho,sigma equals K1*g mod 1 for all horizontal data. "
            "Here 2g=<H*lambda^3,[Y]>/2. The substitution by effective horizontal arguments "
            "on the V122 commuting flat deck cover preserves this sign-twist identity."
        ),
        "independent_representation_check": (
            "Put v=lambda-1, x=rho-1, y=sigma-1, z=L-1. All products of four line "
            "differences have zero eta by the V124 common spin filling of four lines. "
            "Real sign line differences have zero pure eta, including v*y. The V122 "
            "two-line relations with lambda as the parity line give xi(v*x^2)=xi(v*z^2)=0 "
            "and 2xi(v*x)=0. The remaining cubic terms v*x*z, v*y*z and v*x*y have order "
            "dividing two by their differential cup with the flat sign. Their coefficients "
            "are k*r, k*p, r*p. The direct spectra have even sums for these and for r in "
            "both H267 and each active packet sum. Only the coefficient sum(k) of v*z remains."
        ),
        "lens_witness": (
            "Use the spin structure induced from the disk of Euler number two for RP3, "
            "unit L flux on S2, and nontrivial lambda on RP3. A projected line of lens "
            "weight q and determinant charge k gives k*((q+1)^2-q^2)/4 modulo one. "
            "All four choices of the order-two values of rho and sigma yield the same "
            "bulk result. A primitive lambda and unit L flux give g=1/4."
        ),
        "scope": (
            "The absolute formula concerns the H267 factor on the given flat product "
            "atlas and its projected operators. A common horizontal sign applies when "
            "the lifted comparison tensors those spinors by lambda. Changing their base "
            "spin structure and changing a geometric half-normal lift with separately "
            "fixed tangent and R data are distinct operations. The localized variation "
            "column applies if the localized tangent modules are also twisted. Other "
            "matter, relative regulator choices and arbitrary-atlas gluing require their "
            "own spin transport data."
        ),
        "references": ["https://arxiv.org/abs/hep-th/9405012", "https://arxiv.org/abs/2311.18023"],
    }
