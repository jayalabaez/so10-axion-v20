"""Check the compact transverse operator, its local model, and product tests."""

from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest

import sympy as sp

import v128_flux_wall_operator as operator


class FluxWallOperatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        cls.v127 = json.loads((root / "SUSY_V127_TENSOR_AND_WALL_MASS_AUDIT.json").read_text(encoding="utf-8"))
        cls.v126 = json.loads((root / "SUSY_V126_DEFECT_LINE_GLUING_AUDIT.json").read_text(encoding="utf-8"))
        cls.data = operator.build_flux_wall_operator(cls.v127, cls.v126)

    def test_monopole_spin_cohomology_and_exact_wall_indices(self):
        for flux in (1, 2, 3, 7):
            s = operator.sphere_operator(flux, [-1, 3])
            self.assertEqual(s["D_zero_ker_coker"], [3*flux, flux])
            self.assertEqual(s["locked_positive_scale_ker_coker"], [2*flux, 0])
            self.assertEqual(s["complex_index"], s["degrees_F_G"][0]-s["degrees_F_G"][1])
        with self.assertRaisesRegex(ValueError, "positive flux"):
            operator.sphere_operator(0, [-1, 3])
        with self.assertRaisesRegex(ValueError, "Weyl lines do not admit"):
            operator.sphere_operator(1, [-2, 3])

    def test_holomorphic_leibniz_and_positive_mass_signs(self):
        z, zb = sp.symbols("z zb")
        b, v = z**3 + z, z*zb**2 + zb
        self.assertEqual(sp.diff(b*v, zb), b*sp.diff(v, zb))
        # A constant real adjoint-compatible scalar block has no mixed-sign
        # nullity. Exchanging either mass sign would give |d|²-|s|² instead.
        dx, dy, sx, sy = sp.symbols("dx dy sx sy", real=True)
        d, s = dx + sp.I*dy, sx + sp.I*sy
        block = sp.Matrix([[d, sp.conjugate(s)], [s, -sp.conjugate(d)]])
        self.assertEqual(sp.expand(block.H*block), sp.eye(2)*(dx**2+dy**2+sx**2+sy**2))

    def test_laplace_square_cancels_first_order_cross_term(self):
        x, t = sp.symbols("x t", real=True)
        s, psi = sp.Function("s")(x), sp.Function("psi")(x)
        # One derivative in a cross term of T_t† T_t.
        cross = sp.diff(t*s*psi, x)-t*s*sp.diff(psi, x)
        self.assertEqual(sp.expand(cross), t*psi*sp.diff(s, x))
        self.assertIn("inf_complement(U)", self.data["large_mass_localization"])

    def test_flat_cubic_vortex_solves_both_radial_equations_and_is_normalizable(self):
        r, g = sp.symbols("r g", positive=True)
        wave = sp.exp(-g*r**4/4)
        self.assertEqual(sp.simplify(sp.diff(wave, r)+g*r**3*wave), 0)
        norm_integral = sp.integrate(r*wave**2, (r, 0, sp.oo))
        second = sp.integrate(r**3*wave**2, (r, 0, sp.oo))
        self.assertEqual(sp.simplify(second/norm_integral - sp.sqrt(2/(sp.pi*g))), 0)
        self.assertEqual(self.data["locked_profile"]["local_windings_B0_Phi_minus_s"], [1, -2, -1])

    def test_positive_singular_values_cancel_from_closed_eta(self):
        e, mass, x = sp.symbols("e mass x", real=True)
        signed = sp.Matrix([[e, mass], [mass, -e]])
        self.assertEqual(signed.charpoly(x).all_coeffs(), [1, 0, -e**2-mass**2])
        eta = self.data["closed_product_eta"]
        self.assertEqual(Fraction(eta["relative_eta_mod_one_at_every_scale"]), Fraction(1, 2))
        self.assertEqual(eta["activated_sector_exponents"],
                         {"A0_T0": "0", "A0_T1": "1/2", "A1_T0": "1/2", "A1_T1": "0"})

    def test_nonzero_root_sum_exposes_boundary_kernel_on_even_flux(self):
        rows = self.data["even_flux_torus_rows"]
        self.assertEqual([r["complex_zero_modes_of_chiral_wall_operator"] for r in rows], [0, 4])
        self.assertEqual([r["V121_finite_root_sum"] for r in rows], ["2", "2"])
        # Odd flux admits no determinant square root and cannot serve as the
        # same nonzero-weight boundary counterexample.
        self.assertEqual([r["V121_finite_root_sum"] for r in operator.boundary_kernel(1, 2)], ["0", "0"])

    def test_rejects_wrong_frozen_inputs(self):
        altered = deepcopy(self.v127)
        altered["tagged_wall_pair"]["pairs"]["z11"]["weights_k_r_p"][0][1] = 2
        with self.assertRaisesRegex(ValueError, "z11 pair"):
            operator.build_flux_wall_operator(altered, self.v126)
        altered = deepcopy(self.v126)
        altered["dynamical_surface_pair_test"]["comparison_trivial_then_primitive"][0]["unchanged_finite_wall_sum"] = "0"
        with self.assertRaisesRegex(ValueError, "even-flux comparison"):
            operator.build_flux_wall_operator(self.v127, altered)


if __name__ == "__main__":
    unittest.main()
