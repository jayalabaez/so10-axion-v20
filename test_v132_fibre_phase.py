from fractions import Fraction
import json
from pathlib import Path
import unittest

import sympy as sp

import v132_fibre_phase as phase
from v130_compensated_lens_operator import round_lens_xi


class FibrePhaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).with_name("SUSY_V131_MAGNETIC_SOURCE_AND_STRING_AUDIT.json")
        cls.report = phase.build_fibre_phase(json.loads(path.read_text(encoding="utf-8")))

    def test_effective_source_levels_and_independent_pontryagin_expansion(self):
        f,u,x,d = phase.f,phase.u,phase.x,phase.d
        for a in range(4):
            roots = [f+x-2*a*u,x-2*a*u]+[x-2*a*u+d]*3
            h = f+(2+2*a)*u+d
            # Divide only the integral formal cocharacter polynomial, before
            # reducing torsion or substituting finite stabilizer characters.
            hist = sp.expand(((2*u+x)**2+sum(r*r for r in roots)-37*h**2)/2)
            self.assertEqual(phase.reduce_four(hist),phase.source(a,False))
            self.assertEqual(phase.reduce_four(hist-sum(r*r for r in roots)),phase.source(a,True))
            self.assertEqual(phase.coefficients(phase.source(a,True)),[6,3,2*(1+a)%4,2,1,0,1,0])

    def test_finite_eta_matches_combined_class_for_every_power_and_both_spins(self):
        for name, table in self.report["fixed_points"].items():
            for row in table.values():
                pos,neg = row["opposite_chirality_weights"]
                for double in (1,2):
                    order = double*row["order"]
                    for spin in (0,1):
                        for power in range(order):
                            signed = sum(round_lens_xi(order,double*power*q,spin) for q in pos)
                            signed -= sum(round_lens_xi(order,double*power*q,spin) for q in neg)
                            expected = Fraction(row["fibre_Q_dot_Y"]*(double*power)**2,order)
                            self.assertEqual(signed % 1, expected % 1, name)

    def test_effective_tests_separate_sign_choices_despite_the_double_cover(self):
        tables = self.report["fixed_points"]
        sites = ["z00","z11","z10_z01"]
        for key,ordinary,cover in (
            ("historical_minus_b",["1/4","3/4","1/2"],["1/2","1/2","0"]),
            ("aligned_plus_b",["1/2","0","1/2"],["0","0","0"]),
        ):
            self.assertEqual([tables[key][s]["relative_lens_turns"] for s in sites],ordinary)
            self.assertEqual([tables[key][s]["spin_double_relative_lens_turns"] for s in sites],cover)
        self.assertEqual(self.report["self_Euler_coefficient"],0)

    def test_aligned_all_fixed_current_and_regular_locus(self):
        f,u,x,d = phase.f,phase.u,phase.x,phase.d
        for a in range(4):
            src = phase.source(a,True)
            self.assertEqual(phase.reduce_four(src.subs({x:-2*u,d:0},simultaneous=True)),0)
            self.assertEqual(phase.reduce_four(src.subs(x,0)),phase.reduce_four(6*f*u+f*d))

    def test_ineffective_center_on_embedded_magnetic_currents(self):
        witness = self.report["geometric_magnetic_source_test"]
        image = witness["ordinary_quarter_turn_pullback_image_in_Z8"]
        # Any integral combination of arbitrary integer charges and descended
        # fixed-point restrictions still has zero residue modulo four.
        for p in range(8):
            for q in range(8):
                self.assertTrue(all(((p+2*q)*r) % 8 in image for r in image))
        self.assertNotIn(witness["required_transverse_current_at_z00"],image)
        self.assertEqual(witness["normal_root_kernel_phase"],-1)


if __name__ == "__main__":
    unittest.main()
