"""Independent checks for the V107 zero-slope tail helper."""
import copy
import unittest
from unittest.mock import patch

import v107_q2_zero_slope_tail_audit as audit


class TestV107ZeroSlopeTails(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_certificate()
        cls.inputs = audit.load_inputs()

    def test_canonical(self):
        self.assertEqual(self.report["core_sha256"], audit.canonical_sha(self.report))
        audit.validate_certificate(self.report)

    def test_binds_v106_and_v105(self):
        self.assertEqual(self.report["input_core_hashes"], {k: v[1] for k, v in audit.PARENTS.items()})
        self.assertEqual(self.report["bound_v106_helper_core"], audit.PARENT_HELPER_CORE)
        self.assertEqual(self.report["bound_v105_helper_core"], audit.V105_HELPER_CORE)

    def test_linear_power_identities(self):
        row = self.report["linear_power_resultant_identities"]
        self.assertEqual(row["checked_abstract_identity_residuals"], ["0", "0", "0"])
        self.assertEqual(row["checked_degrees"], [1, 2, 3])

    def test_nine_cores_and_v106_recovery(self):
        cores = {r["id"]: r for r in self.report["zero_slope_tails"]["necessary_h_free_cores"]}
        self.assertEqual(list(cores), ["ell3", "ell2", "ell1", "ell0", "mu4", "mu3", "mu2", "mu1", "mu0"])
        parent = self.inputs["v106_route"]["q2_reconstruction_charts"]["zero_slope_chart"]["cores"]
        self.assertEqual(cores["ell3"]["core_sparse_sha256"], parent["Res_h_ell4_ell3"]["core_sparse_sha256"])
        self.assertEqual(cores["mu4"]["core_sparse_sha256"], parent["Res_h_ell4_mu4"]["core_sparse_sha256"])
        self.assertTrue(self.report["zero_slope_tails"]["recovered_v106_ell3_and_mu4_cores"])
        self.assertTrue(all(not r["constant_on_Q2"] and r["h_degree"] == 0 for r in cores.values()))

    def test_eight_nonzero_p_resultants(self):
        rows = self.report["zero_slope_tails"]["p_resultants_against_ell3"]
        self.assertEqual([r["core"] for r in rows], ["ell2", "ell1", "ell0", "mu4", "mu3", "mu2", "mu1", "mu0"])
        mu4 = next(r for r in rows if r["core"] == "mu4")
        self.assertEqual([v["fixed_Sylvester_determinant_mod101"] for v in mu4["values_mod101"]], [1, 80, 6, 52])
        self.assertTrue(self.report["zero_slope_tails"]["all_eight_p_resultants_nonzero"])
        for row in rows:
            values = [v["fixed_Sylvester_determinant_mod101"] for v in row["values_mod101"]]
            self.assertTrue(all(values))
            self.assertGreater(len(set(values)), 1)
            self.assertEqual([v["t"] for v in row["values_mod101"]], [2, 3, 5, 7])

    def test_zero_slope_confined_not_excluded(self):
        row = self.report["zero_slope_tails"]
        self.assertTrue(row["zero_slope_confined_to_common_zeros_of_nine_polynomials"])
        self.assertFalse(row["zero_slope_excluded"])
        self.assertFalse(row["any_tail_core_a_unit_on_Q2"])

    def test_other_charts_and_physics_untouched(self):
        self.assertFalse(self.report["untouched_charts"]["regular_chart_4_common_zeros_decided"])
        self.assertFalse(self.report["untouched_charts"]["Q1_advanced"])
        self.assertEqual(self.report["preserved_frontier"],
                         self.inputs["v106_route"]["q2_reconstruction_charts"]["preserved_frontier"])
        decision = self.report["terminal_decision"]
        self.assertTrue(decision["bounded_F107_zero_slope_tail_step_completed"])
        for key in ("Q2_solved", "Q2_excluded", "covariant_action_repair_constructed", "theory_complete"):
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
