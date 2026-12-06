import json
from pathlib import Path
import unittest

import sympy as sp

import v132_height_probe as height


class HeightProbeTests(unittest.TestCase):
    def test_certificate_binds_frozen_targets(self):
        root = Path(__file__).resolve().parent
        names = ("SUSY_V91_SPINC*", "SUSY_V102_CUBIC*", "SUSY_V119_RETUNE*", "SUSY_V131_MAGNETIC*")
        parents = [json.loads(next(root.glob(name+".json")).read_text(encoding="utf-8")) for name in names]
        data = height.build_height_probe(*parents)["fibre_slice_results"]
        self.assertEqual(data["37"]["presentation"]["minimal_model_c0_c1_degree_upper_bounds"],[-26,-11])
        self.assertEqual(data["148"]["presentation"]["minimal_model_c0_c1_degree_upper_bounds"],[-136,-66])

    def test_nonminimal_degree_bound_all_possible_b(self):
        for n,lower,normalized in ((17,5,7),(72,23,34)):
            result = height.presentation_degrees(n)
            self.assertEqual(result["primitive_general_scale_degree_lower_bound"],lower)
            self.assertEqual(result["primitive_coordinate_divisible_scale_degree_lower_bound"],normalized)
            for delta in range(normalized+1):
                bs = range(2*(2+delta)+1)
                self.assertEqual(any(n<=m+delta for m in bs),delta>=lower)
                self.assertEqual(any(n<=m for m in bs),delta>=normalized)

    def test_root_and_projection_discriminants(self):
        for h,disc,intersection in ((37,148,17),(148,592,72)):
            output = height.k3_lattice_witness(h)
            gram = sp.Matrix(output["frame_gram_matrix"])
            self.assertEqual(abs(gram.det()),disc)
            self.assertEqual(gram.det()/gram[:6,:6].det(),-h)
            self.assertEqual(output["section_intersection_with_zero"],intersection)
            self.assertEqual(output["generator_coordinates"][8],1)
            self.assertTrue((-gram).is_positive_definite)

    def test_global_effective_cone_bounds(self):
        for target, correction, expected in (([37,192],1,([17,90],[5,26],[7,39])),
                                              ([148,768],0,([72,378],[23,122],[34,183]))):
            result = height.global_scale_bounds(target,correction)
            self.assertEqual(tuple(result.values()),expected)
            for j,k in enumerate((2,6)):
                n,d = expected[0][j],expected[1][j]
                self.assertLess(2*k+3*(d-1),n)
                self.assertLessEqual(n,2*k+3*d)

    def test_nonminimal_conversion_section_and_generic_fibre(self):
        height.verify_mp_identities()
        # A concrete nonsingular sample with an affine point x=3/4, y=5/8.
        A,a,u,v = map(sp.Integer,(1,2,3,5))
        B = (v**2-u**3-a**4*A*u)/a**6
        self.assertNotEqual(4*A**3+27*B**2,0)
        f,g = height.mp_coefficients(sp.Integer(1),-a**4*A-3*u**2/4,-2*v,-3*u/2,sp.Integer(0))
        self.assertEqual((f/a**4,g/a**6),(A,B))
        self.assertEqual(v**2,u**3+f*u+g)


if __name__ == "__main__":
    unittest.main()
