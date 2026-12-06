"""Check the charge-two Higgs reference and both independent H267 connection tests."""

from fractions import Fraction
import json
from pathlib import Path
import unittest

import v125_bulk_spin_character as spin
import v125_higgs_bulk_phase as higgs


class HiggsPhaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        v122 = json.loads((root / "SUSY_V122_MARKED_PARITY_ETA_AUDIT.json").read_text(encoding="utf-8"))
        v123 = json.loads((root / "SUSY_V123_CONDITIONAL_WALL_COMPLETION_AUDIT.json").read_text(encoding="utf-8"))
        bulk = spin.build_bulk_spin_character(v122, v123)
        result = higgs.build_higgs_bulk_phase(bulk, v122)
        cls.rows = [result["four_sectors"][k] for k in sorted(result["four_sectors"])]
        cls.input = v122["projected_H267_spectra"]["spatial_sectors"]

    def test_parallel_reference_spectra(self):
        self.assertEqual([r["real_lines_at_sign_flat_reference"] for r in self.rows], [9, 2, 2, 3])
        self.assertEqual([r["conjugate_pairs_at_sign_flat_reference"] for r in self.rows], [1, 0, 0, 1])
        self.assertEqual([r["parallel_B0_H267_exponent_mod_one"] for r in self.rows], ["0"]*4)
        unpaired = [{"L2_exponent": 1, "rho_exponent_mod4": 1, "sigma_exponent": 1, "multiplicity": 1}]
        with self.assertRaisesRegex(ValueError, "unpaired complex character"):
            higgs.sign_reduced_multiplicities(unpaired)

    def test_round_s5_connection_and_orientation(self):
        saved = [r["S5_contact_exponent_at_half_mod_one"] for r in self.rows]
        self.assertEqual(saved, ["1/4", "0", "0", "5/6"])
        for row, sector in zip(self.rows, self.input, strict=True):
            # Extend each coefficient connection radially by A=t*r²*theta on the unit
            # ball. The normalized integral of (dA)^3 is 6*t^3*integral_0^1 r^5=t^3.
            weights = [(f["L2_exponent"], f["multiplicity"]) for f in sector["H267_modes"]]
            for t in (Fraction(1, 2), Fraction(-2, 3), Fraction(3, 7)):
                direct = sum(n*(k*t)**3/6 for k, n in weights)
                self.assertEqual(direct, Fraction(row["coefficient_of_gamma_dgamma_squared"])*t**3)
        self.assertEqual(higgs.higgs_transgression(18, 108, Fraction(-1, 8), 0), Fraction(3, 4))

    def test_flat_circle_holonomy_with_nonparallel_Higgs(self):
        self.assertEqual([r["S1_K3_flat_exponent_at_eighth_mod_one"] for r in self.rows],
                         ["1/2", "0", "0", "1/2"])
        for row, sector in zip(self.rows, self.input, strict=True):
            # The complex K3 Dirac index is two. Circle holonomy t acting on the charge-k
            # summand changes eta by k*t in the chosen APS convention.
            t = Fraction(1, 8)
            direct = sum(2*t*w["L2_exponent"]*w["multiplicity"] for w in sector["H267_modes"])
            self.assertEqual(direct % 1, Fraction(row["S1_K3_flat_exponent_at_eighth_mod_one"]))
            self.assertEqual((Fraction(row["coefficient_of_gamma_p1"])*(-48)*(t+Fraction(1, 2))) % 1,
                             direct % 1)


if __name__ == "__main__":
    unittest.main()
