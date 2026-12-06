"""Independent orbit, cup and coarse-pullback tests for the square torus."""

from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import unittest

from v131_origin_thom import (
    build_origin_thom, effective_c4_restriction_products, fixed_section_classes,
    sum_divisors,
)


class OriginThomTests(unittest.TestCase):
    def test_affine_stabilizer_characters(self):
        # Lift J^s fixing the chosen representative by its unique translation.
        half = Fraction(1, 2)
        for point, stabilizing_power, expected_sign in (
                ((0, 0), 1, 0), ((half, half), 1, 1), ((half, 0), 2, 1)):
            x, y = point
            for _ in range(stabilizing_power):
                x, y = -y, x
            vx, vy = point[0]-x, point[1]-y
            self.assertEqual((vx % 1, vy % 1), (0, 0))
            self.assertEqual((vx+vy) % 2, expected_sign)

    def test_divisor_relations_for_cyclic_deck_pullbacks(self):
        for order in (4, 8, 12, 16, 24, 32):
            classes = fixed_section_classes(order)
            self.assertEqual(sum_divisors(classes, {"E1":2,"E2":-1},order), classes["d"])
            self.assertEqual(sum_divisors(classes, {"E0":1,"E1":1,"E2":-1},order), classes["N"])
            self.assertEqual(sum_divisors(classes, {"E1":1,"E0":-1,"N":1},order), classes["d"])
            for key, degree in (("E0",4), ("E1",4), ("E2",2)):
                self.assertEqual(sum_divisors(classes, {key:degree},order), (4,0,0))
        with self.assertRaises(ValueError):
            fixed_section_classes(6)

    def test_independent_c4_cup_and_c8_lift(self):
        cups = effective_c4_restriction_products()
        self.assertEqual(cups["d_square"], [0,0,1])
        self.assertEqual(cups["N_E2"], cups["d_square"])
        for row, n in enumerate((4,4,2)):
            rhs = 2*cups["N_E0"][row] + cups["N_d"][row] - 2*cups["N_square"][row]
            self.assertEqual(rhs % n, cups["d_square"][row])
        # The C8 pullback of the difference is Nd - 2N².
        # On cyclic probes M has order dividing 8, D has order dividing 2.
        for n in range(2,33):
            m_values = [m for m in range(n) if 8*m % n == 0]
            d_values = [d for d in range(n) if 2*d % n == 0]
            for m, d in product(m_values,d_values):
                self.assertEqual(((2*m)*d-2*(2*m)**2) % n, 0)

    def test_unit_flux_residual_and_coarse_image(self):
        root = Path(__file__).resolve().parent
        parent = json.loads((root/"SUSY_V130_LENS_TENSOR_AND_ATLAS_AUDIT.json").read_text(encoding="utf-8"))
        bits = build_origin_thom(parent)
        self.assertEqual(bits["smooth_degree_four_PD_d_square"], [4,0])
        classes = fixed_section_classes(8)
        for n in range(-4,5):
            fibre = sum_divisors(classes, {"E1":2*n, "E2":-n},8)
            self.assertEqual(fibre, (0,0,n % 2))
        self.assertEqual(set(map(tuple,bits["coarse_divisor_pullbacks_lens"].values())), {(4,0,0)})


if __name__ == "__main__":
    unittest.main()
