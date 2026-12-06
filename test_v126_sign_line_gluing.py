"""Relative spin bordism and determinant-line clutching tests."""

from fractions import Fraction
import json
from pathlib import Path
import unittest

import v126_sign_line_gluing as gluing


class SignLineGluingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        cls.v124, v125 = (json.loads((root / name).read_text(encoding="utf-8")) for name in
                         ("SUSY_V124_NORMAL_HOLONOMY_AUDIT.json",
                          "SUSY_V125_BULK_PHASE_AND_WALL_DESCENT_AUDIT.json"))
        cls.report = gluing.build_sign_line_gluing(cls.v124, v125)

    def test_cartan_and_relative_differentials(self):
        self.assertEqual(gluing.sq2_sign_monomial(3, 1), [(5, 1), (3, 2)])
        self.assertEqual(gluing.sq2_sign_monomial(1, 0), [])
        data = self.report["relative_degree_four"]
        self.assertEqual(data["d2_into_3_1_from_integral_5_0"], [[1, 0, 0], [0, 0, 1]])
        self.assertEqual(data["d2_into_2_2_from_mod_two_4_1"], [[1, 0]])

    def test_actual_determinant_clutching(self):
        data = self.report["RP3_times_T2_clutching_test"]
        values = [data["four_sectors"][key] for key in sorted(data["four_sectors"])]
        self.assertEqual([r["ordinary_inverse_ratio_eta_mod_one"] for r in values],
                         ["0", "1/2", "1/2", "0"])
        self.assertEqual([r["combined_boundary_loop_holonomy"] for r in values], [1]*4)
        self.assertEqual(data["local_Dai_Freed_exponents"], {"z00": "1/2", "z11": "0", "z10": "1/2"})

    def test_multiple_and_reversed_windings(self):
        strata = self.v124["parity_tagged_inverse"]["physical_strata"]
        for point, data in strata.items():
            for winding in range(-4, 5):
                bare = gluing.clutching_eta(data["inverse_signed_lines_k_nu_count"], winding)
                cup = Fraction(winding*int(point != "z11"), 2)
                self.assertEqual((bare+cup) % 1, 0)

    def test_original_root_measure(self):
        self.assertEqual(self.report["V121_partition_on_V125_witness_for_two_representatives"],
                         [2, 2])

    def test_corner_characteristic_number(self):
        self.assertEqual(self.report["three_corner_bridge_test"]
                         ["pairing_for_trivial_and_primitive_circle_sign"], [0, 1])
        for degree in range(-4, 5):
            self.assertEqual(gluing.three_corner_number(1, degree), degree % 2)
            self.assertEqual(gluing.three_corner_number(0, degree), 0)

    def test_nowhere_zero_higgs_bridge_obstructions(self):
        data = self.report["nonvanishing_Higgs_bridge_test"]
        self.assertEqual(data["b_a_lambda_t"], [1, 0])
        self.assertEqual(data["b_t_lambda_a"], [0, 1])
        self.assertEqual(data["zero_lambda_at_either_reference"], [0, 0])
        self.assertEqual(gluing.higgs_sign_wall_numbers((0, 1), (0, 0)), [0, 0])
        # Any degree-one class on the product has fourth power zero.
        self.assertEqual(gluing.higgs_sign_wall_numbers((1, 1), (1, 1)), [0, 0])


if __name__ == "__main__":
    unittest.main()
