from fractions import Fraction
from itertools import product
import unittest

import sympy as sp

import v133_central_source as source


class CentralSourceTests(unittest.TestCase):
    def test_index_against_direct_cartan_roots(self):
        t,y,p,lam = sp.symbols("t y p lam")
        # t records half of the differential-form degree. R has roots ±y.
        doublet = (y*t)**2/2+(y*t)**4/24
        rank_and_ch2 = 1-(56+9*p*t*t)-(5+2*lam*t*t)
        polynomial = sp.expand((1-lam*t*t/12)*doublet*rank_and_ch2).coeff(t,4)
        a,b,h,c = source.r_index(1,56)
        self.assertEqual(sp.expand(polynomial + (a*lam+b*p)*y**2-c*y**4),0)
        self.assertEqual(h,0)

    def test_locked_combined_spin_half_integral_identity(self):
        # Evaluate on sums of oriented two-planes with matching parity.
        for t1,t2,normal in product(range(-3,4),repeat=3):
            if (t1+t2+normal) % 2:
                continue
            half = Fraction(t1*t1+t2*t2+normal*normal,2)
            self.assertEqual(half.denominator,1)
            self.assertEqual(3*(half-normal**2),
                             Fraction(3*(t1*t1+t2*t2-normal*normal),2))
        for order in (4,8):
            for root in range(order):
                delta = order//2
                self.assertEqual(6*((root+delta)**2-root*root) % order,0)

    def test_pure_R_and_flavor_cartan_are_different_constraints(self):
        self.assertEqual(source.gs_addition((6,0)),[6,-3,-111,0])
        for sign in (1,-1):
            for weights in product((1,3,5,7),repeat=3):
                mixed,rows = source.diagonal_residues(weights,sign)
                self.assertEqual(mixed % 8,2)
                self.assertEqual([r["gamma_mod8"] for r in rows],[[6,0],[6,4]])
                self.assertEqual({r["remaining_transverse_charge"] for r in rows},{4})
        for x,y in product(range(8),repeat=2):
            if (x+2*y) % 8 == 6:
                self.assertNotEqual((-x+2*y) % 2,9 % 2)

    def test_flat_period_lock(self):
        for m,j in product(range(1,8),range(8)):
            old = Fraction(3+6*m*m*j*j,8*m)
            added = -Fraction(6*m*m*j*j,8*m)
            self.assertEqual((old+added) % 1,Fraction(3,8*m))


if __name__ == "__main__":
    unittest.main()
