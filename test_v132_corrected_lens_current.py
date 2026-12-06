from fractions import Fraction
from itertools import product
import unittest

import v132_corrected_lens_current as audit
from v131_smooth_source import integral_sources, lens_sources


class CorrectedLensTests(unittest.TestCase):
    def test_compact_sign_probes_from_dirac_weights(self):
        # With only the first Cartan plane nonzero, the adjoint has nine
        # copies each of weights +1 and -1. Gauge-neutral weights subtract.
        probes = audit.characteristic_number_probes()
        direct_flat = sum((2*w)**2*q*q for w,q in product((-1,1),(6,4,6)))
        self.assertEqual(direct_flat,704)
        self.assertEqual(probes["four_spheres_product"]["plus_b"],str(direct_flat))
        # The K3 Dirac index is 2 and the two-sphere-product index for
        # a line of degree 2 on both factors is 4.
        direct_gravity = 2*4*(3-9)*2
        self.assertEqual(probes["K3_times_two_spheres"]["plus_b"],str(direct_gravity))

    def test_corrected_currents_on_smooth_and_control(self):
        for flux, tag in product((-1,0,1,3),range(4)):
            y1,y2 = lens_sources(flux,tag,(-2,1),(-58,-19))["Y"]
            self.assertEqual(y1,[4*flux % 8,0,0,0])
            self.assertEqual(y2,[-2*flux % 8, flux % 2,0,0])
        self.assertEqual(audit.mixed_character(0,1,0,0)["Y"],[[0]*4,[0]*4])
        for eps in (0,1):
            control = integral_sources([(0,0,0),(0,0,0),(1,0,1),(0,0,1),(0,0,1)],
                                       (0,0,eps),(-2,1),(-58,-19))
            self.assertEqual(control["Y"],[[0]*4,[0]*4])

    def test_round_gravitational_and_relative_normal_periods(self):
        for m,j in product(range(1,8),range(8)):
            period = audit.gravitational_period(8*m,m*j)
            self.assertEqual(Fraction(period["lambda_TL"]), Fraction(1,8*m))
            self.assertEqual(Fraction(period["relative_to_split"]), Fraction(3*m*j*j,4) % 1)
        self.assertEqual(audit.gravitational_period(8,1)["chi_Y"],"1/8")

    def test_finite_branch_shift_on_integral_coefficients(self):
        for s,h,ell,z,beta in product(range(4),repeat=5):
            p,lam = h*h+2*ell,2*z
            other_p = p-2*s*beta+5*beta*beta
            delta = other_p*(lam+22*(h+beta)**2) - p*(lam+22*h*h)
            self.assertEqual((delta-beta**2*lam-2*beta**4) % 4,0)


if __name__ == "__main__":
    unittest.main()
