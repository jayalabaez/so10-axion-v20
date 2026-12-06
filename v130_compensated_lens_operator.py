"""Absolute free spin-Dirac phase on the V129 compensated flat square family."""

from fractions import Fraction
from itertools import product
from math import comb

import susy_v90_multipath_g1_frontier_master_audit as v90_master
from v125_round_bulk_eta import charged_sphere_indices


def round_lens_xi(order, charge, spin_shift=0):
    """Real reduced eta on L(order;1), in V129's positive-linking orientation.

    For even order the first spin structure extends across the Euler-order disk.
    Its spherical fixed-point sum is sum_j (-1)^j cos(2 pi j q/order)
    / (4 order sin(pi j/order)^2), over the nonidentity elements.
    The other spin structure tensors by character order/2.
    """
    if order < 2 or order % 2 or spin_shift not in (0, 1):
        raise ValueError("an even-order round lens space and a spin bit are required")
    q = (charge + spin_shift * (order // 2)) % order
    distance = min(q, order-q)
    return -Fraction(order**2+2, 24*order) + Fraction(distance**2, 2*order)


def projected_blocks(v114, v122, v123, v125):
    kernel = v114["smooth_zero_mode_holonomy"]
    sphere = charged_sphere_indices(kernel)
    benchmark = v125["round_product_benchmark"]
    if (sphere != benchmark["sphere_indices_on_unit_determinant_flux"]
            or benchmark["parent_V114_core"] != v114["core_sha256"]
            or v123["parent_core_sha256"] != v122["core_sha256"]):
        raise ValueError("the benchmark is bound to a different compact spectrum")
    shifts = v122["marked_monodromic_cover_reduction"]["effective_horizontal_holonomies"]
    if [shifts["D_R"], shifts["P"]] != ["a+t", "p+alpha*r2(t)"]:
        raise ValueError("the compensated deck no longer has the assumed action")
    pa = v114["existing_wall_mass_cancellation"]["P_A_line"]
    if pa["representation"] != "L_2^3 tensor rho for the scalar and Weyl gauge/D_R factors.":
        raise ValueError("the localized mass partner changed")
    smooth = [(index, kernel["charged_bulk_fields"][name]["D_R_Weyl_charge_mod4_signed"], 0, 1)
              for name, index in sphere.items()]
    packets = v123["conditional_wall_packets"]
    sectors = {}
    for row in v122["projected_H267_spectra"]["spatial_sectors"]:
        alpha = row["alpha"]
        name = f"A{alpha}_T{row['tau']}"
        active = packets["four_quotient_sectors"][name]["active_quotient_packets"]
        sectors[name] = alpha, {
            "H267": [(mode["L2_exponent"], mode["rho_exponent_mod4"], mode["sigma_exponent"],
                      mode["multiplicity"]) for mode in row["H267_modes"]],
            "active_packets": [(*line, 1) for site in active
                               for line in packets["packet_data"][site]["left_Weyl_weights_k_r_p"]],
            "other_charged_smooth": smooth, "P_A": [(3, 1, 0, 1)],
        }
    return sectors


def block_xi(lines, alpha, deck, dr=0, parity=0, spin=0, lens_multiple=1):
    if lens_multiple < 1:
        raise ValueError("the C8 lens multiple must be positive")
    return sum((count*k*round_lens_xi(8*lens_multiple,
                lens_multiple*(2*r*(dr+deck)+4*p*(parity+alpha*deck)), spin)
                for k, r, p, count in lines), Fraction())


def historical_wall_subtotal(v114, displayed_index):
    v90 = v90_master.load_bound(v90_master.V90_ROUTE_PATH, v90_master.EXPECTED_CORES["v90_route"])
    v89 = v90_master.load_bound(v90_master.ROOT/"SUSY_V89_C8_LOCALIZED_BV_COMPACT_GLOBALIZATION_AUDIT.json",
                                v90["input_core_hashes"]["V89_route"])
    placement = v89["localized_z00_candidate"]["new_action_datum"]["placement"]
    if not placement.startswith("put three split local U5 families") or not placement.endswith("at z00"):
        raise ValueError("the original family placement changed")
    table = v90["charged_neutral_and_compensator_repair"]
    action = {row["field"]: row["U5_X_representation"] for row in table["continuous_charge_table"]}
    expected = {"F_i": "10_-1 + 5bar_3 + 1_-5", "D": "5_+2", "Dbar": "5bar_-2",
                "X": "1_+10", "Xbar": "1_-10", "S_8,S_B,S_X": "singlets"}
    if any(action[k] != rep for k, rep in expected.items()):
        raise ValueError("the local U5 charge representations changed")
    tags = v114["existing_wall_mass_cancellation"]["other_displayed_wall_D_R_characters"]
    if set(tags) != {"10","5bar","1","D","Dbar","X","Xbar","S8","SB","SX"} or any(tags.values()):
        raise ValueError("an additional historical wall field has R transport")
    local = v90["localized_isotropy_characters"]
    if not all(row["locally_invariant"] for row in local["phase_rows"]):
        raise ValueError("some indicated local component is projected out at trivial parity")
    charges = table["operator_charge_registry"]
    # The U5 vector W has degree one. The spinor is even exterior powers times
    # det(W)^(-1/2); the odd external charge combines with this half-integral twist.
    family = {}
    for name, power in (("1",0), ("10",2), ("5bar",4)):
        wedge_index = comb(4, power-1) if power else 0
        value = wedge_index + comb(5,power)*Fraction(charges[name]["U1_8"]-1,2)
        if value.denominator != 1:
            raise ValueError("a purported local spinor component does not descend")
        family[name] = int(value)
    other = {name: gauge_degree+Fraction(rank*charges[name]["U1_8"],2)
             for name, rank, gauge_degree in (("D",5,1), ("Dbar",5,-1), ("X",1,1),
                                               ("Xbar",1,-1), ("S8",1,0), ("SB",1,0), ("SX",1,0))}
    if any(v.denominator != 1 for v in other.values()):
        raise ValueError("a local vector or singlet has nonintegral degree")
    extra = 3*sum(family.values()) + sum(other.values())
    total = displayed_index+extra
    return {
        "source_cores": {"V89": v89["core_sha256"], "V90": v90["core_sha256"]},
        "unit_indices_per_family": family, "three_family_index": 3*sum(family.values()),
        "other_unit_indices": {k:int(v) for k,v in other.items()},
        "additional_index": int(extra), "conditional_total_index": int(total),
        "conditional_zero_deck_reduced_eta": str(total*round_lens_xi(8,0)),
        "conditional_L8_turns_mod_one": str(total*round_lens_xi(8,0) % 1),
        "interpretation": (
            "Use V89's three-family z00 placement, V90's corrected D,Dbar pair and trivial net "
            "geometric component isotropies, and V114's zero R tags for these ten field types. "
            "For W=Ew+Ec of degree one, the local spinor has grades 0,2,4 of W twisted by "
            "det(W)^(-1/2); a field of external charge q contributes its rank times q/2. "
            "The half twists occur only in their globally integral combination. A surviving "
            "zero-R row with only C2 transport has lens charge 0 or 4 and the real eta changes "
            "by an integer. The entry assumes all these local fields survive each spatial sector "
            "on the ordinary action. The full global local representation and its projection "
            "are additional data. For a neutral-tag addition of arbitrary index K the original "
            "pure-fermion unit phase condition is K=-28 modulo 32; cancellation of the linear "
            "index itself requires K=-28. A tensor or fixed-stratum term can change the phase."
        ),
    }


def build_compensated_lens_operator(v114, v122, v123, v125, v129):
    old = v129["combined_spin_refinement"]["normal_reference_lens8_times_sphere"]["sectors"]
    sectors = {}
    for name, (alpha, blocks) in projected_blocks(v114, v122, v123, v125).items():
        reference = {key: block_xi(lines, alpha, 0) for key, lines in blocks.items()}
        deck = {key: block_xi(lines, alpha, 1) for key, lines in blocks.items()}
        if ((deck["H267"]-reference["H267"]) % 1 != Fraction(old[name]["H267_turns"])
                or (deck["active_packets"]-reference["active_packets"]) % 1 !=
                sum(map(Fraction, old[name]["active_packet_turns_by_site"].values())) % 1):
            raise ValueError("the absolute spectrum fails the inherited relative lens probe")
        all_lines = [line for lines in blocks.values() for line in lines]
        index = sum(k*n for k, _, _, n in all_lines)
        second_moment = sum(k*n*r*r for k, r, _, n in all_lines)
        phases = {block_xi(all_lines, alpha, t, a, p, s) % 1
                  for t, a, p, s in product(range(4), range(4), range(2), range(2))}
        if phases != {Fraction(3, 8)} or index != 28 or second_moment % 4:
            raise ValueError("the compensated operator distinguishes a lens transport")
        sectors[name] = {
            "sphere_index_sum": index, "R_square_index_mod4": second_moment % 4,
            "zero_deck_reduced_eta_by_block": {k: str(v) for k, v in reference.items()},
            "primitive_deck_reduced_eta_by_block": {k: str(v) for k, v in deck.items()},
            "zero_deck_reduced_eta": str(sum(reference.values())),
            "primitive_deck_reduced_eta": str(sum(deck.values())),
            "primitive_minus_zero_turns_real": str(sum(deck.values())-sum(reference.values())),
            "all_64_transports_turns_mod_one": str(phases.pop()),
        }
    return {
        "round_lens8_reduced_eta_by_charge": [str(round_lens_xi(8, q)) for q in range(8)],
        "sectors": sectors,
        "conditional_historical_z00_wall": historical_wall_subtotal(
            v114, sectors["A0_T0"]["sphere_index_sum"]),
        "round_character": (
            "In the positive linking orientation, the real reduced Dirac eta for the bounding "
            "disk spin on round L(m;1) with even m is -(m^2+2)/(24m)+dist(q,mZ)^2/(2m). "
            "The spherical equivariant sum has weights (-1)^j cos(2 pi j q/m) csc^2(pi j/m) "
            "divided by 4m. The identity term vanishes and the flat twists have zero kernel "
            "by positive scalar curvature. Tensoring by character m/2 exchanges the spin structures."
        ),
        "massive_KK_and_sphere_reduction": (
            "On the isometric product cover the vertical Dirac operator Dv and its grading commute "
            "with all deck and orbifold transport (Dv anticommutes with its grading). At every "
            "positive |Dv| eigenvalue mu, Dv/mu identifies the two graded horizontal coefficient "
            "bundles, intertwining transport and the horizontal connection. Each horizontal "
            "eigenvalue d gives the block [[d,mu],[mu,-d]] with eigenvalues "
            "+/-sqrt(d^2+mu^2). The equivariant eta heat trace therefore cancels on all nonzero "
            "levels before continuation, at every positive radius. Rotation and fixed-point "
            "projection preserve this equality. Nonzero sphere modes likewise pair. The lens "
            "kernel vanishes so each sphere index multiplies the real reduced lens eta exactly."
        ),
        "transport_and_flux": (
            "The sphere bundles are E_w=F+1, E_c=1^3, L2=F, K=1, with deg F=1. "
            "The lens character is 2r(a+t)+4p_line(p+alpha*t) mod 8. We exhaust four deck powers, "
            "four D_R holonomies, two physical parity holonomies and both lens spin structures. "
            "The summed sphere index is 28. All lens charges are even, so modulo one the shift "
            "from the neutral bounding-spin value is (a+t)^2 times the summed k*r^2/4. "
            "Changing lens spin adds integers on these characters. Replacing F by a line of "
            "any integral degree n scales every sphere index and gives exponent 3n/8 modulo one."
        ),
        "all_round_lenses_with_primitive_C8_transport": (
            "On round L(8m;1) for every positive integer m, pull the deck and the horizontal "
            "characters back from C8. A fermion has charge q=2mR with R=r(a+t)+2p_line(p+alpha*t). "
            "The disk formula gives q^2/(16m)=m R^2/4 modulo one, whose weighted sum is zero. "
            "The other spin lift adds q/2+m to this quadratic exponent, an integer. "
            "Thus the common unit-flux exponent is -28((8m)^2+2)/(192m) modulo one. "
            "The primitive geometric plane has character 2m, so its self-linking is m/2. "
            "The V129 reference alternatives still differ at the two alpha=1 sectors for "
            "odd m and agree for even m, independently of this common fermion phase."
        ),
        "scope": (
            "This is the absolute round free complex-Dirac subtotal for the stated kernel, "
            "P_A and active V123 packets. The centralizer adjoint and Abelian singlet have "
            "zero sphere index. The unit-flux probe is off shell for a nowhere-zero L2^2 "
            "Higgs. The result leaves other localized fields, the interacting tensor/WCS "
            "and absolute fixed-stratum action, and general curved families unresolved. "
            "The common phase provides no choice of the two V129 reference normalizations."
        ),
        "spherical_character_source": (
            "https://www.math.uni-potsdam.de/fileadmin/user_upload/Prof-Geometrie/"
            "Dokumente/Publikationen/determinante.pdf"
        ),
    }
