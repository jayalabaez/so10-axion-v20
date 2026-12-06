"""Spin Thom, finite lens phases and the divisor multiplicity on the B0 branch."""

from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import unittest

import v126_higgs_defect_eta as defect


class HiggsDefectEtaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        cls.v122 = json.loads((root / "SUSY_V122_MARKED_PARITY_ETA_AUDIT.json").read_text(encoding="utf-8"))
        v125 = json.loads((root / "SUSY_V125_BULK_PHASE_AND_WALL_DESCENT_AUDIT.json").read_text(encoding="utf-8"))
        cls.report = defect.build_higgs_defect_eta(v125, cls.v122)

    def test_RZ_coordinates_and_virtual_rank(self):
        packets = self.report["H267_spin_Thom_packets"]
        self.assertEqual([(row["signed_rank"], row["signed_squared_charge_sum"])
                          for _, row in sorted(packets.items())], [(9, 15), (0, 0), (0, 0), (-1, -1)])
        sign = self.report["comparison_sign"]
        self.assertEqual(sign["pushed_flat_coordinates"], [0, 0, 0, 0, 2, 0])
        self.assertEqual(sign["two_vortex_test"]["both_sheets_eta_relative_mod_one"], "1/2")
        self.assertEqual(sign["two_vortex_test"]["ordinary_mod_two_divisor_pairing"], 0)

    def test_dropping_finite_tag_breaks_exact_eta_factorization(self):
        packet = [(k, 0, p, n) for k, _, p, n in defect.DEFECT_PACKETS["A0_T0"]]
        source = self.v122["projected_H267_spectra"]["spatial_sectors"][0]["H267_modes"]
        source = [(w["L2_exponent"], w["rho_exponent_mod4"], w["sigma_exponent"], w["multiplicity"])
                  for w in source]
        self.assertNotEqual(defect.evaluate_eta_quotient(defect.spin_euler_times(packet)),
                            defect.evaluate_eta_quotient(source))

    def test_finite_packet_on_defect_from_product_dirac(self):
        # Y = L(n,1) x S², with flat part of L on the lens either unit or sign.
        # L² then pulls back from S². The 2m signed copies of the lens inherit
        # a spin shift by the flat part of L from the specified normal root.
        for sector in self.v122["projected_H267_spectra"]["spatial_sectors"]:
            name = f"A{sector['alpha']}_T{sector['tau']}"
            bulk = [(w["L2_exponent"], w["rho_exponent_mod4"], w["sigma_exponent"], w["multiplicity"])
                    for w in sector["H267_modes"]]
            for n, m in product((2, 4, 8), (-1, 0, 1, 2)):
                flat_order_four = [r for r in range(n) if 4*r % n == 0]
                for l, a, b in product((0, n//2), flat_order_four, (0, n//2)):
                    def shift(q, t):
                        return Fraction((q+t)**2 - q*q, 2*n)
                    five = sum(c*k*m*shift(k*l, r*a+p*b) for k, r, p, c in bulk)
                    three = sum(c*2*m*shift(k*l+l, r*a+p*b) for k, r, p, c in defect.DEFECT_PACKETS[name])
                    self.assertEqual(five % 1, three % 1)

    def test_spin_euler_comparison_sign_on_signed_vortices(self):
        for n in (2, 4, 6, 8):
            for m in range(-3, 4):
                # The sign on L(n,1) has twist q=n/2. Its relative eta q²/(2n)
                # on every simple positive sheet must register its orientation.
                eta = 2*m*Fraction(n, 8)
                # In H*(L(n,1); F2) the primitive class b has b² nonzero iff
                # the sign cannot lift to C4, namely n=2 mod 4.
                cup_phase = Fraction((m*(n//2)) % 2, 2)
                self.assertEqual(eta % 1, cup_phase)


if __name__ == "__main__":
    unittest.main()
