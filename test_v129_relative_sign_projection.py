"""Independent tests of the marked, relative finite projection."""

from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import unittest

import v129_relative_sign_projection as projection


class RelativeProjectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = Path(__file__).resolve().parent
        def load(version):
            return json.loads(next(base.glob(f"SUSY_V{version}_*.json")).read_text(encoding="utf-8"))
        cls.result = projection.build_relative_sign_projection(load(128), load(127), load(126))

    def test_mass_preserving_pullback_has_a_cubic_congruence(self):
        for j in range(-17, 18):
            data = projection.root_charge_test(j)
            m1, m2 = data["root_weights"]
            self.assertEqual(m1+m2, 4)
            self.assertEqual(Fraction(data["original_unit_cubic_shift"]), Fraction(3*j*(j-8), 2))
            if j % 2:
                self.assertEqual((m1**3+m2**3) % 8, 4)
                self.assertEqual(Fraction(data["original_unit_cubic_shift"]).denominator, 2)

    def test_connected_sums_of_flux_lens_cycles(self):
        # The cup product is componentwise on the summands. b=lambda on just one
        # summand can give nonzero *individual* mixed terms before their sum cancels.
        for h, b, lam in product(product((0, 1), repeat=2), repeat=3):
            pair = lambda v: sum(a*c for a, c in zip(h, v, strict=True)) % 2
            mixed = pair([bb*ll for bb, ll in zip(b, lam, strict=True)])
            x = [bb ^ ll for bb, ll in zip(b, lam, strict=True)]
            for d in (0, 1):
                bits = projection.anomaly_bits(d, 1, pair(b), pair(lam), mixed, mixed)
                self.assertEqual(bits["selected_pair"], d*pair(x))
                self.assertEqual(bits["new_part_only"], d*pair(lam))
                self.assertEqual(bits["pair_only_total"], d*pair(b))
                self.assertEqual(bits["combined_total"], 0)
        with self.assertRaisesRegex(ValueError, "Sq1"):
            projection.anomaly_bits(1, 1, 0, 0, 1, 0)

    def test_relative_bordism_full_degree_four_basis(self):
        def monomials(total):
            return [(x, h, c) for x, h, c in product(range(1, total+1), range(total), range(total))
                    if x+2*h+2*c == total]
        targets = monomials(3) + monomials(2)
        squares = [projection.spin_square_two(*t) for t in targets]
        self.assertEqual(set.union(*squares), {(1, 2, 0), (1, 0, 2), (5, 0, 0), (4, 0, 0)})
        self.assertEqual(len(squares), 4)
        self.assertTrue(all(len(s) == 1 for s in squares))

    def test_external_lift_reindexing_with_unequal_complex_sections(self):
        values = {(0, 0): 17+2j, (1, 0): 0j, (0, 1): 1j, (1, 1): -3+7j}
        for lam in values:
            self.assertEqual(projection.finite_integral(values, lam), 7+5j)
        # Integrating an independent field changes the value even for a constant section.
        self.assertEqual(projection.finite_integral(dict.fromkeys(values, 1), (0, 0)), 2)
        fourwall = self.result["even_flux_four_wall"]
        self.assertTrue(all(coeffs == ["1/2"]*4 for coeffs in
                            fourwall["four_holonomy_coefficients_inside_connected_groupoid_sum"].values()))
        self.assertEqual(fourwall["V121_unchanged_root_weights"], [2, 2])

    def test_fixed_spatial_hilbert_projection(self):
        occupations = list(product(range(2), repeat=4))
        projected = [s for s in occupations if sum(s) % 2 == 0]
        self.assertEqual(len(projected), self.result["even_flux_four_wall"]
                         ["time_only_fixed_spatial_sector_zero_mode_even_states"])
        self.assertEqual((len(occupations)+sum((-1)**sum(s) for s in occupations))//2, len(projected))


if __name__ == "__main__":
    unittest.main()
