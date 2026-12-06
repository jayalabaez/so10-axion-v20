"""Regression checks for the conditional fields and quotient curvature response."""

import json
import unittest
from unittest.mock import patch

import sympy as sp

import susy_v123_conditional_wall_completion_audit as audit


class V123ConditionalWallTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_frozen_certificate_matches_recomputation(self):
        saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
        self.assertEqual(saved, self.report)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), audit.render_markdown(saved))
        self.assertEqual(saved["parent_core_sha256"], audit.PARENT_CORE)
        core = saved.pop("core_sha256")
        self.assertEqual(audit.common.canonical_sha(saved), core)

    def test_changed_parent_source_is_rejected(self):
        with patch.object(audit.common, "file_sha", return_value="altered"):
            with self.assertRaisesRegex(RuntimeError, "pinned V122 method changed"):
                audit.load_inputs()

    def test_all_four_weyl_and_anomaly_rows(self):
        data = self.report["conditional_wall_packets"]
        rows = list(data["four_quotient_sectors"].values())
        self.assertEqual([r["additional_Weyl_modes"] for r in rows], [0, 11, 11, 12])
        self.assertEqual([r["active_quotient_packets"] for r in rows],
                         [[], ["z10", "z11"], ["z00", "z11"], ["z00", "z10"]])
        self.assertEqual([r["restored_connected_moments"] for r in rows], [[18, 108]]*4)
        self.assertEqual([r["restored_six_finite_eta_coordinates"] for r in rows],
                         [[0, 0, 4, 0, 2, 0]]*4)

    def test_charge_optimization_is_scoped(self):
        bound = self.report["conditional_wall_packets"]["restricted_minimum"]
        self.assertEqual(bound["minimum_total_Weyls"], 17)
        self.assertEqual(bound["charge_alphabet_k"], list(range(-4, 5)))
        wide = self.report["unrestricted_charge_comparison"]
        self.assertEqual(wide["minimum_Weyls_in_same_ansatz_with_unrestricted_integer_charges"], 15)
        residues = wide["four_line_cube_residues_mod27_by_linear_moment"]
        self.assertNotIn(58 % 27, residues["10"])
        self.assertNotIn(50 % 27, residues["8"])

    def test_orbit_projection_and_combined_spin_lift(self):
        data = self.report["marked_projection_and_transport"]
        self.assertEqual(data["C2_orbit_projection_ranks"], [0, 1, 0, 1])
        self.assertEqual(data["local_determinant_normal_corrections"], [0, 2, 1, 1])
        self.assertEqual(data["ambient_spin_lift"]["tangent_only_kernel_parities"]["D_geom"], 1)
        self.assertFalse(any(data["ambient_spin_lift"]["normal_R_compensated_kernel_parities"].values()))
        self.assertIn("rho(a+t)^r", data["descended_line_on_rebased_gerbe"])

    def test_full_physical_corner_polynomials_and_quantized_inverses(self):
        data = self.report["full_corner_curvature_and_relative_inverse"]
        shifts = data["full_cover_shifts_when_the_local_tag_is_odd"]
        self.assertEqual(shifts["z00"]["x3"], "11/16")
        self.assertEqual(shifts["z11"]["x3"], "11/8")
        self.assertEqual(shifts["z10"], shifts["z01"])
        physical = data["physical_stratum_terms"]
        c, u = sp.symbols("c u")
        self.assertEqual(sp.sympify(physical["z10"]["normal_neutral_residual"]), 5*c*u*u)
        for row in physical.values():
            residual = sp.sympify(row["residual_with_actual_normal_weights"])
            self.assertEqual(residual.subs(u, 0), 0)
            self.assertEqual(sp.expand(residual+sp.sympify(row["quantized_relative_inverse"])), 0)
        half = data["separate_cover_point_half_period"]
        self.assertEqual((half["period_at_each_cover_point"], half["physical_quotient_period"]),
                         ("5/2", "5"))

    def test_torsion_obstruction_for_weyl_only_repairs(self):
        data = self.report["independent_normal_root_torsion_probe"]
        rows = data["extra_triggered_Weyl_obstruction"]["common_marked_root_sector_witnesses"]
        self.assertEqual([r["common_C8_root_disk_exponent_mod1"] for r in rows],
                         ["0", "0", "1/2", "1/2"])
        self.assertEqual(data["literal_geometric_kernel_check"]
                         ["excludes_genuine_odd_normal_Weyl_only_raw_inverse_at"], ["z00", "z2"])

    def test_gate_and_microscopic_scope(self):
        decision = self.report["terminal_decision"]
        self.assertTrue(decision["no_added_Weyls_in_the_undecorated_reference"])
        self.assertTrue(decision["restoration_extends_to_compensated_marked_flat_normal_covers"])
        self.assertFalse(decision["same_Weyls_alone_cancel_arbitrary_normal_curvature"])
        self.assertFalse(decision["absolute_regulator_and_arbitrary_atlas_gluing_established"])
        self.assertFalse(decision["same_action_microscopic_parent_accepted"])
        self.assertEqual(decision["closed_gates"], [])
        self.assertEqual(self.report["gate_ledger"], {f"G{i}": "OPEN" for i in range(1, 9)})


if __name__ == "__main__":
    unittest.main()
