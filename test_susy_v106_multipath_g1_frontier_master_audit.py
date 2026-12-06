"""Frozen history and fail-closed V106 master checks."""
import copy
import json
import unittest
from unittest.mock import patch

import susy_v106_multipath_g1_frontier_master_audit as audit


class TestV106Master(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()
        cls.card = cls.report["consolidated_theory_card"]
        cls.previous = audit.load_bound(audit.PREVIOUS_PATH, audit.EXPECTED_CORES["v105_master"])
        cls.route = audit.load_bound(audit.ROUTE_PATH, audit.EXPECTED_CORES["v106_route"])

    def test_canonical_and_fresh(self):
        self.assertEqual(self.report["core_sha256"], audit.canonical_sha(self.report))
        audit.validate_report(self.report)

    def test_route_and_helper_are_identical(self):
        self.assertEqual(self.card["q2_reconstruction_charts"]["helper_core_sha256"],
                         self.route["q2_reconstruction_charts"]["core_sha256"])
        self.assertEqual(self.report["input_core_hashes"], audit.EXPECTED_CORES)

    def test_all_33_historical_rows_preserved_verbatim(self):
        self.assertEqual(self.report["route_matrix"][:-1], self.previous["route_matrix"])
        self.assertEqual(self.report["lineage"]["parent_route_matrix_sha256"], audit.canonical_sha(self.previous["route_matrix"]))

    def test_B106_is_unaccepted_ordinal34(self):
        self.assertEqual(len(self.report["route_matrix"]), 34)
        row = self.report["route_matrix"][-1]
        self.assertEqual((row["route_id"], row["ordinal"]), ("B106", 34))
        self.assertFalse(row["accepted"])
        self.assertFalse(any(r["accepted"] for r in self.report["route_matrix"]))

    def test_active_Q2_evidence_keeps_v105_and_adds_v106(self):
        old = self.card["q2_core_reduction"]
        self.assertEqual(old["corrected_determinants_mod101"], [81, 14, 16])
        self.assertFalse(old["Q2_solved"])
        self.assertFalse(old["Q2_excluded"])
        row = self.card["q2_reconstruction_charts"]
        self.assertTrue(row["ell4_genuine_linear_on_Q2"])
        self.assertEqual(row["zero_slope_p_resultant_mod101"], [1, 80, 6, 52])
        self.assertEqual(row["chart4_C43_mod101"], [81, 14, 16])
        self.assertTrue(row["zero_slope_confined_not_excluded"])
        self.assertFalse(row["Q2_solved"])
        self.assertFalse(row["Q2_excluded"])

    def test_original_rank_targets_and_normal_pair_preserved(self):
        old = self.previous["consolidated_theory_card"]
        for key in ("actual_original_MW_free_rank_bounds", "actual_original_MW_torsion_order", "conditional_unit_charge_section_height_S_F", "conditional_doubled_charge_section_height_S_F", "preserved_natural_Spin_c_normal_pair", "normal_frame_tensor_representations", "locked_parity_quantum_boundary", "target_section_jet_reduction"):
            self.assertEqual(self.card[key], old[key])
        self.assertIsNone(self.card["actual_original_MW_free_rank"])

    def test_all_gates_and_canonical_scope_preserved(self):
        self.assertEqual(set(self.report["gate_ledger"]), {"G"+str(i) for i in range(1, 9)})
        self.assertTrue(all(v.startswith("OPEN:") for v in self.report["gate_ledger"].values()))
        self.assertTrue(self.report["lineage"]["canonical_V21_gate_scope_unchanged"])
        self.assertEqual(self.report["strict_master_decision"]["closed_gates"], [])

    def test_all_current_source_pins(self):
        self.assertEqual(self.report["artifact_hashes"]["generator_sha256"], audit.file_sha(audit.ROOT/(audit.__name__+".py")))
        self.assertEqual(self.report["artifact_hashes"]["test_sha256"], audit.file_sha(audit.TEST_PATH))

    def test_no_complete_theory_section_or_empirical_claim(self):
        self.assertEqual(self.card["accepted_extension_count"], 0)
        for key in ("all_original_quartic_sections_excluded", "all_original_rational_sections_excluded", "actual_original_nonzero_section_constructed", "actual_target_sections_constructed", "experimental_confirmation"):
            self.assertFalse(self.card[key])
        self.assertFalse(self.report["strict_master_decision"]["theory_complete"])

    def test_route_decisions_sources_copied_exactly(self):
        for target, source in (("strict_master_decision", "terminal_decision"), ("cross_sector_scope_checks", "cross_sector_scope_checks"), ("primary_sources", "primary_sources"), ("gate_ledger", "gate_ledger")):
            self.assertEqual(self.report[target], self.route[source])

    def test_warm_build_rechecks_sources(self):
        real = audit.file_sha
        for name in ("susy_v105_multipath_g1_frontier_master_audit.py", "test_susy_v106_q2_reconstruction_chart_audit.py", "v106_q2_reconstruction_chart_audit.py", "test_v106_q2_reconstruction_chart_audit.py"):
            with patch.object(audit, "file_sha", side_effect=lambda p, n=name: "0"*64 if p.name == n else real(p)):
                with self.assertRaises(RuntimeError):
                    audit.build_report()

    def test_resealed_history_and_rank_promotions_rejected(self):
        for which in ("history", "rank", "point"):
            bad = copy.deepcopy(self.report)
            if which == "history":
                bad["route_matrix"][0]["accepted"] = True
            elif which == "rank":
                bad["consolidated_theory_card"]["actual_original_MW_free_rank"] = 0
            else:
                bad["consolidated_theory_card"]["actual_original_nonzero_section_constructed"] = True
            bad["core_sha256"] = audit.canonical_sha(bad)
            with self.assertRaises(RuntimeError):
                audit.validate_report(bad)

    def test_generated_json_and_readable_report_match(self):
        self.assertEqual(json.loads(audit.OUT_JSON.read_text(encoding="utf-8")), self.report)
        text = audit.render_markdown(self.report)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), text)
        for phrase in ("All 33 historical route records", "genuinely linear", "1,80,6,52", "All G1-G8 remain OPEN", "not excluded"):
            self.assertIn(phrase, text)

    def test_next_obligation_retains_remaining_charts(self):
        self.assertEqual(self.report["next_required_action"], self.route["next_required_action"])
        self.assertEqual(self.report["next_required_action"]["id"], audit.NEXT_ID)


if __name__ == "__main__":
    unittest.main()
