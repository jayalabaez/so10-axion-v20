"""Checks of the compact mass zeros and the projected monopole matrix."""

from fractions import Fraction
from math import factorial
import unittest

import sympy as sp

from v128_disjoint_mass_profile import build_disjoint_profile, flux_example, minor_diagonal_squared


def monomial_norm_squared(degree, y_power):
    """Haar integral of |x|^(2a) |y|^(2b) as the beta integral on [0,1]."""
    return Fraction(factorial(y_power)*factorial(degree-y_power), factorial(degree+1))


class DisjointMassProfileTests(unittest.TestCase):
    def test_polynomial_zeros_are_simple_and_disjoint(self):
        z = sp.symbols("z")
        for n in (1, 2, 3, 5):
            b, q = z**(2*n)+1, z**(4*n)+1
            self.assertEqual(sp.gcd(b, q), 1)
            self.assertEqual(sp.gcd(b, sp.diff(b, z)), 1)
            self.assertEqual(sp.gcd(q, sp.diff(q, z)), 1)
            self.assertEqual(sp.rem(q, b, z), 2)
            self.assertEqual(sp.degree(b, z)-sp.degree(q, z), -2*n)

    def test_full_mass_overlap_and_minor_from_monomial_integrals(self):
        for n in (1, 2, 4):
            # Rows and columns use polynomial coefficients before normalization.
            overlap = []
            for i in range(n):
                row = []
                for j in range(3*n):
                    matched = set((i, i+4*n)) & set((j, j+2*n))
                    row.append(sum(monomial_norm_squared(5*n-1, p) for p in matched))
                overlap.append(row)
            self.assertEqual(sp.Matrix(overlap).rank(), n)
            for i, squared in enumerate(minor_diagonal_squared(n)):
                for j in range(n):
                    expected = squared if i == j else 0
                    norms = monomial_norm_squared(n-1, i)*monomial_norm_squared(3*n-1, j)
                    self.assertEqual(overlap[i][j]**2/norms, expected)

    def test_schur_margin_and_exact_compact_kernels(self):
        examples = build_disjoint_profile()["flux_examples"]
        for key, diagonal in (("1", ["3/25"]), ("2", ["3/25", "1/135"])):
            data = examples[key]
            n = int(key)
            self.assertEqual(data["minor_diagonal_squared"], diagonal)
            self.assertEqual(data["epsilon"], "1/16")
            self.assertEqual(data["schur_remainder_after_dividing_by_epsilon"], "1/15")
            self.assertLess(Fraction(1, 225), min(map(Fraction, diagonal)))
            self.assertEqual(data["unperturbed_kernel_cokernel"], [3*n, n])
            self.assertEqual(data["exact_kernel_cokernel"], [2*n, 0])
            self.assertEqual(data["zero_divisor_orientations"], {"positive_B": 2*n, "negative_Q_dagger": 4*n})

    def test_noncertified_flux_or_coupling_and_general_small_mass(self):
        with self.assertRaisesRegex(ValueError, "positive-flux"):
            minor_diagonal_squared(0)
        with self.assertRaisesRegex(ValueError, "does not certify"):
            flux_example(2, Fraction(1, 2))
        with self.assertRaisesRegex(ValueError, "0 < epsilon < 1"):
            flux_example(1, Fraction(1))
        for n in (3, 5, 10):
            least_square = min(minor_diagonal_squared(n))
            epsilon = least_square/4
            self.assertEqual(flux_example(n, epsilon)["exact_kernel_cokernel"], [2*n, 0])


if __name__ == "__main__":
    unittest.main()
