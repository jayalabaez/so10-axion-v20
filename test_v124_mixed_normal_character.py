"""Independent pullbacks and APS probes for the two-line finite character."""

from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import unittest

import v122_split_flat_character as determinant
import v124_mixed_normal_character as normal


class MixedNormalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).with_name("SUSY_V123_CONDITIONAL_WALL_COMPLETION_AUDIT.json")
        cls.report = normal.build_mixed_normal_character(json.loads(path.read_text(encoding="utf-8")))

    def test_v123_actual_geometric_packets(self):
        self.assertEqual(self.report["line_generated_character_group_order"], 2**20)
        self.assertEqual(self.report["physical_packets"]["z11"]["weights_k_nu_r_p"],
                         [[-1, 8, 1, 1], [2, -4, 0, 1], [2, -4, 0, 1], [2, -4, 0, 1], [3, -8, 3, 1]])
        for row in self.report["physical_packets"].values():
            self.assertEqual(row["normal_and_cross_coordinates"], [0]*6)

    def test_antidiagonal_and_power_pullbacks(self):
        # Set M=L^d and compare with the one-line reduction at the total charge.
        for k, nu, r, p, d in product((-4, -1, 0, 3), (-3, 1, 4), range(4), range(2), range(-3, 4)):
            a, m, U, V, W, Q, Um, Vm, Wm, Qm, cross_r, _ = normal.line_coordinates(k, nu, r, p)
            collapse = (a, m, U+d*Um, V+d*(d-1)//2*Um+d*d*Vm+d*cross_r, W+d*Wm, Q+d*Qm)
            self.assertEqual(determinant.reduced(collapse),
                             determinant.reduced(determinant.line_coordinates(k+d*nu, r, p)))

    def test_independent_flux_detectors_are_required(self):
        # Form (rho or sigma - 1)(L-1)(M-1) by signed differences.
        for r, p, basis_index, phase in ((1, 0, 10, Fraction(1, 4)), (0, 1, 11, Fraction(1, 2))):
            lines = [(k, nu, r, p, (-1)**(k+nu)) for k, nu in product(range(2), repeat=2)]
            expected = [0]*len(normal.BASIS)
            expected[basis_index] = 1
            self.assertEqual(normal.spectrum_coordinates(lines), tuple(expected))
            # Twisted spin Dirac index on S2 x S2 is k*nu for the two unit classes.
            probe = sum(count*k*nu*(Fraction(r, 4)+Fraction(p, 2))
                        for k, nu, r, p, count in lines)
            self.assertEqual(probe, phase)

    def test_packet_c8_disk_all_flat_holonomies(self):
        # Common C8 generator on the V123 spin disk boundary. Summing the one-line
        # index here avoids reusing the character reduction and includes torsion L.
        def disk(power):
            return Fraction(power**3-16*power, 24)

        for packet in self.report["physical_packets"].values():
            rows = packet["weights_k_nu_r_p"]
            for l, m, rhol, sigl in product(range(8), range(8), (0, 2, 4, 6), (0, 4)):
                total = 0
                for k, nu, r, p in rows:
                    base, shift, tag = k*l, nu*m, r*rhol+p*sigl
                    total += disk(base+shift+tag)-disk(base+shift)-disk(base+tag)+disk(base)
                self.assertEqual(total % 1, 0)


if __name__ == "__main__":
    unittest.main()
