"""Frozen history and fail-closed V107 master checks."""
import copy
import json
import unittest
from unittest.mock import patch

import susy_v107_multipath_g1_frontier_master_audit as audit


class TestV107Master(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()
        cls.card = cls.report["consolidated_theory_card"]
        cls.previous = audit.load_bound(audit.PREVIOUS_PATH, audit.EXPECTED_CORES["v106_master"])
        cls.route = audit.load_bound(audit.ROUTE_PATH, audit.EXPECTED_CORES["v107_route"])

    def test_canonical_and_fresh(self):
        self.assertEqual(self.report["core_sha256"], audit.canonical_sha(self.report))
        audit.validate_report(self.report)

    def test_all_34_historical_rows_preserved_verbatim(self):
        self.assertEqual(self.report["route_matrix"][:-1], self.previous["route_matrix"])
        self.assertEqual(self.report["lineage"]["parent_route_matrix_sha256"], audit.canonical_sha(self.previous["route_matrix"]))

    def test_B107_is_unaccepted_ordinal35(self):
        self.assertEqual(len(self.report["route_matrix"]), 35)
        row = self.report["route_matrix"][-1]
        self.assertEqual((row["route_id"], row["ordinal"]), ("B107", 35))
        self.assertFalse(row["accepted"])
        self.assertFalse(any(r["accepted"] for r in self.report["route_matrix"]))

    def test_tail_card_keeps_v106_and_adds_v107(self):
        old = self.card["q2_reconstruction_charts"]
        self.assertTrue(old["ell4_genuine_linear_on_Q2"])
        self.assertFalse(old["Q2_excluded"])
        row = self.card["q2_zero_slope_tails"]
        self.assertTrue(row["nine_h_free_cores"])
        self.assertTrue(row["eight_p_resultants_against_ell3"])
        self.assertTrue(row["v106_ell3_mu4_recovered"])
        self.assertTrue(row["zero_slope_confined_not_excluded"])
        self.assertFalse(row["Q2_solved"])
        self.assertFalse(row["Q2_excluded"])

    def test_original_rank_targets_preserved(self):
        old = self.previous["consolidated_theory_card"]
        for key in ("actual_original_MW_free_rank_bounds", "actual_original_MW_torsion_order", "preserved_natural_Spin_c_normal_pair"):
            self.assertEqual(self.card[key], old[key])
        self.assertIsNone(self.card["actual_original_MW_free_rank"])

    def test_all_gates_and_canonical_scope_preserved(self):
        self.assertTrue(all(v.startswith("OPEN:") for v in self.report["gate_ledger"].values()))
        self.assertTrue(self.report["lineage"]["canonical_V21_gate_scope_unchanged"])
        self.assertEqual(self.report["strict_master_decision"]["closed_gates"], [])
        self.assertFalse(self.report["strict_master_decision"]["theory_complete"])

    def test_all_current_source_pins(self):
        self.assertEqual(self.report["artifact_hashes"]["generator_sha256"], audit.file_sha(audit.ROOT/(audit.__name__+".py")))
        self.assertEqual(self.report["artifact_hashes"]["test_sha256"], audit.file_sha(audit.TEST_PATH))

    def test_warm_build_rechecks_sources(self):
        real = audit.file_sha
        for name in ("susy_v106_multipath_g1_frontier_master_audit.py", "v107_q2_zero_slope_tail_audit.py", "test_v107_q2_zero_slope_tail_audit.py"):
            with patch.object(audit, "file_sha", side_effect=lambda p, n=name: "0"*64 if p.name == n else real(p)):
                with self.assertRaises(RuntimeError):
                    audit.build_report()

    def test_resealed_history_rejected(self):
        bad = copy.deepcopy(self.report)
        bad["route_matrix"][0]["accepted"] = True
        bad["core_sha256"] = audit.canonical_sha(bad)
        with self.assertRaises(RuntimeError):
            audit.validate_report(bad)

    def test_generated_json_and_readable_report_match(self):
        self.assertEqual(json.loads(audit.OUT_JSON.read_text(encoding="utf-8")), self.report)
        text = audit.render_markdown(self.report)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), text)
        for phrase in ("All 34 historical route records", "nine h-free", "1,80,6,52", "All G1-G8 remain OPEN"):
            self.assertIn(phrase, text)

    def test_next_obligation(self):
        self.assertEqual(self.report["next_required_action"], self.route["next_required_action"])
        self.assertEqual(self.report["next_required_action"]["id"], audit.NEXT_ID)


if __name__ == "__main__":
    unittest.main()
