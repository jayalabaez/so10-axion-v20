"""Independent checks for the V110 chart-1 unique-h helper."""
import copy
import unittest
from unittest.mock import patch

import v110_q2_chart1_unique_h_audit as audit


class TestV110Chart1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_certificate()
        cls.inputs = audit.load_inputs()

    def test_canonical(self):
        self.assertEqual(self.report["core_sha256"], audit.canonical_sha(self.report))
        audit.validate_certificate(self.report)

    def test_binds_v109_and_v105(self):
        self.assertEqual(self.report["input_core_hashes"], {k: v[1] for k, v in audit.PARENTS.items()})
        self.assertEqual(self.report["bound_v109_helper_core"], audit.PARENT_HELPER_CORE)
        self.assertEqual(self.report["bound_v105_helper_core"], audit.V105_HELPER_CORE)

    def test_reduction_identities(self):
        row = self.report["chart1_reduction_theorem"]
        self.assertEqual(row["checked_abstract_identity_residuals"], ["0"]*5)
        self.assertTrue(row["C14_vanishes_iff_mu4_vanishes_when_ell1_nonzero"])
        self.assertTrue(row["C12_vanishes_iff_mu2_vanishes_when_ell1_nonzero"])
        self.assertEqual(row["remaining_equations_after_unique_h"],
                         ["ell_3=0", "ell_2=0", "mu_4=0", "mu_3=0", "mu_2=0", "R1=0", "C10=0"])

    def test_recovers_parent_cores_and_nonzero_p_resultants(self):
        chart = self.report["regular_chart_1"]
        self.assertEqual(chart["recovered_ell3_core_sha256"], audit.ELL3_CORE_SHA)
        self.assertEqual(chart["recovered_ell2_core_sha256"], audit.ELL2_CORE_SHA)
        self.assertEqual(chart["recovered_mu2_core_sha256"], audit.MU2_CORE_SHA)
        self.assertEqual(chart["uncleared_p_degrees"], {"ell3": 7, "R1": 37, "C10": 38})
        self.assertEqual([r["R1_Res_p_against_ell3_mod101"] for r in chart["witnesses"]], [95, 29, 87, 34])
        self.assertEqual([r["C10_Res_p_against_ell3_mod101"] for r in chart["witnesses"]], [84, 20, 47, 10])
        self.assertTrue(chart["two_p_resultants_against_ell3_nonzero"])
        self.assertFalse(chart["chart_solved"])
        self.assertFalse(chart["chart_excluded"])

    def test_other_charts_untouched(self):
        row = self.report["untouched_charts"]
        self.assertFalse(row["zero_slope_excluded"])
        self.assertFalse(row["regular_chart_2_excluded"])
        self.assertFalse(row["regular_chart_0_solved_or_excluded"])
        self.assertFalse(row["Q1_advanced"])
        self.assertEqual(self.report["preserved_frontier"],
                         self.inputs["v109_route"]["q2_chart2_unique_h"]["preserved_frontier"])
        decision = self.report["terminal_decision"]
        self.assertTrue(decision["bounded_F110_chart1_unique_h_step_completed"])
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
