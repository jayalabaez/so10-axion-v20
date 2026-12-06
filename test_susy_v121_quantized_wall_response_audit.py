"""Verify both split inverses and the diagonal period bounds."""

import json
import unittest
from unittest.mock import patch

import sympy as sp

import susy_v121_quantized_wall_response_audit as audit


class V121WallResponseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_frozen_files_match_recomputation(self):
        saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
        self.assertEqual(saved, self.report)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), audit.render_markdown(saved))
        core = saved.pop("core_sha256")
        self.assertEqual(audit.common.canonical_sha(saved), core)
        self.assertEqual(saved["parent_core_sha256"], audit.PARENT_CORE)

    def test_pins_reject_changed_v120_method(self):
        with patch.object(audit.common, "file_sha", return_value="changed"):
            with self.assertRaisesRegex(RuntimeError, "pinned V120 method changed"):
                audit.load_inputs()

    def test_original_split_background_selection(self):
        wall = self.report["finite_split_wall_theories"]
        examples = wall["closed_wall_examples"]
        self.assertEqual(examples["S4_trivial"],
                         {"square_root": "1/2", "dual": "2", "Euler_characteristic": 2})
        self.assertEqual(examples["T4_trivial"],
                         {"square_root": "8", "dual": "8", "Euler_characteristic": 0})
        for sample in ("S2_x_S2_color_automorphism", "T4_color_clutching"):
            self.assertEqual(examples[sample]["square_root"], "0")
            self.assertEqual(examples[sample]["dual"], "0")
        for obstruction in ("nontrivial_H", "nontrivial_Lambda"):
            result = wall["mapping_torus_checks"][obstruction]
            self.assertEqual(result["exponent_mod2"], 1)
            self.assertTrue(result["relative_partition_forced_zero"])

    def test_smallest_central_extension_classification(self):
        data = self.report["finite_split_wall_theories"]["central_C2_classification"]
        self.assertEqual(data["minimal_nontrivial_kernel_order"], 2)
        self.assertEqual(len(data["enumeration"]), 64)
        self.assertEqual(data["solutions"],
                         [[1, 0, 0, 0, p, mixed] for p in (0, 1) for mixed in (0, 1)])

    def test_shared_stratum_extension_has_single_lift_measure(self):
        data = self.report["two_stratum_shared_lift"]
        example = data["independent_endpoints_T4"]
        self.assertEqual(example["one_shared_root_weighted_partition"], 8)
        self.assertEqual(example["two_independent_roots_weighted_partition"], 0)
        self.assertIn("N11^(-2)", data["stratum_bundle_representatives"]["z11"][0])

    def test_weyl_packet_and_mass_obstruction(self):
        packet = self.report["localized_wall_fermions"]
        self.assertEqual(packet["actual_eight_Weyls"]["left_Weyl_count"], 8)
        self.assertEqual(packet["actual_eight_Weyls"]["allowed_symmetric_mass_slots"], [])
        self.assertEqual(packet["actual_ten_Weyls"]["left_Weyl_count"], 10)
        self.assertEqual(packet["color_pair_lower_bound"]["minimum_number_of_Weyl_fields_in_ansatz"], 6)
        two = packet["separate_geometric_strata_candidate"]
        self.assertEqual(two["localized_left_Weyl_total_with_short_parity"], 14)
        self.assertEqual(two["local_continuous_I6_each_stratum"], "0")

    def test_one_corner_half_periods_and_pair_transport(self):
        ap = self.report["conditional_diagonal_AP_quantization"]
        self.assertEqual(ap["minimum_integral_multiple_on_spin_product_domain"], 2)
        self.assertEqual(ap["period_witnesses"]["normal_only"]["integral_delta"], "-33/2")
        self.assertEqual(ap["period_witnesses"]["gauge_only"]["integral_delta"], "-1/2")
        increments = ap["fixed_stratum_increments"]
        for key, coefficient in increments["z00"].items():
            self.assertEqual(sp.Rational(coefficient), -sp.Rational(increments["z11"][key]))
            self.assertEqual(increments["z10"][key], "0")
            self.assertEqual(increments["z01"][key], "0")
        paired = self.report["paired_diagonal_transport"]
        self.assertTrue(paired["quantized_on_actual_common_bundles"])
        self.assertEqual(paired["normal_identification_change"]["phase"], "-1")

    def test_global_parity_decorations_and_aggregate_index(self):
        cases = self.report["spatial_parity_twists_of_the_square_cover"]["four_flat_tags"]
        self.assertEqual(cases["A0_T1"]["isotropy_parity_z00_z11_z10_z01"], [0, 1, 1, 1])
        self.assertEqual(cases["A1_T1"]["isotropy_parity_z00_z11_z10_z01"], [1, 0, 1, 1])
        for name in ("A0_T0", "A0_T1", "A1_T0"):
            self.assertEqual(cases[name]["total_on_common_determinant_with_zero_normal_class"], "0")
            self.assertEqual(cases[name]["new_constant_chiral_weights_in_det_line_units"], [])
        decorated = cases["A1_T1"]
        self.assertEqual(decorated["new_constant_chiral_weights_in_det_line_units"], [-2, -3, 3])
        c, p1 = sp.symbols("c p1")
        self.assertEqual(sp.sympify(decorated["total_on_common_determinant_with_zero_normal_class"]),
                         -sp.Rational(4, 3)*c**3+c*p1/12)

    def test_scope_and_open_gates(self):
        decision = self.report["terminal_decision"]
        self.assertTrue(decision["original_ordinary_relative_smooth_cancellation_preserved"])
        self.assertTrue(decision["relative_finite_split_wall_cancellation_on_original_background_category"])
        self.assertFalse(decision["every_original_split_background_can_have_nonzero_relative_partition"])
        self.assertFalse(decision["independent_absolute_single_corner_AP_repair_in_stated_category"])
        self.assertFalse(decision["arbitrary_nonsplit_orbifold_anomaly_evaluated"])
        self.assertFalse(decision["same_action_microscopic_parent_accepted"])
        self.assertEqual(decision["closed_gates"], [])
        self.assertEqual(self.report["gate_ledger"], {f"G{i}": "OPEN" for i in range(1, 9)})


if __name__ == "__main__":
    unittest.main()
