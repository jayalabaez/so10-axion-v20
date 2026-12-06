"""Independent checks for the V108 chart-3 unique-h helper."""
import copy
import unittest
from unittest.mock import patch

import v108_q2_chart3_unique_h_audit as audit


class TestV108Chart3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_certificate()
        cls.inputs = audit.load_inputs()

    def test_canonical(self):
        self.assertEqual(self.report["core_sha256"], audit.canonical_sha(self.report))
        audit.validate_certificate(self.report)

    def test_binds_v107_and_v105(self):
        self.assertEqual(self.report["input_core_hashes"], {k: v[1] for k, v in audit.PARENTS.items()})
        self.assertEqual(self.report["bound_v107_helper_core"], audit.PARENT_HELPER_CORE)
        self.assertEqual(self.report["bound_v105_helper_core"], audit.V105_HELPER_CORE)

    def test_reduction_identities(self):
        row = self.report["chart3_reduction_theorem"]
        self.assertEqual(row["checked_abstract_identity_residuals"], ["0"]*6)
        self.assertTrue(row["R4_vanishes_iff_mu4_vanishes"])
        self.assertTrue(row["C42_C41_C40_automatic_when_ell4_and_mu4_vanish"])
        self.assertEqual(row["remaining_equations_after_unique_h"], ["R3=0", "C32=0", "C31=0", "C30=0"])

    def test_recovers_mu4_and_nonzero_p_resultants(self):
        chart = self.report["regular_chart_3"]
        self.assertEqual(chart["recovered_mu4_core_sha256"], audit.MU4_CORE_SHA)
        self.assertEqual(chart["uncleared_p_degrees"], {"mu4": 12, "R3": 31, "C32": 30, "C31": 31, "C30": 33})
        self.assertEqual([r["R3_Res_p_against_mu4_mod101"] for r in chart["witnesses"]], [17, 46, 3, 76])
        self.assertEqual([r["C32_Res_p_against_mu4_mod101"] for r in chart["witnesses"]], [81, 29, 100, 5])
        self.assertEqual([r["C31_Res_p_against_mu4_mod101"] for r in chart["witnesses"]], [42, 4, 71, 18])
        self.assertEqual([r["C30_Res_p_against_mu4_mod101"] for r in chart["witnesses"]], [58, 3, 34, 94])
        self.assertTrue(chart["four_p_resultants_against_mu4_nonzero"])
        self.assertFalse(chart["chart_solved"])
        self.assertFalse(chart["chart_excluded"])

    def test_other_charts_untouched(self):
        row = self.report["untouched_charts"]
        self.assertFalse(row["zero_slope_excluded"])
        self.assertFalse(row["regular_chart_4_common_zeros_decided"])
        self.assertFalse(row["Q1_advanced"])
        self.assertEqual(self.report["preserved_frontier"],
                         self.inputs["v107_route"]["q2_zero_slope_tails"]["preserved_frontier"])
        decision = self.report["terminal_decision"]
        self.assertTrue(decision["bounded_F108_chart3_unique_h_step_completed"])
        for key in ("Q2_solved", "Q2_excluded", "theory_complete"):
            self.assertFalse(decision[key])
        self.assertEqual(decision["closed_gates"], [])

    def test_warm_cache_rechecks_parent(self):
        with patch.object(audit.common, "load_bound", side_effect=RuntimeError("changed parent")):
            with self.assertRaises(RuntimeError):
                audit.build_certificate()

    def test_resealed_exclusion_rejected(self):
        bad = copy.deepcopy(self.report)
        bad["terminal_decision"]["Q2_excluded"] = True
        bad["core_sha256"] = audit.canonical_sha(bad)
        with self.assertRaises(RuntimeError):
            audit.validate_certificate(bad)


if __name__ == "__main__":
    unittest.main()
