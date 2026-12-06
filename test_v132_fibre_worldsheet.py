from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import unittest

import v132_fibre_worldsheet as fibre


class FibreWorldsheetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        parents = [json.loads(next(root.glob(pattern)).read_text(encoding="utf8")) for pattern in
                   ("SUSY_V91_SPINC*.json","SUSY_V119*.json","SUSY_V131*.json")]
        cls.report = fibre.build_fibre_worldsheet(*parents)

    def test_explicit_weight_traces_on_torus(self):
        for roots in product((-1,0,2),repeat=5):
            p = sum(t*t for t in roots)
            s4 = sum(t**4 for t in roots)
            self.assertEqual(fibre.spin_traces(roots),(2*p,2*s4,18*p,6*s4+12*p**2))

    def test_full_anomaly_and_relative_sign_on_arbitrary_cartans(self):
        signs = self.report["perturbative_calibration"]
        self.assertEqual(signs["hyper_minus_vector_index_and_gravity"],
                         ["1","0","1/2","-1/2","-155/2","11","2183/2"])
        branches = signs["half_tensor_square_by_sign"]
        for lam,p,h in product((-3,1,2),repeat=3):
            basis = (lam*lam,0,lam*p,p*p,lam*h*h,p*h*h,h**4)
            def evaluate(k):
                return sum(x*F(y) for x,y in zip(basis,branches[k],strict=True))
            self.assertEqual(evaluate("plus_b")-evaluate("minus_b"),p*(lam+22*h*h))

    def test_fibre_chirality_and_budget(self):
        r = self.report
        self.assertEqual(r["fibre"]["full_cL_cR"],[24,12])
        self.assertEqual(r["fibre"]["geometric_SO11_U1_levels"],[1,148])
        self.assertEqual(r["chirality_and_unitarity"]["frozen_deficit"],"1/2")
        self.assertEqual(r["larger_curve_check"]["interacting_cL_cR"],[92,42])
        self.assertEqual(r["larger_curve_check"]["geometric_SO11_U1_levels"],[1,916])

    def test_heterotic_center_on_integral_and_spinor_momenta(self):
        h = self.report["positive_current_sector"]["external_cocharacter"]
        self.assertEqual(sum(t*t for t in h),148)
        # A Spin(11) central turn is e1. On integer D16+ momenta it is
        # trivial, on spinor momenta it acts by a sign. The external half-turn
        # gives the same sign on each coset.
        for half in (0,F(1,2)):
            for i in range(16):
                momentum = [half]*16
                momentum[i] += 1
                momentum[(i+1)%16] += 1
                external = sum(a*b for a,b in zip(h,momentum,strict=True))
                self.assertEqual((external/2-momentum[0]) % 1,0)
        self.assertEqual(self.report["positive_current_sector"]["vector_charges_in_mixed_currents"],[0,2,4,6])

    def test_perturbative_K3_rank_bound_independently(self):
        roots = self.report["smooth_heterotic_bundle_tests"]
        self.assertEqual(roots["spin32"]["charge6_singlet_lower_bound"],12)
        # Independently expand ch2 and RR on the complex tensor product.
        for s in range(3,21,2):
            for r in range(1,(21-s)//2+1):
                ch2 = r*(-2*s)+s*(-2*r-2)
                self.assertGreaterEqual(-(2*s*r+ch2),12)
        self.assertEqual(roots["E8_times_E8"]["multiplicities_11_32_1_before_rank_constraint"],
                         [[5,4,10],[1,5,22]])
        self.assertEqual(roots["E8_times_E8"]["multiplicities_11_32_1_after_rank_constraint"],[[5,4,10]])


if __name__ == "__main__":
    unittest.main()
