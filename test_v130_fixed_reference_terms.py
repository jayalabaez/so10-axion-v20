"""Marked normal torsion tests with independent integral and flat witnesses."""

from fractions import Fraction
import json
from pathlib import Path
import unittest

import v130_fixed_reference_terms as ref


class FixedSectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        here = Path(__file__).resolve().parent
        cls.parents = [json.loads(next(here.glob(f"SUSY_V{version}_*.json")).read_text(encoding="utf-8"))
                       for version in (129, 116)]
        cls.result = ref.build_fixed_reference_terms(*cls.parents)

    def test_normal_root_change_and_fourth_power(self):
        for n in (2, 4, 6, 8, 16, 24):
            for q in range(n):
                if 8*q % n:
                    continue
                for f in (-3, 0, 1, 2):
                    r, b = ref.lens_pairings(n, q, f)
                    shifted_r, shifted_b = ref.lens_pairings(n, q+n//2, f)
                    self.assertEqual((4*r) % 1, b)
                    self.assertEqual(shifted_b, b)
                    self.assertEqual((shifted_r-r) % 1, Fraction(n*f, 4) % 1)
        with self.assertRaises(ValueError):
            ref.lens_pairings(16, 1)

    def test_marked_section_parities(self):
        outcomes = self.result["site_levels_to_sector_turns_on_lens"]
        for assignment, turns in outcomes.items():
            a,b,c = (int(bit) for bit in assignment)
            expected = (0, (b+c) % 2, (a+b) % 2, (a+c) % 2)
            self.assertEqual(tuple(2*Fraction(t) for t in turns), expected)
        self.assertEqual(self.result["kernel_levels_on_lens"], ["000","111"])
        self.assertEqual(self.result["levels_reproducing_V129_retained_lens_option"], ["011","100"])
        self.assertEqual(self.result["distinct_sector_patterns_on_lens"], 4)

    def test_independent_generators(self):
        rows = self.result["ordinary_integral_cup_subgroup"]
        # Intersection form of S2 x S2 sends (1,1) to 2. Its quarter holonomy
        # around S1 yields A; x has trivial Bockstein on the circle.
        self.assertEqual(rows["A_B_turns_S1_times_two_S2"], ["1/2", "0"])
        # On L8 x S2 the sphere generator has square zero. Normal holonomy
        # maps to 2 in the Z8 linking form.
        self.assertEqual(rows["A_B_turns_L8_times_S2"], ["0", "1/2"])

    def test_relation_for_both_overall_linking_orientations(self):
        for sign in (1,-1):
            for even_brown in range(0,8,2):
                lens = (Fraction(sign,16) % 1, even_brown)
                rp = (Fraction(sign,4) % 1, 0)
                self.assertEqual(((4*lens[0])%1, (4*lens[1])%8), rp)
                generated = {((k*lens[0])%1, (k*lens[1]+delta)%8)
                             for k in range(16) for delta in (0,4)}
                self.assertEqual(len(generated), 32)
        ob = self.result["fourth_root_obstruction"]
        self.assertEqual(ob["candidate_c_m_squared_RP3_trivial_and_sign_root_turns"], ["0", "1/2"])
        self.assertFalse(ob["root_independent_fourth_root_of_B_on_spin_lifted_family"])

    def test_push_norms_and_same_action_boundary(self):
        norm = self.result["pushforward"]
        self.assertEqual(norm["coarse_pullback_turns_at_z00"], "0")
        self.assertFalse(norm["weighted_orbifold_WCS_identified"])
        self.assertFalse(self.result["derived_for_prescribed_six_dimensional_action"])


if __name__ == "__main__":
    unittest.main()
