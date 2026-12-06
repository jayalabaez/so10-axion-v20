"""Test unbroken central gauge signs on both the wall and its compact bulk partners."""

from itertools import product
from pathlib import Path

from susy_v90_external_c8_quotient_daifreed_rees_equivariance_audit import load_bound
from v122_split_flat_character import reduce_split_flat_character


ROOT = Path(__file__).resolve().parent
PARENT_CORES = {
    102: "3d3f664328d8e92b069ff75f2f9599287e65703fa37c565e998351e07ea6e79e",
    114: "7d0d02963c11e0d4d30849df657388c418884b2e4034450576fec3dae4c0432d",
    116: "ccd590e0072b2cd9822306f14803bed6bfd047e4ecabdcab3d458fa0fed05a68",
    118: "678c48521b029869dd7b9038ae215538fbabf16c84caf8908691041251dc0542",
    122: "165cee3d66789cc9d2cf608474c4dcc334072f6b9a3fc09da719b69c2d536bc9",
    123: "be0cff89f74c3c2d8d103578f15bbd8c6791b93fd0e111a398b64364b4684cf4",
    125: "986d5f9096bcafd8c4368c606217ec97871e7450b6f579bb2cf38b73737bacc0",
}
SECTORS = ("A0_T0", "A0_T1", "A1_T0", "A1_T1")


def gauge_involution(v116, v118):
    group = v118["all_background_ordinary_smooth_index_response"]["connected_gauge_group"]
    if "Its square is L2(det(E_w+E_c))^-1" not in group:
        raise ValueError("the Spin-c determinant relation changed")
    vacuum = v116["rigid_vortex_numerical_witness"]
    charges = vacuum["charge_matrix"]
    if charges != [[4, 0], [-4, 0], [2, 0], [3, 1], [-3, -1]]:
        raise ValueError("the five reduced determinant/X charges changed")
    signs = [(-1)**((k+x) % 2) for k, x in charges]
    return {
        "group": "U(2)_w x U(3)_c x U(1)_K, with L=K² det(E_w)det(E_c)",
        "E": "(I_2,-I_3,1)",
        "L_value": -1, "det_color_value": -1, "order": 2,
        "vacuum_signs": dict(zip(vacuum["field_order"], signs, strict=True)),
        "vacuum_character_argument": (
            "The rank-five vector determinant is odd at this element. The SU5 singlets of "
            "X charge +/-10 carry the determinant or inverse determinant in the vector "
            "polarization (each complex vector plane has X charge +/-2). Either polarization "
            "has determinant -1 on the three color planes. On the V116 VEV slice this "
            "gives the two signs (-1,-1) on the external determinant and X determinant. "
            "Their combined action fixes the two X VEVs, both Phi VEVs and B0. The "
            "supercharge is gauge neutral. A gauge involution is different from an "
            "identification of two distinct flat background connections."
        ),
    }


def selected_lines(weights, e, b, c):
    """Apply a genuine uniform sign E^e (D_R^2)^b P^c on determinant singlets."""
    return [row for row in weights if (e*row[0] + b*row[1] + c*row[2]) % 2]


def first_chern_sum(rows):
    return sum(k*copies for k, _, _, copies in rows)


def neutral_operator(packet, registry, bulk):
    z11 = packet["packet_data"]["z11"]["left_Weyl_weights_k_r_p"]
    x = next(row for row in z11 if row[:2] == [-1, 1])
    c = next(row for row in z11 if row[:2] == [2, 0])
    fields = {"x": list(x)+[1, 1], "c": list(c)+[1, 0]}
    for name in ("A0", "B0"):
        scalar = registry[name]
        field = bulk[name]
        if (field["gauge_bundle_without_external_line"] != "1" or scalar["U1_X"] != 0
                or field["external_charge"] != scalar["U1_8"] or scalar["U1_8"] % 2):
            raise ValueError("the smooth scalar spectator ceased to be a determinant singlet")
        # P=Rtilde² k_external⁴ f, for scalars f=+1. D_R fixes theta.
        fields[name] = [scalar["U1_8"]//2, field["D_R_Weyl_charge_mod4_signed"] % 4,
                        (scalar["Z4R"]+scalar["U1_8"]) % 2, scalar["Z4R"], 0]
    totals = [sum(row[j] for row in fields.values()) for j in range(5)]
    charges = [totals[0], totals[1] % 4, totals[2] % 2, totals[3] % 4, totals[4] % 2]
    if charges != [0, 0, 0, 0, 1]:
        raise ValueError("the local symmetry detector changed")
    return {
        "local_composite_at_active_z11": "x c A0 B0",
        "coordinates": ["L weight", "D_R mod4", "P mod2", "scalar Rtilde mod4", "selected tagged sign mod2"],
        "field_coordinates": fields, "total_coordinates": charges,
        "meaning": (
            "The two active scalar line multiplets and the smooth singlet modes can be "
            "multiplied at z11. All their gauge, D_R, P and reduced Rtilde characters "
            "cancel. This operator is odd under the selective tagged-pair sign. Ordinary "
            "projection by the displayed gauge and finite symmetries permits a charged "
            "operator for that selective sign. A0 has a written mass; this is a test "
            "of the displayed local field algebra, with no claim of a massless particle "
            "or a nonzero VEV. For the different PE action, c B0† has zero connected "
            "gauge and D_R charge but is P-odd. Gauging P would change which such "
            "operators are admissible."
        ),
    }


