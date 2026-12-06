"""Independent checks for the V106 Q2 reconstruction-chart helper."""
import copy
import unittest
from unittest.mock import patch

import sympy as sp
import v106_q2_reconstruction_chart_audit as audit


class TestV106Q2Reconstruction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_certificate()
        cls.inputs = audit.load_inputs()

    def test_canonical(self):
        self.assertEqual(self.report["core_sha256"], audit.canonical_sha(self.report))
        audit.validate_certificate(self.report)

    def test_binds_v105_helper_and_parents(self):
        self.assertEqual(self.report["input_core_hashes"], {k: v[1] for k, v in audit.PARENTS.items()})
        self.assertEqual(self.report["bound_v105_helper_core"], audit.PARENT_HELPER_CORE)
        self.assertEqual(self.report["bound_reduced_equations_sha256"],
                         self.inputs["v105_route"]["q2_repair_full_reduction"]["bound_reduced_equations_sha256"])

    def test_ell4_is_genuine_linear_on_Q2(self):
        row = self.report["ell4_genuine_linear_on_Q2"]
        self.assertTrue(row["verified_exactly"])
        self.assertTrue(row["a4_never_zero_on_Q2"])
        self.assertEqual(row["removed_t_M_powers"], [9, 2])
        self.assertEqual(row["unit"], 4353564672)
        self.assertIn("t^9 * M^2", row["statement"])

    def test_linear_resultant_identities(self):
        self.assertEqual(self.report["linear_resultant_identities"]["checked_abstract_identity_residuals"], ["0", "0"])
        a, b, c, d, e, h = sp.symbols("a b c d e h")
        self.assertEqual(sp.expand(sp.resultant(a*h+b, c*h+d, h)-(a*d-c*b)), 0)
        self.assertEqual(sp.expand(sp.resultant(a*h+b, c*h**2+d*h+e, h)-(a*a*e-a*b*d+b*b*c)), 0)

    def test_zero_slope_p_resultant_witnesses(self):
        row = self.report["zero_slope_chart"]
        self.assertTrue(row["ell4_zero_fixes_a_unique_h_on_Q2"])
        self.assertTrue(row["a4_equals_zero_degeneracy_empty_on_Q2"])
        self.assertEqual(row["fixed_p_degrees"], [7, 12])
        self.assertEqual(row["fixed_Sylvester_size"], 19)
        self.assertEqual(row["witnesses_mod101"], [1, 80, 6, 52])
        self.assertTrue(row["p_resultant_is_nonzero_polynomial_in_t"])
        self.assertFalse(row["t_resultant_is_constant_or_monomial_in_t"])
        self.assertTrue(row["zero_slope_confined_to_proper_subvariety"])
        self.assertFalse(row["zero_slope_excluded"])
        self.assertFalse(row["remaining_ell2_ell1_ell0_and_mu3_through_mu0_imposed"])
        points = row["cores"]["p_resultant_witnesses"]
        self.assertEqual([r["t"] for r in points], [2, 3, 5, 7])
        self.assertTrue(all(r["p_degrees"] == [7, 12] for r in points))

    def test_zero_slope_cores_are_h_free(self):
        cores = self.report["zero_slope_chart"]["cores"]
        self.assertEqual(cores["Res_h_ell4_ell3"]["h_degree"], 0)
        self.assertEqual(cores["Res_h_ell4_mu4"]["h_degree"], 0)
        self.assertEqual(cores["Res_h_ell4_ell3"]["p_degree"], 7)
        self.assertEqual(cores["Res_h_ell4_mu4"]["p_degree"], 12)
        self.assertEqual(cores["Res_h_ell4_ell3"]["removed_t_M_powers"], [12, 2])
        self.assertEqual(cores["Res_h_ell4_mu4"]["removed_t_M_powers"], [18, 2])

    def test_chart4_retains_v105_C43_and_adds_three_resultants(self):
        rows = self.report["regular_chart_4"]["witnesses"]
        self.assertEqual([r["C43_Res_h_mod101"] for r in rows], [81, 14, 16])
        self.assertEqual([r["C42_Res_h_mod101"] for r in rows], [25, 24, 3])
        self.assertEqual([r["C41_Res_h_mod101"] for r in rows], [56, 89, 74])
        self.assertEqual([r["C40_Res_h_mod101"] for r in rows], [9, 49, 48])
        self.assertTrue(all(r["M_mod101"] and r["R4_h_degree"] == 4 for r in rows))
        self.assertTrue(self.report["regular_chart_4"]["four_h_resultants_are_nonzero_polynomials"])
        self.assertTrue(self.report["regular_chart_4"]["confined_to_common_zeros_of_four_projection_polynomials"])
        self.assertFalse(self.report["regular_chart_4"]["chart_solved"])
        self.assertFalse(self.report["regular_chart_4"]["chart_excluded"])

    def test_chart4_core_degrees_and_hashes(self):
        rows = {r["id"]: r for r in self.report["regular_chart_4"]["cores"]}
        self.assertEqual(rows["R4"]["h_degree"], 4)
        self.assertEqual(rows["C43"]["h_degree"], 3)
        self.assertEqual(rows["C42"]["h_degree"], 4)
        self.assertEqual(rows["C41"]["h_degree"], 4)
        self.assertEqual(rows["C40"]["h_degree"], 4)
        self.assertEqual(rows["R4"]["removed_t_M_powers"], [6, 2])
        self.assertEqual(rows["C43"]["removed_t_M_powers"], [3, 2])
        self.assertEqual(rows["R4"]["term_count"], 1815)
        self.assertEqual(rows["C43"]["term_count"], 930)
        self.assertEqual(len(rows["C43"]["core_sparse_sha256"]), 64)

    def test_other_charts_and_physics_untouched(self):
        self.assertFalse(self.report["untouched_charts"]["regular_charts_3_2_1_0_solved_or_excluded"])
        self.assertFalse(self.report["untouched_charts"]["Q1_advanced"])
        self.assertEqual(self.report["preserved_frontier"],
                         self.inputs["v105_route"]["q2_repair_full_reduction"]["preserved_frontier"])
        decision = self.report["terminal_decision"]
        self.assertTrue(decision["bounded_F106_reconstruction_chart_step_completed"])
        for key in ("Q2_solved", "Q2_excluded", "actual_nonzero_original_section_constructed",
                    "covariant_action_repair_constructed", "same_action_microscopic_parent_accepted", "theory_complete"):
            self.assertFalse(decision[key])
        self.assertEqual(decision["closed_gates"], [])

    def test_mutating_returned_certificate_does_not_mutate_cache(self):
        other = audit.build_certificate()
        other["ell4_genuine_linear_on_Q2"]["unit"] = 0
        self.assertEqual(audit.build_certificate(), self.report)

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
