"""Independent checks for the V109 chart-2 unique-h helper."""
import copy
import unittest
from unittest.mock import patch

import v109_q2_chart2_unique_h_audit as audit


class TestV109Chart2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_certificate()
        cls.inputs = audit.load_inputs()

    def test_canonical(self):
        self.assertEqual(self.report["core_sha256"], audit.canonical_sha(self.report))
        audit.validate_certificate(self.report)

    def test_binds_v108_and_v105(self):
        self.assertEqual(self.report["input_core_hashes"], {k: v[1] for k, v in audit.PARENTS.items()})
        self.assertEqual(self.report["bound_v108_helper_core"], audit.PARENT_HELPER_CORE)
        self.assertEqual(self.report["bound_v105_helper_core"], audit.V105_HELPER_CORE)

    def test_reduction_identities(self):
        row = self.report["chart2_reduction_theorem"]
        self.assertEqual(row["checked_abstract_identity_residuals"], ["0"]*5)
        self.assertTrue(row["C24_vanishes_iff_mu4_vanishes_when_ell2_nonzero"])
        self.assertTrue(row["C23_vanishes_iff_mu3_vanishes_when_ell2_nonzero"])
        self.assertEqual(row["remaining_equations_after_unique_h"],
                         ["ell_3=0", "mu_4=0", "mu_3=0", "R2=0", "C21=0", "C20=0"])

    def test_recovers_parent_cores_and_nonzero_p_resultants(self):
        chart = self.report["regular_chart_2"]
        self.assertEqual(chart["recovered_ell3_core_sha256"], audit.ELL3_CORE_SHA)
        self.assertEqual(chart["recovered_mu4_core_sha256"], audit.MU4_CORE_SHA)
        self.assertEqual(chart["recovered_mu3_core_sha256"], audit.MU3_CORE_SHA)
        self.assertEqual(chart["uncleared_p_degrees"], {"ell3": 7, "R2": 35, "C21": 33, "C20": 37})
        self.assertEqual([r["R2_Res_p_against_ell3_mod101"] for r in chart["witnesses"]], [52, 66, 99, 41])
        self.assertEqual([r["C21_Res_p_against_ell3_mod101"] for r in chart["witnesses"]], [42, 9, 91, 16])
        self.assertEqual([r["C20_Res_p_against_ell3_mod101"] for r in chart["witnesses"]], [78, 60, 21, 19])
        self.assertTrue(chart["three_p_resultants_against_ell3_nonzero"])
        self.assertFalse(chart["chart_solved"])
        self.assertFalse(chart["chart_excluded"])

    def test_other_charts_untouched(self):
        row = self.report["untouched_charts"]
        self.assertFalse(row["zero_slope_excluded"])
        self.assertFalse(row["regular_chart_3_excluded"])
        self.assertFalse(row["regular_chart_4_common_zeros_decided"])
        self.assertFalse(row["Q1_advanced"])
        self.assertEqual(self.report["preserved_frontier"],
                         self.inputs["v108_route"]["q2_chart3_unique_h"]["preserved_frontier"])
        decision = self.report["terminal_decision"]
        self.assertTrue(decision["bounded_F109_chart2_unique_h_step_completed"])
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
