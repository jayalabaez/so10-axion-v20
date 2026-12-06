"""Independent round lens-space checks for the V125 split free operator."""

from fractions import Fraction
import json
from pathlib import Path
import unittest

import v125_round_bulk_eta as round_eta


class RoundBulkEtaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        parents = ("V122_MARKED_PARITY_ETA", "V123_CONDITIONAL_WALL_COMPLETION",
                   "V124_NORMAL_HOLONOMY")
        inputs = [json.loads((root / f"SUSY_{name}_AUDIT.json").read_text(encoding="utf-8"))
                  for name in parents]
        cls.report = round_eta.build_round_bulk_eta(*inputs)
        cls.rows = cls.report["four_sector_absolute_free_operator_subtotals"]

    def sector_values(self, case, key):
        sectors = self.rows[case]["sectors"]
        return [sectors[k][key] for k in sorted(sectors)]

    def test_dirac_orientation_and_double_cover(self):
        no_sign = round_eta.round_product_xi(1, 0)
        sign = round_eta.round_product_xi(1, 1)
        self.assertEqual(sign-no_sign, Fraction(1, 4))
        self.assertEqual(sign+no_sign, 0)
        self.assertEqual(round_eta.round_product_xi(-3, 1), -3*sign)

    def test_source_gauge_indices_and_absolute_H267(self):
        self.assertEqual(self.report["sphere_indices_on_unit_determinant_flux"],
                         {"A0": -3, "B0": 2, "H_dC": 5, "H_dSigma": -1, "H_uA": 7, "H_uB": -3})
        self.assertEqual(self.sector_values("trivial", "H267_reduced_eta"),
                         ["-9/4", "0", "0", "1/4"])
        self.assertEqual(self.sector_values("uniform_smooth_spin", "H267_reduced_eta"),
                         ["9/4", "0", "0", "-1/4"])

    def test_ordinary_curvature_inverse_and_mass_partner(self):
        absolute = "smooth_plus_packet_and_inverse_mod_one"
        including_pa = "adding_covariant_PA_mod_one"
        for name, before, after in (("trivial", "7/8", "1/2"),
                                    ("uniform_smooth_spin", "1/8", "1/2"),
                                    ("matched_normal_and_R", "3/8", "3/4")):
            self.assertEqual(self.sector_values(name, absolute), [before]*4)
            self.assertEqual(self.sector_values(name, including_pa), [after]*4)
            row = self.rows[name]
            self.assertEqual(Fraction(row["V114_non_H267_contributions"]["A0"])
                             + Fraction(row["covariant_PA_reduced_eta"]), 0)

    def test_physical_parity_and_comparison_root_are_distinct_inputs(self):
        self.assertEqual(self.sector_values("physical_P_trivial_root", "adding_covariant_PA_mod_one"),
                         ["0"]*4)
        self.assertEqual(self.sector_values("physical_P_and_sign_root", "adding_covariant_PA_mod_one"),
                         ["0", "1/2", "1/2", "0"])


if __name__ == "__main__":
    unittest.main()
