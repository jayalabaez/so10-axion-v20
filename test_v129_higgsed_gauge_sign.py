"""Independent checks on the residual central element and spectator projection."""

from itertools import product
import unittest

from v129_higgsed_gauge_sign import SECTORS, build_higgsed_gauge_sign


class HiggsedGaugeSignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_higgsed_gauge_sign()

    def test_center_and_vacuum(self):
        # The chosen U(2),U(3),K center gives det(E_w E_c)=-1,
        # L=K^2 det(E_w E_c)=-1 and fixes every scalar VEV.
        det_e = (1**2)*(-1)**3
        self.assertEqual(det_e, self.report["gauge_involution"]["det_color_value"])
        self.assertEqual(det_e*(1**2), self.report["gauge_involution"]["L_value"])
        self.assertEqual(set(self.report["gauge_involution"]["vacuum_signs"].values()), {1})

    def test_alternate_wall_sign_cancelled_in_relative_bulk_plus_wall_test(self):
        sectors = self.report["four_sectors"]
        self.assertEqual([sectors[s]["wall_selected_K"] for s in SECTORS], [0, 6, 6, 0])
        self.assertEqual([sectors[s]["H267_selected_K"] for s in SECTORS], [6, 0, 0, -2])
        self.assertEqual([sectors[s]["combined_Hlambda3_bit"] for s in SECTORS], [1]*4)

    def test_all_uniform_order_two_substitutions_on_round_probe(self):
        for e, b, c in product((0, 1), repeat=3):
            row = self.report["uniform_signs_E_Dsquare_P"][f"{e}{b}{c}"]
            self.assertEqual(row["H267_plus_wall_quarter_turns"], [2*c]*4)
            self.assertEqual(row["wall_quarter_turns"], [0, 2*c, 2*c, 0])

    def test_connected_gauge_and_registered_finite_symmetries_allow_local_witness(self):
        data = self.report["neutral_operator_test"]
        self.assertEqual(data["field_coordinates"]["A0"], [-3, 3, 0, 2, 0])
        self.assertEqual(data["field_coordinates"]["B0"], [2, 0, 0, 0, 0])
        self.assertEqual(data["total_coordinates"], [0, 0, 0, 0, 1])
        rows = data["field_coordinates"]
        # The other proposed PE sign is an honest product of the P and E
        # operators, hence acts trivially on this neutral composite.
        self.assertEqual(sum((k+p) % 2 for k, _, p, _, _ in rows.values()) % 2, 0)
        # The local spectator c times B0† is E-even and P-odd.
        self.assertEqual(rows["c"][0]-rows["B0"][0], 0)
        self.assertEqual((rows["c"][2]-rows["B0"][2]) % 2, 1)

    def test_other_displayed_modes_and_the_covariantly_matched_mass(self):
        other = self.report["V114_round_spectators"]
        self.assertEqual(other["selected_indices"], {"H_uA": 7, "H_dC": 5, "A0": -3, "P_A": 3})
        self.assertEqual(other["exponent_in_quarter_turns"], 0)


if __name__ == "__main__":
    unittest.main()
