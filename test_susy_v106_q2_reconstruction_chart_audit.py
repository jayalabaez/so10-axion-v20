"""V106 route lineage, nonpromotion and reconstruction-chart tests."""
import copy
import json
import unittest
from unittest.mock import patch

import susy_v106_q2_reconstruction_chart_audit as audit


class TestV106Route(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()
        cls.inputs = audit.helper.load_inputs()

    def test_canonical_and_fresh(self):
        self.assertEqual(self.report["core_sha256"], audit.canonical_sha(self.report))
        audit.validate_report(self.report)

    def test_identical_helper_and_parent_binding(self):
        self.assertEqual(self.report["q2_reconstruction_charts"], audit.helper.build_certificate())
        self.assertEqual(self.report["input_core_hashes"], {k: v[1] for k, v in audit.PARENTS.items()})

    def test_all_source_and_test_pins_current(self):
        hashes = self.report["artifact_hashes"]
        self.assertEqual(hashes["generator_sha256"], audit.file_sha(audit.ROOT/(audit.__name__+".py")))
        self.assertEqual(hashes["test_sha256"], audit.file_sha(audit.TEST_PATH))
        for name, value in hashes.items():
            if name.endswith(".py"):
                self.assertEqual(value, audit.file_sha(audit.ROOT/name))

    def test_ell4_and_zero_slope_scope(self):
        h = self.report["q2_reconstruction_charts"]
        self.assertTrue(h["ell4_genuine_linear_on_Q2"]["a4_never_zero_on_Q2"])
        self.assertFalse(h["zero_slope_chart"]["zero_slope_excluded"])
        self.assertEqual(h["zero_slope_chart"]["witnesses_mod101"], [1, 80, 6, 52])

    def test_chart4_recovers_v105_and_stays_open(self):
        rows = self.report["q2_reconstruction_charts"]["regular_chart_4"]["witnesses"]
        self.assertEqual([r["C43_Res_h_mod101"] for r in rows], [81, 14, 16])
        self.assertFalse(self.report["q2_reconstruction_charts"]["regular_chart_4"]["chart_excluded"])

    def test_gates_and_frontier_preserved(self):
        for i in range(1, 8):
            self.assertEqual(self.report["gate_ledger"]["G"+str(i)], self.inputs["v105_route"]["gate_ledger"]["G"+str(i)])
        self.assertTrue(all(v.startswith("OPEN:") for v in self.report["gate_ledger"].values()))
        self.assertEqual(self.report["q2_reconstruction_charts"]["preserved_frontier"],
                         self.inputs["v105_route"]["q2_repair_full_reduction"]["preserved_frontier"])

    def test_no_gate_or_physical_parent_closed(self):
        row = self.report["terminal_decision"]
        self.assertTrue(row["bounded_F106_reconstruction_chart_step_completed"])
        self.assertEqual(row["closed_gates"], [])
        for key in ("Q2_solved", "Q2_excluded", "Q1_or_target_systems_solved", "covariant_action_repair_constructed",
                    "same_action_microscopic_parent_accepted", "theory_complete"):
            self.assertFalse(row[key])

    def test_next_obligation_is_concrete_and_retains_physics(self):
        row = self.report["next_required_action"]
        self.assertEqual(row["id"], audit.NEXT_ID)
        self.assertIn("ell_2", row["primary"])
        self.assertIn("chart-4", row["primary"])
        self.assertIn("normal-covariant", row["parallel"])
        self.assertIn("not a constructed physical repair", row["parallel"])

    def test_crosscheck_rejects_exclusion_or_lost_unit(self):
        bad = copy.deepcopy(self.report["q2_reconstruction_charts"])
        bad["zero_slope_chart"]["zero_slope_excluded"] = True
        with self.assertRaises(RuntimeError):
            audit.crosscheck(self.inputs, bad)
        bad = copy.deepcopy(self.report["q2_reconstruction_charts"])
        bad["ell4_genuine_linear_on_Q2"]["a4_never_zero_on_Q2"] = False
        with self.assertRaises(RuntimeError):
            audit.crosscheck(self.inputs, bad)

    def test_warm_build_rechecks_historical_sources(self):
        with patch.object(audit.helper, "file_sha", return_value="0"*64):
            with self.assertRaises(RuntimeError):
                audit.build_report()

    def test_resealed_false_completion_rejected(self):
        bad = copy.deepcopy(self.report)
        bad["terminal_decision"]["theory_complete"] = True
        bad["core_sha256"] = audit.canonical_sha(bad)
        with self.assertRaises(RuntimeError):
            audit.validate_report(bad)

    def test_generated_json_and_readable_report_match(self):
        self.assertEqual(json.loads(audit.OUT_JSON.read_text(encoding="utf-8")), self.report)
        text = audit.render_markdown(self.report)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), text)
        for phrase in ("genuinely linear", "19-by-19", "81,14,16", "All G1-G8 remain OPEN", "not excluded"):
            self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main()
