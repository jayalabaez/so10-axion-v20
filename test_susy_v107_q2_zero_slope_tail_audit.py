"""V107 route lineage, nonpromotion and zero-slope tail tests."""
import copy
import json
import unittest
from unittest.mock import patch

import susy_v107_q2_zero_slope_tail_audit as audit


class TestV107Route(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()
        cls.inputs = audit.helper.load_inputs()

    def test_canonical_and_fresh(self):
        self.assertEqual(self.report["core_sha256"], audit.canonical_sha(self.report))
        audit.validate_report(self.report)

    def test_identical_helper_and_parent_binding(self):
        self.assertEqual(self.report["q2_zero_slope_tails"], audit.helper.build_certificate())
        self.assertEqual(self.report["input_core_hashes"], {k: v[1] for k, v in audit.PARENTS.items()})

    def test_all_source_and_test_pins_current(self):
        hashes = self.report["artifact_hashes"]
        self.assertEqual(hashes["generator_sha256"], audit.file_sha(audit.ROOT/(audit.__name__+".py")))
        self.assertEqual(hashes["test_sha256"], audit.file_sha(audit.TEST_PATH))
        for name, value in hashes.items():
            if name.endswith(".py"):
                self.assertEqual(value, audit.file_sha(audit.ROOT/name))

    def test_tails_recover_v106_and_stay_open(self):
        tails = self.report["q2_zero_slope_tails"]["zero_slope_tails"]
        self.assertTrue(tails["recovered_v106_ell3_and_mu4_cores"])
        self.assertFalse(tails["zero_slope_excluded"])
        mu4 = next(r for r in tails["p_resultants_against_ell3"] if r["core"] == "mu4")
        self.assertEqual([v["fixed_Sylvester_determinant_mod101"] for v in mu4["values_mod101"]], [1, 80, 6, 52])

    def test_gates_and_frontier_preserved(self):
        for i in range(1, 8):
            self.assertEqual(self.report["gate_ledger"]["G"+str(i)], self.inputs["v106_route"]["gate_ledger"]["G"+str(i)])
        self.assertTrue(all(v.startswith("OPEN:") for v in self.report["gate_ledger"].values()))

    def test_no_gate_or_physical_parent_closed(self):
        row = self.report["terminal_decision"]
        self.assertTrue(row["bounded_F107_zero_slope_tail_step_completed"])
        self.assertEqual(row["closed_gates"], [])
        for key in ("Q2_solved", "Q2_excluded", "Q1_or_target_systems_solved", "theory_complete"):
            self.assertFalse(row[key])

    def test_next_obligation_is_concrete_and_retains_physics(self):
        row = self.report["next_required_action"]
        self.assertEqual(row["id"], audit.NEXT_ID)
        self.assertIn("chart-4", row["primary"])
        self.assertIn("X=1 emptiness", row["primary"])
        self.assertIn("normal-covariant", row["parallel"])

    def test_crosscheck_rejects_exclusion(self):
        bad = copy.deepcopy(self.report["q2_zero_slope_tails"])
        bad["zero_slope_tails"]["zero_slope_excluded"] = True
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
        for phrase in ("nine h-free", "1,80,6,52", "All G1-G8 remain OPEN", "not proved empty"):
            self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main()
