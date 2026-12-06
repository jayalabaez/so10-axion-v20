"""Checks of the raw compensated gauge lift and its integral source polynomials."""

import json
from pathlib import Path
import unittest

import sympy as sp
import v131_smooth_source as src


class SmoothSourceTests(unittest.TestCase):
    def test_universal_free_polynomial_before_torsion_reduction(self):
        f,u,d = sp.symbols("f u d")
        for n,a,epsilon in ((1,0,0),(-2,1,1),(0,2,0),(3,3,1)):
            planes = [n*f-2*a*u,-2*a*u]+[d-2*a*u]*3
            k = (1+6*a)*u+epsilon*d
            h = sum(planes)+2*k
            ell = (sum(line**2 for line in planes)-h**2).expand()/2
            polynomials = [ell,h*h,-2*ell-60*h*h,ell-18*h*h]
            expected = []
            for poly in polynomials:
                integers = sp.Poly(poly,f,u,d)
                self.assertTrue(all(x.is_Integer for x in integers.coeffs()))
                expected.append(src.reduced([int(integers.coeff_monomial(m)) for m in (f*u,f*d,u*d,d*d)]))
            actual = src.lens_sources(n,a,vacuum_translation=epsilon)
            self.assertEqual([actual["ell"],actual["h_squared"],*actual["Y"]], expected)

    def test_distinct_deck_choices_and_translation_lift(self):
        self.assertEqual(src.lens_sources(1,0)["Y"], [[4,0,0,0],[6,1,0,1]])
        self.assertEqual(src.lens_sources(1,0,deck_external=0)["Y"], [[0,0,0,0],[0,1,0,1]])
        for ext in range(8):
            for a in range(4):
                self.assertEqual(src.lens_sources(1,a,deck_external=ext),
                                 src.lens_sources(1,a,deck_external=ext,vacuum_translation=1))

    def test_restrictions_to_disjoint_sections(self):
        for flux in range(-4,5):
            for a in range(4):
                first,second = src.lens_sources(flux,a)["Y"]
                for deck, euler_difference in ((0,-2),(4,2)):
                    # d restricts to deck*u, and e11-e00 to the displayed Euler class.
                    restrict = lambda row: (row[0]+row[1]*deck) % 8
                    self.assertEqual(restrict(first), 2*flux*euler_difference % 8)
                    self.assertEqual(restrict(second), (1+2*a)*flux*euler_difference % 8)

    def test_bind_frozen_gauge_inputs(self):
        folder = Path(__file__).resolve().parent
        reports = [json.loads(next(folder.glob(f"SUSY_V{n}_*.json")).read_text(encoding="utf-8"))
                   for n in (113,115,116,119,130)]
        result = src.build_smooth_source(*reports)
        self.assertEqual(result["raw_primitive_unit_flux"]["ell"], [6,1,0,1])
        self.assertEqual(result["raw_primitive_unit_flux"]["h_squared"], [4,0,0,1])
        self.assertEqual(result["unit_flux_Y_by_horizontal_DR_weight"]["1"][1], [2,1,0,1])


if __name__ == "__main__":
    unittest.main()
