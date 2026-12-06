"""Independent identities for curvature transport on the marked square family."""

from fractions import Fraction
import json
from pathlib import Path
import unittest

import sympy as sp

import v129_geometric_normal_reference as ref


class GeometricReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        parents = [json.loads(next(root.glob(f"SUSY_V{v}_*.json")).read_text(encoding="utf-8"))
                   for v in (123, 124, 126)]
        cls.result = ref.build_geometric_reference(*parents)

    def test_hodge_eigenline_and_square_holonomy(self):
        J = sp.Matrix([[0,-1],[1,0]])
        a,b,c,d = sp.symbols("a b c d")
        X = sp.Matrix([[a,b],[c,d]])
        sol = sp.solve(X*J-J*X, [c,d])
        self.assertEqual(X.subs(sol).det(), a*a+b*b)
        self.assertEqual({(i,j) for i in (-1,0,1) for j in (-1,0,1) if i*i+j*j == 1},
                         {(1,0),(-1,0),(0,1),(0,-1)})
        self.assertEqual(J.eigenvals(), {sp.I: 1, -sp.I: 1})

    def test_smooth_shear_is_a_normal_connection(self):
        # Along the marked section the metric is Euclidean. With normal
        # coordinates x,y and base coordinate s, g_sy=w*x, g_sx=-w*y.
        x,y,w = sp.symbols("x y w", real=True)
        gamma = (sp.diff(w*x,x)-sp.diff(-w*y,y))/2
        self.assertEqual(gamma, w)
        vals = [row["smooth_metric_shear_relative_turns"]
                for _, row in sorted(self.result["sector_tests"].items())]
        self.assertEqual(vals, ["0","1/4","1/4","0"])
        site = self.result["point_formulas"]["z11"]
        self.assertEqual(Fraction(site["localized_plane_connection_turns"])*site["four_manifold_index_slope_per_plane_turn"] % 1,
                         Fraction(1,4))

    def test_path_variation_and_two_form_ordering(self):
        x,y,z,w = sp.symbols("x y z w")
        for site in self.result["point_formulas"].values():
            P = sp.sympify(site["density_P"])
            def t(i,j):
                return sp.cancel((P.subs(ref.u,j)-P.subs(ref.u,i))/(j-i))
            B, C = P.coeff(ref.u,2), P.coeff(ref.u,3)
            def s(i,j,k):
                return B+C*(i+j+k)
            # Coefficients of a01,a12 in the triangle boundary.
            self.assertEqual(sp.expand(t(x,y)-t(x,z)+(z-y)*s(x,y,z)), 0)
            self.assertEqual(sp.expand(t(y,z)-t(x,z)-(y-x)*s(x,y,z)), 0)
            # Coefficients of a12 a23, a01 a23, a01 a12 in delta S.
            for diff, curvature in ((s(y,z,w)-s(x,z,w),y-x), (s(x,y,w)-s(x,z,w),y-z),
                                    (s(x,y,w)-s(x,y,z),w-z)):
                self.assertEqual(sp.expand(diff-C*curvature), 0)
            self.assertEqual(sp.expand(ref.relative_density(P).subs(ref.u, ref.u0)
                                       - sp.diff(P,ref.u).subs(ref.u,ref.u0)), 0)

    def test_ordinary_inverse_twist_with_an_independent_normal_flux(self):
        sectors = self.result["sector_tests"]
        self.assertEqual([row["absolute_root_sign_change_coefficients_g_L_g_M_mod4"]
                          for _, row in sorted(sectors.items())], [[0,0],[2,2],[2,1],[0,3]])
        # On RP³ x S² a unit degree on the sphere and the flat sign
        # on RP³ directly give one quarter turn per twisted sphere index.
        root = Path(__file__).resolve().parent
        old = json.loads(next(root.glob("SUSY_V124_*.json")).read_text(encoding="utf-8"))
        for site, row in old["parity_tagged_inverse"]["physical_strata"].items():
            odd = [(k,nu,m) for k,nu,m in row["inverse_signed_lines_k_nu_count"] if nu % 2]
            for h,normal in ((1,0),(0,1),(1,2),(-3,1)):
                direct = Fraction(sum(m*(k*h+nu*normal) for k,nu,m in odd),4) % 1
                l,n = self.result["point_formulas"][site]["absolute_root_sign_change_coefficients_g_L_g_M_mod4"]
                self.assertEqual(direct, Fraction(h*l+normal*n,4) % 1)

    def test_four_simplex_coherence_from_wedge_determinants(self):
        # Degree-three forms on any three tangent vectors. Vertex data specify
        # different connections. Determinants implement the wedge signs.
        points = [sp.Matrix(p) for p in ((2,1,0),(1,0,0),(2,4,1),(0,1,2),(0,7,-2))]
        def face(vertices):
            edges = [b-a for a,b in zip(vertices, vertices[1:])]
            return sp.Matrix.hstack(*edges).det()
        self.assertEqual(sum((-1)**i * face(points[:i]+points[i+1:]) for i in range(5)), 0)
        samples = self.result["simplex_transport"]
        self.assertEqual(samples["z11_even_flux_T4_triangle_turns"], "1/8")
        self.assertEqual(samples["z11_T3_tetrahedron_turns"], "21/64")


if __name__ == "__main__":
    unittest.main()
