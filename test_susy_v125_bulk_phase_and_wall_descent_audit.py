"""Cross-check the bulk, sign-lift and boundary statements in the saved V125 report."""

from fractions import Fraction
import json
import unittest
from unittest.mock import patch

import susy_v125_bulk_phase_and_wall_descent_audit as audit


class BulkWallDescentAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_frozen_certificate_and_scope(self):
        saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
        self.assertEqual(self.report, saved)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), audit.render_markdown(saved))
        self.assertEqual(saved.pop("core_sha256"), audit.common.canonical_sha(saved))
        self.assertEqual(saved["gate_ledger"], {f"G{i}": "OPEN" for i in range(1, 9)})
        self.assertEqual(saved["terminal_decision"]["closed_gates"], [])

    def test_rejects_altered_v124_source(self):
        with patch.object(audit.common, "file_sha", return_value="changed"):
            with self.assertRaisesRegex(RuntimeError, "pinned V124 file changed"):
                audit.load_parents()

    def test_bulk_and_wall_ratios(self):
        report = self.report["wall_coboundary_and_descent_test"]
        rows = [report["four_sectors"][k] for k in sorted(report["four_sectors"])]
        self.assertEqual([r["z11_activation_bit"] for r in rows], [0, 1, 1, 0])
        self.assertEqual([r["H267_spin_double_ratio_plus_inverse_mod4"] for r in rows], [0]*4)
        self.assertEqual([r["retuned_root_sum_at_effective_parity_zero_lambda_trivial_or_primitive"]
                          for r in rows], [["2", "2"], ["2", "0"], ["2", "0"], ["2", "2"]])
        self.assertEqual(report["five_simplex_cup_coboundary_cases"], 480)

    def test_four_dimensional_partition_depends_on_cubic_source(self):
        for parity in (0, 1):
            for lam in (0, 1):
                unmodified = audit.descent.root_sum_on_rp3_circle(0, parity, lam)
                self.assertEqual(unmodified, 2 if parity == 0 else 0)
                modified = audit.descent.root_sum_on_rp3_circle(1, parity, lam)
                self.assertEqual(modified, 2 if parity == lam else 0)

    def test_double_ratio_on_absolute_round_benchmark(self):
        rd = self.report["round_product_benchmark"]["four_sector_absolute_free_operator_subtotals"]
        field = "adding_covariant_PA_mod_one"
        for name in sorted(rd["trivial"]["sectors"]):
            baseline = Fraction(rd["trivial"]["sectors"][name][field])
            uniform = Fraction(rd["uniform_smooth_spin"]["sectors"][name][field])
            paired = Fraction(rd["matched_normal_and_R"]["sectors"][name][field])
            self.assertEqual((uniform-baseline) % 1, 0)
            self.assertEqual((paired-baseline) % 1, Fraction(1, 4))


if __name__ == "__main__":
    unittest.main()
