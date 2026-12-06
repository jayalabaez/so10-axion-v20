"""V109 route lineage, nonpromotion and chart-2 tests."""
import copy
import json
import unittest
from unittest.mock import patch

import susy_v109_q2_chart2_unique_h_audit as audit


class TestV109Route(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()
        cls.inputs = audit.helper.load_inputs()

    def test_canonical_and_fresh(self):
        self.assertEqual(self.report["core_sha256"], audit.canonical_sha(self.report))
        audit.validate_report(self.report)

    def test_identical_helper_and_parent_binding(self):
        self.assertEqual(self.report["q2_chart2_unique_h"], audit.helper.build_certificate())
        self.assertEqual(self.report["input_core_hashes"], {k: v[1] for k, v in audit.PARENTS.items()})

    def test_all_source_and_test_pins_current(self):
        hashes = self.report["artifact_hashes"]
        self.assertEqual(hashes["generator_sha256"], audit.file_sha(audit.ROOT/(audit.__name__+".py")))
        self.assertEqual(hashes["test_sha256"], audit.file_sha(audit.TEST_PATH))
        for name, value in hashes.items():
            if name.endswith(".py"):
                self.assertEqual(value, audit.file_sha(audit.ROOT/name))

    def test_chart2_recovers_ell3_and_stays_open(self):
        chart = self.report["q2_chart2_unique_h"]["regular_chart_2"]
        self.assertEqual(chart["recovered_ell3_core_sha256"], audit.helper.ELL3_CORE_SHA)
        self.assertEqual([r["R2_Res_p_against_ell3_mod101"] for r in chart["witnesses"]], [52, 66, 99, 41])
        self.assertFalse(chart["chart_excluded"])

    def test_gates_and_no_promotion(self):
        for i in range(1, 8):
            self.assertEqual(self.report["gate_ledger"]["G"+str(i)], self.inputs["v108_route"]["gate_ledger"]["G"+str(i)])
        self.assertTrue(all(v.startswith("OPEN:") for v in self.report["gate_ledger"].values()))
        row = self.report["terminal_decision"]
        self.assertTrue(row["bounded_F109_chart2_unique_h_step_completed"])
        self.assertEqual(row["closed_gates"], [])
        for key in ("Q2_solved", "Q2_excluded", "theory_complete"):
            self.assertFalse(row[key])

    def test_next_obligation_is_concrete_and_retains_physics(self):
        row = self.report["next_required_action"]
        self.assertEqual(row["id"], audit.NEXT_ID)
        self.assertIn("charts 1,0", row["primary"])
        self.assertIn("normal-covariant", row["parallel"])

    def test_crosscheck_rejects_exclusion(self):
        bad = copy.deepcopy(self.report["q2_chart2_unique_h"])
        bad["regular_chart_2"]["chart_excluded"] = True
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
        for phrase in ("unique h", "52,66,99,41", "All G1-G8 remain OPEN", "not proved empty"):
            self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main()
