"""Independent spin-lens and disk probes for the projected H267 spin variation."""

from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import unittest

import v125_bulk_spin_character as bulk


class BulkSpinCharacterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        cls.v122 = json.loads((root / "SUSY_V122_MARKED_PARITY_ETA_AUDIT.json").read_text(encoding="utf-8"))
        v123 = json.loads((root / "SUSY_V123_CONDITIONAL_WALL_COMPLETION_AUDIT.json").read_text(encoding="utf-8"))
        cls.rows = bulk.build_bulk_spin_character(cls.v122, v123)["four_sectors"]

    def spectra(self):
        for sec in self.v122["projected_H267_spectra"]["spatial_sectors"]:
            name = f"A{sec['alpha']}_T{sec['tau']}"
            yield self.rows[name], [(w["L2_exponent"], w["rho_exponent_mod4"], w["sigma_exponent"],
                                     w["multiplicity"]) for w in sec["H267_modes"]]

    def test_absolute_H267_formula(self):
        rows = [self.rows[name] for name in sorted(self.rows)]
        self.assertEqual([r["APS_linear_and_cubic_moments"] for r in rows],
                         [[18, 108], [0, 0], [0, 0], [-2, -8]])
        self.assertEqual([r["absolute_finite_sign_coefficients_AHT_Hp3"] for r in rows],
                         [[1, 1], [0, 0], [0, 0], [0, 1]])
        self.assertEqual([r["bulk_spin_twist_mod4"] for r in rows], [2, 0, 0, 2])
        self.assertEqual([r["bulk_spin_twist_relative_to_A0_T0_mod4"] for r in rows], [0, 2, 2, 0])
        self.assertEqual([r["common_bulk_and_localized_spin_twist_mod4"] for r in rows], [2]*4)

    def test_lens_sign_twist_including_torsion_determinant_and_independent_tags(self):
        for row, spectrum in self.spectra():
            for order, flux in product((2, 4, 8), (-1, 0, 1, 2)):
                holonomies = [r for r in range(order) if 4*r % order == 0]
                for line, rho, parity in product(range(order), holonomies, (0, order//2)):
                    result = bulk.lens_twist(spectrum, order, flux, line, rho, parity)
                    g = bulk.lens_twist([(1, 0, 0, 1)], order, flux, line, 0, 0)
                    self.assertEqual(result, row["bulk_spin_twist_mod4"]*g % 1)

    def test_absolute_finite_character_on_spin_disk_with_torsion_lines(self):
        # Disk of Euler class 8b on S² x S² with b²=2. Its boundary has only
        # one cyclic holonomy axis, including torsion choices for the determinant.
        def index(q):
            return Fraction(q**3-16*q, 24)

        for row, spectrum in self.spectra():
            for l, a, p in product(range(8), (0, 2, 4, 6), (0, 4)):
                direct = sum(n*(index(k*l+r*a+b*p+4)-index(k*l+r*a+b*p))
                             for k, r, b, n in spectrum)
                g = index(l+4)-index(l)-index(4)
                self.assertEqual(direct % 1, row["bulk_spin_twist_mod4"]*g % 1)

    def test_noncohomological_tag_character_detected_by_representation_test(self):
        with self.assertRaisesRegex(ValueError, "Horizontal finite tags"):
            bulk.spin_response([(1, 1, 1, 1)])
        self.assertNotEqual(bulk.lens_twist([(1, 1, 0, 1)], 4, 1, 0, 0, 0),
                            bulk.lens_twist([(1, 1, 0, 1)], 4, 1, 0, 1, 0))


if __name__ == "__main__":
    unittest.main()
