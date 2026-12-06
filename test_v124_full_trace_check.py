"""Small direct matrix and reciprocal-kernel checks for the V124 cross-check."""

import unittest

import sympy as sp

import v124_full_trace_check as trace


class FullTraceCheckTests(unittest.TestCase):
    def test_c2_denominator_derivatives(self):
        # K_2(x)=1/(2i cosh(x/2)).
        actual = [trace.normal_kernel_coefficient(2, 1, d) for d in range(4)]
        self.assertEqual(actual, [-sp.I/2, 0, sp.I/16, 0])

    def test_full_conjugate_pair_with_even_spectator(self):
        identity = sp.eye(2)
        rotation = sp.diag(1, -sp.I)
        odd = (rotation, identity, identity, identity, -identity,
               ((1, 1, 1), (-1, 3, 1)))
        even = (rotation, identity, identity, identity, identity,
                ((4, 0, 0), (-4, 0, 0)))
        rows, all_halves, odd_halves = trace.cover_coefficients([(2, odd), (3, even)])
        self.assertEqual((all_halves, odd_halves), (5, 2))
        self.assertEqual(rows["z00"], rows["z11"])
        self.assertEqual(rows["z10"], rows["z01"])
        self.assertEqual(rows["z00"]["f3"], -sp.Rational(4, 3))
        self.assertEqual(rows["z00"]["x3"], sp.Rational(11, 48))
        self.assertEqual(rows["z10"]["f3"], -sp.Rational(2, 3))
        self.assertEqual(rows["z10"]["x2_f"], sp.Rational(1, 8))
        self.assertEqual(rows["z10"]["x_p1T4"], 0)


if __name__ == "__main__":
    unittest.main()
