"""Gauge, endpoint and angular identities for the V116 straight-string test."""

from copy import deepcopy
import json
from pathlib import Path
import unittest

import sympy as sp

import v128_straight_string as string


class StraightStringTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        cls.parent = json.loads((root / "SUSY_V116_STRATUM_PUSHFORWARD_AND_VORTEX_AUDIT.json").read_text(encoding="utf-8"))
        cls.result = string.build_straight_string(cls.parent)
        cls.r = sp.symbols("r", positive=True)
        cls.M, cls.a, cls.w = string.trial_profile(cls.r)

    def test_exact_radial_mode_at_nonzero_gauge_holonomy(self):
        r, a, w, m = self.r, self.a, self.w, self.M
        log_derivative = a/r - m*w
        # u is given by quadrature; v'=w'u+wu' must obey the second row.
        self.assertEqual(sp.simplify(sp.diff(w,r) + w*log_derivative + 3*a*w/r + m), 0)
        self.assertEqual(sp.limit(log_derivative, r, 0), 0)
        self.assertEqual(sp.limit(log_derivative, r, sp.oo), -1)
        self.assertEqual(sp.limit(w, r, 0), 2)
        self.assertEqual(sp.limit(w, r, sp.oo), 1)

    def test_regular_vortex_and_finite_energy_tail(self):
        r, a, m = self.r, self.a, self.M
        self.assertEqual(sp.limit(a/r**2, r, 0), sp.Rational(1, 8))
        self.assertEqual(sp.limit(m/r**3, r, 0), 1)
        self.assertEqual(sp.limit((a-sp.Rational(1, 2))*r**2, r, sp.oo), -1)
        self.assertEqual(sp.limit((m-1)*r**2, r, sp.oo), sp.Rational(-3, 2))
        self.assertEqual(sp.limit(sp.diff(a, r)*r**3, r, sp.oo), 2)
        self.assertEqual(self.result["unit_core_fluxes_F_G"], ["-1/2", "-3/2"])

    def test_angular_boundary_weights_and_signs(self):
        ell, a, r, m, u, v = sp.symbols("ell a r m u v", real=True)
        for adjoint, sign in ((False, -1), (True, 1)):
            first, second = string.angular_coefficients(ell, adjoint)
            du = (first[0]+first[1]*a)*u/r + sign*m*v
            dv = (second[0]+second[1]*a)*v/r + sign*m*u
            weight_log_derivative = (2-2*a)/r if adjoint else 2*a/r
            lhs = sp.expand(weight_log_derivative*u*v + du*v + u*dv)
            self.assertEqual(sp.expand(lhs-sign*m*(u*u+v*v)), 0)
        self.assertEqual(self.result["positive_mass_angular_count"]["complex_ker_and_coker"], [1, 0])

    def test_v116_boundary_scope_and_no_numeric_substitution(self):
        self.assertEqual(self.result["mass_winding_and_core_order"], [-1, 3])
        self.assertFalse(self.result["infinite_domain_stationarity_follows_from_V116"])
        self.assertFalse(self.result["explicit_complete_plane_witness"]["stationary_solution_proved"])
        changed = deepcopy(self.parent)
        changed["rigid_vortex_numerical_witness"]["charge_matrix"][1][0] *= -1
        with self.assertRaisesRegex(ValueError, "charge"):
            string.build_straight_string(changed)

    def test_positive_profile_values(self):
        exact = [string.trial_profile(r) for r in (0, 1e-12, 0.125, 1, 10, 1e5)]
        self.assertEqual(exact[0], (0, 0, 2))
        for mass, gauge, ratio in exact[1:]:
            self.assertGreater(mass, 0)
            self.assertTrue(0 < gauge < 0.5)
            self.assertTrue(1 < ratio <= 2)


if __name__ == "__main__":
    unittest.main()
