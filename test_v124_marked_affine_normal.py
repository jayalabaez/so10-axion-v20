"""Geometric normal restriction on the marked flat affine quotient."""

import copy
import json
import unittest
from pathlib import Path

from v124_marked_affine_normal import build_marked_affine_normal


class MarkedAffineNormalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        parent = Path(__file__).with_name("SUSY_V123_CONDITIONAL_WALL_COMPLETION_AUDIT.json")
        cls.parent = json.loads(parent.read_text(encoding="utf-8"))
        cls.report = build_marked_affine_normal(cls.parent)

    def test_marking_excludes_the_half_translation(self):
        normalizer = self.report["oriented_affine_normalizer"]
        self.assertEqual(normalizer["allowed_translation_numerators_over_two"], [[0, 0], [1, 1]])
        self.assertEqual(normalizer["unmarked_oriented_affine_normalizer_order"], 8)
        self.assertEqual(normalizer["fixed_label_subgroup_order"], 4)
        self.assertEqual(normalizer["quarter_turn_matrices"], [
            [[1, 0], [0, 1]], [[0, -1], [1, 0]], [[-1, 0], [0, -1]], [[0, 1], [-1, 0]],
        ])

    def test_only_comparison_roots_are_signs(self):
        self.assertEqual(self.report["relative_horizontal_root_exponents_mod8"], [0, 4])
        self.assertEqual(self.report["equivariant_square_root_solutions_for_primitive_normal_at_inertia"],
                         {"2": [], "4": []})
        self.assertEqual(self.report["intrinsic_packet_root_weights"], {
            "z00": [4, 4, 4, 4, 4, 4],
            "z11": [8, -4, -4, -4, -8],
            "z10": [0, 0, 0, 0, -4, -4],
        })

    def test_order_eight_diagnostic_depends_on_which_root_is_used(self):
        self.assertEqual(self.report["C8_disk_toggle_exponents_by_root_power"],
                         {"1": ["0", "1/2"], "0": ["0"], "4": ["0"]})

    def test_signed_curvature_inverse_on_sign_root(self):
        inverse = self.report["ordinary_curvature_inverse_on_horizontal_sign_root"]
        self.assertEqual(inverse["local_eta_coordinate_on_xi_(L-1)(M-1)_mod4"],
                         {"z00": 2, "z11": 0, "z10": 2})
        rows = inverse["four_sectors"]
        self.assertEqual([row["RP3_x_S2_exponent_mod1"] for row in rows.values()],
                         ["0", "1/2", "1/2", "0"])
        self.assertEqual([row["eta_coordinate_mod4"] for row in rows.values()], [0, 2, 2, 0])

    def test_full_signed_inverse_is_bound_to_the_parent(self):
        old = copy.deepcopy(self.parent)
        rows = old["full_corner_curvature_and_relative_inverse"]["physical_stratum_terms"]
        rows["z11"]["quantized_relative_inverse"] += " + u*c**2"
        with self.assertRaisesRegex(RuntimeError, "physical index polynomial"):
            build_marked_affine_normal(old)

    def test_changed_frozen_stalk_inertia_is_rejected(self):
        old = copy.deepcopy(self.parent)
        old["marked_projection_and_transport"]["physical_determinant_exponents_mod8_z00_z11_z10_z01"][1] = 0
        with self.assertRaisesRegex(RuntimeError, "fixed labels"):
            build_marked_affine_normal(old)


if __name__ == "__main__":
    unittest.main()
