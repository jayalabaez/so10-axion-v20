"""Independent checks of the true determinant-cover charge and its cubic obstruction."""

import copy
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import unittest

import sympy as sp

import v129_determinant_root_charge as charge


class DeterminantRootChargeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        cls.v123 = json.loads((root / "SUSY_V123_CONDITIONAL_WALL_COMPLETION_AUDIT.json").read_text(encoding="utf-8"))
        cls.v127 = json.loads((root / "SUSY_V127_TENSOR_AND_WALL_MASS_AUDIT.json").read_text(encoding="utf-8"))
        cls.report = charge.build_determinant_root_charge(cls.v123, cls.v127)

    def test_untouched_charges_neutral_and_pair_anomaly_continuous(self):
        j = sp.symbols("j", integer=True)
        for item in self.v127["tagged_wall_pair"]["pairs"].values():
            tagged = item["weights_k_r_p"]
            a, b = (2*row[0] for row in tagged)
            self.assertFalse(charge.tagged_root_retune(tagged, 0)["root_kernel_acts_nontrivially"])
            delta = sp.expand(((a+j)**3+(b-j)**3-a**3-b**3)/6)
            self.assertEqual(sp.expand(delta-2*j*(j+a-b)), 0)
            for shift in range(-15, 16):
                data = charge.tagged_root_retune(tagged, shift)
                self.assertEqual(data["induced_cubic_level_in_r"], int(delta.subs(j, shift)))
                self.assertEqual(data["old_and_new_finite_coordinates"], [[0, 0, 4, 0, 0, 0]]*2)
                expected_period = Fraction(1, 4) if shift % 2 else Fraction(0)
                self.assertEqual(Fraction(data["induced_CP3_period_in_unit_h_mod_one"]), expected_period)

    def test_mod_eight_covers_arbitrary_spectators_and_both_solutions(self):
        for odd, even1, even2 in product(range(1, 8, 2), range(0, 8, 2), range(0, 8, 2)):
            self.assertEqual((odd**3 + (4-odd)**3 + even1**3 - even2**3) % 8, 4)
        for choice in self.report["sector_choices"]:
            self.assertEqual([row["cubic_residue_mod8"] for _, row in sorted(choice["sectors"].items())],
                             [0, 4, 4, 0])
        z11 = self.report["actual_packets"]["z11"]
        self.assertEqual(z11["actual_cover_moments"], [16, 400])
        pair = z11["tagged_pair_at_j_one"]
        self.assertEqual(pair["new_cover_weights"], [-1, 5])
        self.assertEqual(pair["required_inverse_level_in_r"], 14)
        self.assertEqual(pair["physical_determinant_weights"], ["-1/2", "5/2"])

    def test_even_level_flat_root_shift_and_cubic_nondescent(self):
        r, m = sp.symbols("r m")
        for point in self.report["actual_packets"].values():
            level = point["tagged_pair_at_j_one"]["required_inverse_level_in_r"]
            terms = sp.Poly(level*((r+m)**3-r**3), r, m)
            self.assertTrue(all(powers[1] >= 1 and coefficient % 2 == 0
                                for powers, coefficient in terms.terms()))
            self.assertEqual(Fraction(level, 8) % 1, Fraction(3, 4))

    def test_reindex_transport_all_lift_changes_and_compositions(self):
        bits = list(product(range(2), repeat=2))
        # Delta functions span all possible determinant amplitude assignments.
        for selected, k, lam in product(bits, repeat=3):
            function = {r: int(r == selected) for r in bits}
            base = charge.lens_wall_sum(function, (0, 0), k)
            phase = (-1)**((lam[1]*k[0] + lam[0]*k[1]) % 2)
            self.assertEqual(charge.lens_wall_sum(function, lam, k), phase*base)
            for mu in bits:
                composed = (mu[0] ^ lam[0], mu[1] ^ lam[1])
                other_phase = (-1)**((mu[1]*k[0]+mu[0]*k[1]) % 2)
                self.assertEqual(charge.lens_wall_sum(function, composed, k), phase*other_phase*base)

    def test_literal_primitive_and_positive_fock_projection(self):
        example = self.report["spatial_Gauss_test"]["finite_Fock_illustration"]
        weights = [[Fraction(x) for x in row] for row in example["oscillator_weights_in_two_spatial_sectors"]]
        even = sum(1+x*y for x, y in weights)
        odd = sum(x+y for x, y in weights)
        self.assertEqual(Fraction(example["zero_comparison"]), even)
        self.assertEqual(Fraction(example["spatial_comparison_with_literal_inflow"]), odd)
        self.assertEqual(even-odd, sum((1-x)*(1-y) for x, y in weights))
        # The temporal comparison alone has cube zero since it comes from S¹.
        f = {(s, t): 1+3*s+t for s, t in product(range(2), repeat=2)}
        self.assertEqual(charge.lens_wall_sum(f, (0, 1), literal_primitive=True),
                         charge.lens_wall_sum(f, (0, 0)))

    def test_input_drift(self):
        v123 = copy.deepcopy(self.v123)
        v123["conditional_wall_packets"]["packet_data"]["z11"]["left_Weyl_weights_k_r_p"][0][0] += 2
        with self.assertRaisesRegex(ValueError, "disagree"):
            charge.build_determinant_root_charge(v123, self.v127)


if __name__ == "__main__":
    unittest.main()
