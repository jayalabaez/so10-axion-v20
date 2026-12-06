import json
from fractions import Fraction
from itertools import product
from pathlib import Path
import unittest

from v131_string_response import build_string_response, chiral_moments, circle_relative_eta, mixed_packet, origin_gauge_cups


class StringResponseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        files = ("SUSY_V83_CYCLIC_PARENT_WCS_INSTANTON_STRING_AUDIT.json",
                 "SUSY_V119_RETUNE_AND_RESPONSE_COMPATIBILITY_AUDIT.json",
                 "SUSY_V130_LENS_TENSOR_AND_ATLAS_AUDIT.json")
        cls.result = build_string_response(*(json.loads(Path(__file__).with_name(f).read_text(encoding="utf8")) for f in files))

    def test_instanton_charge_image_with_torsion(self):
        self.assertEqual(self.result["transverse_source_lambda_ell_h_squared"], [3,0,-96])
        self.assertEqual(self.result["pure_b_incidence"]["projected_current"], [0,4])
        for order in (2,4,8,12):
            for y1,y2 in product(range(order),repeat=2):
                solutions = [w for w in range(order) if (y1+2*w)%order == (y2-w)%order == 0]
                self.assertEqual(solutions, [y2] if (y1+2*y2)%order == 0 else [])

    def test_circle_index_holonomy_all_charges_and_spins(self):
        for level, charge, flux, spin in product(range(-2,9),range(8),(-3,0,1,2),(False,True)):
            m = Fraction(charge,8)
            self.assertEqual(circle_relative_eta(mixed_packet(level),m,flux,spin), (level*m*flux)%1)
        rows = self.result["marked_worldsheet_fermions"]["checks_on_class_four_cycle"]
        self.assertEqual([v["unit_flux_turns"] for v in rows.values()], ["0","0","1/2","1/2"])

    def test_ordinary_polarization_on_all_origin_signs(self):
        result = self.result["ordinary_string_inflow_at_origin"]
        self.assertEqual(result["linear_coefficients_lambda_ell_h_squared"], [1,4,24])
        ell_values = set()
        for signs in product(range(2), repeat=6):
            ell, h_square = origin_gauge_cups(signs[:5], signs[5])
            ell_values.add(ell)
            self.assertEqual(h_square, 0)
            self.assertEqual((4*ell + 24*h_square)%1, 0)
        self.assertEqual(ell_values, {0, Fraction(1,2)})

    def test_lens_lower_bound_on_one_opposite_chirality_pair(self):
        for q,r in product(range(8),repeat=2):
            if (q*q-r*r)%16 == 0:
                for a in range(-5,6):
                    for b in (a,-a):
                        self.assertEqual((q*a-r*b)%2, 0)
        for level in range(-8,9):
            self.assertEqual(chiral_moments(mixed_packet(level)),
                             {"rank":0,"M_square":0,"L_square":0,"mixed":level})

    def test_local_root_dependence_and_balanced_net(self):
        for k in range(8):
            rows = mixed_packet(k)
            self.assertEqual(circle_relative_eta(rows,Fraction(1,2)),Fraction(k%2,2))
            self.assertEqual(circle_relative_eta(rows,4*Fraction(1,8)),circle_relative_eta(rows,4*Fraction(5,8)))


if __name__ == "__main__":
    unittest.main()
