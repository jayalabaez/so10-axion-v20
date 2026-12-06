"""Independent finite calculations for the unit-flux symmetry extension."""

from fractions import Fraction
from itertools import product
import unittest

from v128_flux_symmetry_extension import build_flux_symmetry_extension, primitive, torus_lifts


class FluxExtensionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_flux_symmetry_extension()

    def test_rp3_distinguishes_flux_parity_and_fails_to_lift(self):
        self.assertEqual(self.report["RP3_primitive_sign_by_flux_n_0_1_2"], [1, -1, 1])
        self.assertEqual(self.report["RP3_C4_possible_images_of_generator"], [0, 2])
        self.assertFalse(self.report["RP3_primitive_C2_lifts_to_C4"])
        self.assertEqual(self.report["inherited_V121_four_wall_root_on_T2_x_S2_by_flux"],
                         {"0": "2", "1": "0", "2": "2"})

    def test_inhomogeneous_primitive_on_flat_ordered_tetrahedra(self):
        # Vertex potentials directly assign flat edge holonomies to all faces.
        cases = set()
        for x, y, z in product(range(4), repeat=3):
            potentials = (0, x, y, z)
            def edge(i, j):
                return (potentials[j]-potentials[i]) % 4
            def face(i, j, k):
                return primitive(edge(i, j), edge(j, k))
            boundary = face(1, 2, 3) ^ face(0, 2, 3) ^ face(0, 1, 3) ^ face(0, 1, 2)
            consecutive = tuple(edge(i, i+1) for i in range(3))
            self.assertEqual(boundary, int(all(g % 2 for g in consecutive)))
            cases.add(consecutive)
        self.assertEqual(len(cases), self.report["bar_coboundary_triples_checked"])

    def test_gauged_torus_uses_only_relative_automorphisms(self):
        for (a, b), expected in zip(product(range(2), repeat=2), (2, 0, 0, 0), strict=True):
            rows = torus_lifts(a, b)
            self.assertEqual(len(set(tuple(r["C4_holonomies"]) for r in rows)), 4)
            signs = [r["sign"] for r in rows]
            self.assertEqual(Fraction(sum(signs), 2), expected)
            self.assertEqual(self.report["torus"][f"{a}{b}"]["partition"], str(expected))
            for row in rows:
                g, h = row["C4_holonomies"]
                self.assertEqual((g % 2, h % 2), (a, b))
                self.assertEqual(row["sign"], (-1)**((a*(h//2) + b*(g//2)) % 2))

    def test_spin_surface_characters_leave_nonzero_background_sums_zero(self):
        detected = set()
        for sa, sb, la, lb in product(range(2), repeat=4):
            arf = sa*sb  # Here a periodic spin circle has bit one.
            mixed = arf ^ ((sa ^ la)*(sb ^ lb))
            detected.add((arf, mixed))
            weights = [r["sign"] for r in torus_lifts(la, lb)]
            for u, v in product(range(2), repeat=2):
                counterterm = (-1)**((u*arf + v*mixed) % 2)
                actual = Fraction(sum(counterterm*w for w in weights), 2)
                self.assertEqual(abs(actual), 0 if la or lb else 2)
        self.assertEqual(detected, set(product(range(2), repeat=2)))


if __name__ == "__main__":
    unittest.main()
