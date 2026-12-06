"""Vacuum controls and cutoff comparisons for the annular vortex fermion."""

import json
from math import exp
from pathlib import Path
import unittest

import numpy as np
from scipy.integrate import quad

import v128_radial_wavefunction as wave


class RadialWavefunctionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).with_name("SUSY_V116_STRATUM_PUSHFORWARD_AND_VORTEX_AUDIT.json")
        cls.parent = json.loads(path.read_text(encoding="utf-8"))
        cls.report = wave.build_radial_wavefunction(cls.parent)

    def test_exact_exterior_integrals(self):
        mass, radius = 1.2, 2.3
        def density(r):
            x = mass*r
            return radius*exp(-2*mass*(r-radius))*(1+(1+1/x)**2)
        expected = [quad(lambda r: r**k*density(r), radius, np.inf)[0] for k in (0, 2)]
        np.testing.assert_allclose(wave.exterior_moments(radius, mass), expected, rtol=1e-12)

    def test_inward_fermion_solver_against_vacuum_control(self):
        mass, inner, outer = 0.9, 0.5, 4.
        grid = np.linspace(inner, outer, 1025)
        def constant_profile(_):
            return [0, mass, 1, 0, 0, 0.5]
        norm, moment, core = wave.fermion_moments(constant_profile, grid, 1+1/(mass*outer))
        def density(r):
            u2 = outer/r*exp(2*mass*(outer-r))
            return r*u2*(1+(1+1/(mass*r))**2)
        expected = [quad(lambda r: r**k*density(r), inner, outer)[0] for k in (0, 2)]
        np.testing.assert_allclose([norm, moment], expected, rtol=2e-9)
        self.assertAlmostEqual(core, 1+1/(mass*inner), places=9)

    def test_link_to_original_classical_witness(self):
        runs = self.report["runs"]
        classical = self.parent["rigid_vortex_numerical_witness"]["runs"]
        self.assertEqual([row["outer_radius"] for row in runs], [8, 12, 16])
        for row, old in zip(runs, classical, strict=True):
            self.assertEqual(row["reconstructed_dimensionless_tension"], old["dimensionless_tension"])
        self.assertAlmostEqual(self.report["vacuum_amplitude_decay_length"], 1/self.report["vacuum_mass"], places=7)

    def test_cutoff_convergence_and_perturbation_sensitivity(self):
        runs = self.report["runs"]
        self.assertTrue(all(abs(row["rms_radius_with_vacuum_exterior"]-0.996487) < 2e-6 for row in runs))
        self.assertTrue(all(abs(row["inner_component_ratio_v_over_u"]-3.347841) < 3e-6 for row in runs))
        self.assertLess(abs(runs[-1]["rms_radius_on_annulus"] - runs[-2]["rms_radius_on_annulus"]), 1e-6)
        tails = [row["vacuum_tail_probability"] for row in runs]
        self.assertGreater(tails[0], tails[1])
        self.assertGreater(tails[1], tails[2])
        self.assertLess(tails[0], 1e-7)
        self.assertLessEqual(runs[0]["rms_change_under_outer_ratio_perturbation_upper_bound"], 1e-7)
        self.assertLessEqual(runs[-1]["core_ratio_change_under_outer_ratio_perturbation_upper_bound"], 1e-9)


if __name__ == "__main__":
    unittest.main()