def build_higgsed_gauge_sign():
    ancestors = {n: load_bound(next(ROOT.glob(f"SUSY_V{n}_*.json")), core) for n, core in PARENT_CORES.items()}
    gauge = gauge_involution(ancestors[116], ancestors[118])
    packet = ancestors[123]["conditional_wall_packets"]
    site_weights = {site: [tuple(row)+(1,) for row in details["left_Weyl_weights_k_r_p"]]
                    for site, details in packet["packet_data"].items()}
    site_selected = {site: selected_lines(rows, 1, 0, 1) for site, rows in site_weights.items()}
    if site_selected != {"z00": [], "z10": [], "z11": [(2, 0, 1, 1)]*3}:
        raise ValueError("the vacuum gauge-times-parity sign no longer selects the z11 triplet")
    bulk, wall, sectors = {}, {}, {}
    for row in ancestors[122]["projected_H267_spectra"]["spatial_sectors"]:
        label = f"A{row['alpha']}_T{row['tau']}"
        bulk[label] = [(w["L2_exponent"], w["rho_exponent_mod4"], w["sigma_exponent"], w["multiplicity"])
                       for w in row["H267_modes"]]
        sector = packet["four_quotient_sectors"][label]
        wall[label] = [w for site in sector["active_quotient_packets"] for w in site_weights[site]]
        full = bulk[label] + wall[label]
        if ([sum(m*k**j for k, _, _, m in full) for j in (1, 3)] != [18, 108]
                or reduce_split_flat_character(full) != (0, 0, 4, 0, 2, 0)):
            raise ValueError("the full V123 determinant singlets no longer restore one reference")
        chosen = [selected_lines(part, 1, 0, 1) for part in (bulk[label], wall[label])]
        if any(k not in (-2, 2) or r != 0 or p != 1 for part in chosen for k, r, p, _ in part):
            raise ValueError("a selected global line has additional flat charges")
        kb, kw = map(first_chern_sum, chosen)
        sectors[label] = {"H267_selected_K": kb, "wall_selected_K": kw,
                          "H267_Hlambda3_bit": (kb//2) % 2, "wall_Hlambda3_bit": (kw//2) % 2,
                          "combined_Hlambda3_bit": ((kb+kw)//2) % 2}
    sign_tests = {}
    for e, b, c in product((0, 1), repeat=3):
        def probe(rows):
            return first_chern_sum(selected_lines(rows, e, b, c)) % 4
        sign_tests[f"{e}{b}{c}"] = {
            "wall_quarter_turns": [probe(wall[s]) for s in SECTORS],
            "H267_plus_wall_quarter_turns": [probe(bulk[s]+wall[s]) for s in SECTORS],
        }
    spectators = ancestors[114]["smooth_zero_mode_holonomy"]["charged_bulk_fields"]
    indices = ancestors[125]["round_product_benchmark"]["sphere_indices_on_unit_determinant_flux"]
    changed_indices = {}
    for name, field in spectators.items():
        if field["gauge_bundle_without_external_line"] not in ("E_w", "E_w^dual", "1"):
            raise ValueError("an additional gauge block must be evaluated on E")
        if (field["external_charge"]//2) % 2:
            changed_indices[name] = indices[name]
    pa = ancestors[114]["existing_wall_mass_cancellation"]["P_A_line"]
    if "L_2^3" not in pa["representation"]:
        raise ValueError("the A0 wall mass partner changed")
    changed_indices["P_A"] = 3
    registry = ancestors[102]["finite_VEV_stabilizer"]["written_action_and_full_VEV_stabilizer"]["bound_V90_operator_registry"]
    return {
        "ancestor_cores": dict((str(n), h) for n, h in PARENT_CORES.items()),
        "gauge_involution": gauge,
        "wall_PE": {
            "selected_lines_k_r_p_count": {site: list(map(list, rows)) for site, rows in site_selected.items()},
            "relative_closed_eta": (
                "For each selected k=+/-2, r=0, p=1 line, xi(L^k Sigma Lambda)-xi(L^k Sigma) "
                "equals one half the integral of H[(p+lambda)^3-p^3] mod one by the V122 "
                "order-four mixed eta coordinate. The cross terms H(p² lambda+p lambda²) "
                "are Sq¹(H p lambda). H lifts integrally and the closed spin manifold is "
                "oriented, so their integral vanishes. This gives H lambda³/2 even at "
                "nontrivial p and arbitrary independent D_R. Three z11 lines retain the sign."
            ),
        },
        "sector_order": list(SECTORS), "four_sectors": sectors,
        "uniform_signs_E_Dsquare_P": sign_tests,
        "uniform_substitution": (
            "Precompose L,rho,Sigma with Lambda^e,Lambda^b,Lambda^c respectively, retaining "
            "their original factors. V123 restores the same ordinary connected moments and "
            "six relative finite eta coordinates in every sector. This identity holds at "
            "both the original arguments and the shifted arguments on marked product "
            "backgrounds. Their ratio is therefore sector independent for every uniform "
            "choice in this subgroup. Of the displayed determinant-singlet sectors, the "
            "PE wall block alone gives the required sector-dependent sign."
        ),
        "V114_round_spectators": {
            "selected_indices": changed_indices, "exponent_in_quarter_turns": sum(changed_indices.values()) % 4,
            "scope": "Trivial spectator finite backgrounds on RP³ x S² with E_w=L+1, E_c=1³. The V125 nonsinglets and P_A have trivial physical P. Adjoint centralizer gauginos have zero first Chern number.",
        },
        "neutral_operator_test": neutral_operator(packet, registry, spectators),
    }
