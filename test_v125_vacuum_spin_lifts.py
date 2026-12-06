"""Regression checks for central twists of the marked vacuum frame."""

from copy import deepcopy
import json
from pathlib import Path
import unittest

import v125_vacuum_spin_lifts as audit


class VacuumSpinLiftTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def report(name):
            return json.loads((Path(__file__).parent/name).read_text(encoding="utf-8"))

        cls.v122 = report("SUSY_V122_MARKED_PARITY_ETA_AUDIT.json")
        cls.v123 = report("SUSY_V123_CONDITIONAL_WALL_COMPLETION_AUDIT.json")
        cls.v124 = report("SUSY_V124_NORMAL_HOLONOMY_AUDIT.json")
        cls.result = audit.build_vacuum_spin_lifts(cls.v122, cls.v123, cls.v124)

    def test_all_words_and_center_quotient(self):
        self.assertEqual(self.result["number_of_fixed_f_one_generator_choices_tested"], 32)
        self.assertEqual(self.result["vacuum_preserving_sign_lifts_inside_f_k_Rtilde"],
                         [{"f_k_R": [1, 0, 2], "quotient_word": "P*k^4"},
                          {"f_k_R": [1, 4, 2], "quotient_word": "P"}])
        # Independently subtract the two lifts and reduce by the actual kernel.
        f = audit.finite
        p = f.lift_element((1, 4, 2))
        pk4 = f.lift_element((1, 0, 2))
        self.assertEqual(f.quotient(f.torus_add(p, pk4)), f.quotient(f.torus_scale(f.KGEN, 4)))
        self.assertNotEqual(f.quotient(p), f.quotient(pk4))

    def test_actual_bulk_census_distinguishes_the_two_operations(self):
        self.assertEqual(self.result["actual_reconstruction"],
                         {"new_R_flavor_square_checks": 28, "H267_complex_halves": 267,
                          "P_odd_halves": 240, "P_even_halves": 27})

    def test_non_sign_horizontal_root_is_outside_this_classification(self):
        changed = deepcopy(self.v124)
        changed["marked_affine_normal"]["relative_horizontal_root_exponents_mod8"].append(1)
        with self.assertRaisesRegex(RuntimeError, "comparison-root category"):
            audit.build_vacuum_spin_lifts(self.v122, self.v123, changed)


if __name__ == "__main__":
    unittest.main()
