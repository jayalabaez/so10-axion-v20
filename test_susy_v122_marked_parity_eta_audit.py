"""Regressions for the projected eta and the marked wall response."""

import json
import unittest
from unittest.mock import patch

import sympy as sp

import susy_v122_marked_parity_eta_audit as audit


class V122MarkedParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_frozen_certificate_and_article(self):
        saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
        self.assertEqual(saved, self.report)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), audit.render_markdown(saved))
        self.assertEqual(saved["parent_core_sha256"], audit.PARENT_CORE)
        core = saved.pop("core_sha256")
        self.assertEqual(audit.common.canonical_sha(saved), core)

    def test_changed_ancestor_rejected(self):
        with patch.object(audit.common, "file_sha", return_value="altered"):
            with self.assertRaisesRegex(RuntimeError, "pinned V121 method changed"):
                audit.load_inputs()

    def test_complete_geometric_kernel_census(self):
        data = self.report["projected_H267_spectra"]["spatial_sectors"]
        self.assertEqual([row["left_Weyl_count"] for row in data], [11, 2, 2, 5])
        self.assertEqual([row["L2_first_and_third_chiral_moments"] for row in data],
                         [[18, 108], [0, 0], [0, 0], [-2, -8]])
        last = data[-1]["H267_modes"]
        charged = {(row["L2_exponent"], row["rho_exponent_mod4"], row["sigma_exponent"])
                   for row in last if row["sigma_exponent"]}
        self.assertEqual(charged, {(-3, 3, 1), (-2, 0, 1), (3, 1, 1)})

    def test_six_coordinate_eta_and_root_restriction(self):
        audit_rows = self.report["flat_spin5_eta_calculation"]
        data = audit_rows["exact_spin5_character_reduction"]
        self.assertEqual(data["orders"], [4, 2, 8, 2, 4, 2])
        self.assertEqual(data["detected_group_order"], 1024)
        self.assertEqual(len(data["detectors"]), 6)
        cases = audit_rows["sector_characters"]
        self.assertEqual([row["H267_line_eta_coordinates"] for row in cases],
                         [[0, 0, 4, 0, 2, 0], [0]*6, [0]*6, [0, 0, 0, 0, 2, 0]])
        self.assertEqual([row["shared_square_root_pullback_coordinates_of_change"]
                          for row in cases], [[0]*6]*4)
        self.assertNotEqual(audit.flat.determinant_square_root_pullback((1, 0, 0, 0, 0, 0)),
                            audit.flat.ZERO)

    def test_shared_wall_field_and_frozen_response_counterexamples(self):
        data = self.report["shared_wall_field_across_spatial_twists"]
        rows = list(data["marked_spatial_sectors"].values())
        self.assertEqual([(r["Bockstein_coefficient"], r["parity_cubic_coefficient"]) for r in rows],
                         [(0, 1), (1, 0), (1, 0), (1, 1)])
        self.assertEqual([r["individual_witness_phases"]["Bockstein"]["after_frozen_V121"]
                          for r in rows], [1, -1, -1, -1])
        self.assertEqual([r["individual_witness_phases"]["parity"]["after_frozen_V121"]
                          for r in rows], [1, -1, -1, 1])
        self.assertEqual(len(data["common_minimum_central_C2_obstructions"]), 4)

    def test_marked_deck_relative_and_reference(self):
        data = self.report["marked_monodromic_cover_reduction"]
        self.assertEqual(data["effective_horizontal_holonomies"]["D_R"], "a+t")
        self.assertEqual(data["nonproduct_smooth_cover_witness"]["A1_T1_relative_phase"], -1)
        terms = data["cross_terms_after_reference_subtraction"]
        A, T, B, B_t, p, alpha = sp.symbols("A T B B_t p alpha")
        self.assertEqual(sp.sympify(terms["Bockstein"]), A*B_t+T*B)
        self.assertEqual(sp.sympify(terms["parity"]), T*alpha*p*p)
        self.assertEqual(terms["color"], "0")

    def test_quantized_B0_pushforward_and_continuous_obstruction(self):
        data = self.report["continuous_index_and_B0_defect_inverse"]["four_spatial_sectors"]
        self.assertEqual([r["period_on_S2_cubed_with_even_h"] for r in data.values()],
                         [0, -864, -864, -928])
        self.assertEqual([r["defect_rank_and_sum_of_squared_charges"] for r in data.values()],
                         [[0, 0], [9, 15], [9, 15], [10, 16]])
        for row in data.values():
            defect = sp.sympify(row["pushforward_inverse_density"])
            connected = sp.sympify(row["connected_index_polynomial_difference"])
            self.assertEqual(sp.expand(defect+connected), 0)

    def test_scope_and_gate_ledger(self):
        decision = self.report["terminal_decision"]
        self.assertFalse(decision["frozen_V121_coupling_works_on_all_four"])
        self.assertTrue(decision["compensated_marked_deck_transport_in_scope"])
        self.assertTrue(decision["continuous_anomaly_shift_has_quantized_B0_spin_Thom_inverse"])
        self.assertFalse(decision["continuous_anomaly_shifts_cancelled_by_finite_wall_field"])
        self.assertFalse(decision["arbitrary_equivariant_tensor_response_evaluated"])
        self.assertFalse(decision["same_action_microscopic_parent_accepted"])
        self.assertEqual(decision["closed_gates"], [])
        self.assertEqual(self.report["gate_ledger"], {f"G{i}": "OPEN" for i in range(1, 9)})


if __name__ == "__main__":
    unittest.main()
