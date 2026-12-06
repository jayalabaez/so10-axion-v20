import unittest

import sympy as sp

import v131_lifted_orbifold_source as lifted


class LiftedSourceTests(unittest.TestCase):
    def test_separate_spin_lifts_and_translation_sign(self):
        for a in range(4):
            baseline = lifted.tensor_classes([2,-1],[-60,-18], horizontal_tag=a)
            for spin, sign in ((0,1), (1,0), (1,1)):
                self.assertEqual(lifted.tensor_classes([2,-1],[-60,-18],spin,sign,a),baseline)

    def test_independent_polynomial_before_torsion_reduction(self):
        f,u,v,d = lifted.f,lifted.u,lifted.v,lifted.d
        for a in range(4):
            plane = 2*v-2*a*u
            roots = [f+plane,plane]+[plane+d]*3
            k = (1+6*a)*u-5*v
            h = sum(roots)+2*k
            ell = sp.expand((sum(z*z for z in roots)-h*h)/2)
            lam = 2*(u+v)**2
            calculated = [lifted.reduce_four(lam-2*ell-60*h*h),lifted.reduce_four(lam+ell-18*h*h)]
            self.assertEqual(calculated,lifted.tensor_classes([2,-1],[-60,-18],horizontal_tag=a))

    def test_free_and_fixed_restrictions_have_independent_obstructions(self):
        f,u,v,d = lifted.f,lifted.u,lifted.v,lifted.d
        for a in range(4):
            y1,y2 = lifted.tensor_classes([2,-1],[-60,-18],horizontal_tag=a)
            chi = lifted.reduce_four(y1+2*y2)
            for n in (2,4):
                restriction = chi.subs({f:0,u:0,d:0,v:1}) % (2*n)
                test = lifted.stabilizer_test(n)
                self.assertEqual(restriction,test["chi_Y_restriction"])
                self.assertNotIn(test["required_chi_current"],test["ordinary_unlifted_H4_image"])
                self.assertTrue(test["supported_unit_charge_root_coefficients"])
            free = {v:-u,d:0}
            self.assertEqual(lifted.reduce_four(y1.subs(free,simultaneous=True)),0)
            self.assertEqual(lifted.reduce_four(y2.subs(free,simultaneous=True)),4*((1+a)%2)*f*u)

    def test_divisor_current_for_all_tags(self):
        f,u,v,d = lifted.f,lifted.u,lifted.v,lifted.d
        n = 2*(u+v)
        for a in range(4):
            wb = 4*(1+a)*f*u + f*(d-n) + (2*f+2*v+2*a*u)*n + d**2
            we = -3*(u+v)*n
            y1,y2 = lifted.tensor_classes([2,-1],[-60,-18], horizontal_tag=a)
            self.assertEqual(lifted.reduce_four(y1+2*wb+we),0)
            self.assertEqual(lifted.reduce_four(y2-wb),0)


if __name__ == "__main__":
    unittest.main()
