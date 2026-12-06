"""Independent holomorphic indices and half-integral normal period tests."""

from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import unittest

import sympy as sp

import v126_combined_spin_periods as periods


class CombinedSpinPeriodsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        inputs = [json.loads((root / name).read_text(encoding="utf-8"))
                  for name in ("SUSY_V123_CONDITIONAL_WALL_COMPLETION_AUDIT.json",
                                "SUSY_V124_NORMAL_HOLONOMY_AUDIT.json")]
        cls.report = periods.build_combined_spin_periods(*inputs)
        cls.rows = cls.report["classifications"]

    def test_independent_spin_c_holomorphic_index(self):
        # The canonical Spin-c determinant is K^-1=O(3,2). Shift by a
        # line to get the chosen Spin-c structure, then use the Euler
        # characteristic of O(i,j) on CP² x CP¹, including negative weights.
        a, b = periods.a, periods.b
        for m, n, r, s in product((-1, 2), (-1, 1), (-2, 1), (-1, 2)):
            determinant = (2*m+1)*a+2*n*b
            twist = r*a+s*b
            actual = periods.cp2_sphere_period(periods.index(periods.x/2+twist), determinant, 0)
            i, j = m-1+r, n-1+s
            self.assertEqual(actual, (i+1)*(i+2)*(j+1)//2)

    def test_minimal_quantized_stacks_and_joint_sum(self):
        order = ["z00", "z11", "z10", "A0_T0", "A0_T1", "A1_T0", "A1_T1", "formal_all_three"]
        for name, expected in (("V124_actual_inverse", [4, 2, 4, 1, 4, 4, 2, 1]),
                               ("bare_H267_inverse", [2, 1, 2, 1, 2, 2, 2, 2])):
            self.assertEqual([self.rows[name][k]["minimum_positive_stack"] for k in order], expected)
        self.assertEqual(self.rows["V124_actual_inverse"]["formal_all_three"]
                         ["scaled_integer_coefficients_A_Q_B_I"], [69, -68, -7, 5])

    def test_two_witnesses_on_actual_sector_sums(self):
        rows = self.rows["V124_actual_inverse"]
        keys = sorted(k for k in rows if k.startswith("A"))
        for case, expected in (("unit_external_flux", ["0", "3/4", "1/4", "0"]),
                               ("topologically_trivial_external_line", ["0", "1/2", "0", "1/2"])):
            self.assertEqual([rows[k]["CP2_times_S2_residues_mod_one"][case] for k in keys], expected)

    def test_residues_for_other_normal_and_gauge_classes(self):
        # These also exercise gauge flux along the non-spin factor.
        a, b = periods.a, periods.b
        for m, n, r, s in ((-1, 2, -2, 1), (1, 3, 1, -2), (5, -1, 2, 3)):
            normal, line = m*a+2*n*b, r*a+s*b
            E = 6*m*m*n
            Q = m*m*s+4*m*n*r
            for category, residues in (
                ("V124_actual_inverse", [Fraction(Q-E, 4), Fraction(E, 4), Fraction(-Q, 4)]),
                ("bare_H267_inverse", [Fraction(E, 4), Fraction(0), Fraction(Q, 2)]),
            ):
                for site, predicted in zip(("z00", "z11", "z10"), residues, strict=True):
                    polynomial = sp.sympify(self.rows[category][site]["density"])
                    value = periods.cp2_sphere_period(polynomial, normal, line)
                    self.assertEqual(value % 1, predicted % 1)


if __name__ == "__main__":
    unittest.main()
