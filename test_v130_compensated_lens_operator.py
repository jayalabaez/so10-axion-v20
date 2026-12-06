"""Independent finite spherical-character and transport checks."""

import json
from fractions import Fraction
from pathlib import Path
import unittest

import sympy as sp

import v130_compensated_lens_operator as lens


class CompensatedLensOperatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = Path(__file__).resolve().parent
        parents = [json.loads(next(folder.glob(f"SUSY_V{n}_*.json")).read_text(encoding="utf-8"))
                   for n in (114, 122, 123, 125, 129)]
        cls.report = lens.build_compensated_lens_operator(*parents)
        cls.blocks = lens.projected_blocks(*parents[:4])

    def test_evaluate_spherical_fixed_point_sum_for_the_two_spin_lifts(self):
        for order in (2, 4, 8):
            for spin in (0, 1):
                for q in range(order):
                    exact = sum((-1)**((1-spin)*j)*sp.cos(2*sp.pi*j*q/order)
                                / sp.sin(sp.pi*j/order)**2 for j in range(1, order)) / (4*order)
                    self.assertEqual(sp.simplify(exact - lens.round_lens_xi(order, q, spin)), 0)

    def test_relative_disk_index_includes_odd_lens_characters(self):
        for order in (2, 4, 6, 8, 12):
            for q in range(-order, order+1):
                difference = lens.round_lens_xi(order, q)-lens.round_lens_xi(order, 0)
                self.assertEqual((difference-Fraction(q*q, 2*order)) % 1, 0)
        self.assertEqual(lens.round_lens_xi(2, 0), -Fraction(1, 8))
        self.assertEqual(lens.round_lens_xi(2, 1), Fraction(1, 8))

    def test_primitive_deck_real_sums_before_reduction(self):
        for name, row in self.report["sectors"].items():
            alpha = self.blocks[name][0]
            self.assertEqual(row["zero_deck_reduced_eta"], "-77/8")
            self.assertEqual(row["primitive_deck_reduced_eta"], ("-77/8", "35/8")[alpha])
            self.assertEqual(row["primitive_minus_zero_turns_real"], str(14*alpha))
            self.assertEqual(row["all_64_transports_turns_mod_one"], "3/8")

    def test_cancellation_by_charge_class_and_opposite_sphere_flux(self):
        for alpha, blocks in self.blocks.values():
            lines = [line for block in blocks.values() for line in block]
            odd_index = sum(k*m for k, r, _, m in lines if r % 2)
            self.assertEqual(odd_index % 4, 0)
            self.assertEqual(sum(k*m for k, _, _, m in lines), 28)
            for flux in (-2, 0, 3):
                variable_flux = [(flux*k, r, p, m) for k, r, p, m in lines]
                self.assertEqual(lens.block_xi(variable_flux, alpha, 3, 2, 1, 1) % 1,
                                 Fraction(3*flux, 8) % 1)

    def test_positive_KK_block_has_exact_spectral_symmetry(self):
        d, mu, x = sp.symbols("d mu x", real=True)
        block = sp.Matrix([[d, mu], [mu, -d]])
        self.assertEqual((x*sp.eye(2)-block).det(), x*x-d*d-mu*mu)

    def test_pulled_back_C8_characters_on_infinite_lens_series(self):
        for multiple in (2, 3, 5, 8):
            order = 8*multiple
            baseline = -Fraction(28*(order**2+2), 24*order)
            for alpha, blocks in self.blocks.values():
                lines = [line for block in blocks.values() for line in block]
                for spin in (0, 1):
                    self.assertEqual((lens.block_xi(lines, alpha, 1, 2, 1, spin, multiple)
                                      - baseline) % 1, 0)
            self.assertEqual(Fraction((2*multiple)**2, order) % 1, Fraction(multiple % 2, 2))

    def test_conditional_historical_wall_integral_indices(self):
        row = self.report["conditional_historical_z00_wall"]
        self.assertEqual(row["unit_indices_per_family"], {"1": -2, "10": -16, "5bar": -6})
        self.assertEqual(row["three_family_index"], 3*16*Fraction(-3,2))
        self.assertEqual(row["other_unit_indices"], {
            "D":16, "Dbar":-6, "X":4, "Xbar":-4, "S8":0, "SB":0, "SX":0})
        self.assertEqual(row["additional_index"], -62)
        self.assertEqual(row["conditional_total_index"], -34)
        self.assertEqual(row["conditional_L8_turns_mod_one"], "11/16")


if __name__ == "__main__":
    unittest.main()
