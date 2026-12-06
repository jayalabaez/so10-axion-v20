"""Regressions for frozen wall descent, lens obstructions and the radial witness."""

import json
import unittest
from unittest.mock import patch

import susy_v116_stratum_pushforward_and_vortex_audit as audit


class V116StratumAndVortexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_strata_are_distinguished_and_both_corrected_lines_descend(self):
        strata = self.report["stratum_line_descent"]["strata"]
        for name, vacuum, line in (("z00", 3, 0), ("z11", 1, 4)):
            row = strata[name]
            self.assertEqual(row["bare_vacuum_exponent_mod8"], vacuum)
            self.assertEqual(row["R_line_power"], vacuum)
            self.assertEqual(row["corrected_isotropy_exponent_mod8"], 0)
            self.assertEqual(row["L2_isotropy_exponent_mod8"], line)
            self.assertEqual(set(row["quotient_kernel_parities"].values()), {0})

    def test_unit_thom_and_coarse_pullback_have_distinct_normalizations(self):
        response = self.report["seven_dimensional_response"]
        self.assertEqual(response["normal_degree_of_coarse_pullback"], 4)
        self.assertEqual(response["coarse_thom_pullback_coefficient_mod4"], 0)
        self.assertFalse(response["Borel_class_from_coarse_pullback"])
        self.assertFalse(response["orbifold_weighted_WCS_evaluation_identified"])
        self.assertEqual(response["split_phase_numerator"], "2*a*beta*h + 2*a*c*h")

    def test_smooth_lens_restriction_tests_both_spin_lifts(self):
        lens = self.report["smooth_finite_holonomy_test"]
        self.assertEqual([row["MM_bare_fermion_phase_exponent_mod1"] for row in lens["eta_tests"]],
                         ["1/16", "9/16"])
        self.assertEqual(lens["ordinary_wcs"]["frozen_flat_gauge_class_mod4"], [0, 0])
        self.assertEqual(lens["ordinary_wcs"]["all_possible_exponents_mod1"], ["0", "1/4", "1/2", "3/4"])
        self.assertFalse(lens["ordinary_wcs"]["any_matching_refinement"])
        self.assertEqual(lens["square_subgroup_RP7"]["bare_exponents_mod1"], ["5/8", "3/8"])
        self.assertFalse(lens["lens_is_realized_as_a_frozen_compact_torus_orbifold_family"])

    def test_unit_vortex_keeps_the_joint_driver_winding(self):
        constraints = self.report["rigid_vortex_constraints"]
        numerical = self.report["rigid_vortex_numerical_witness"]
        self.assertEqual(constraints["unit_B0_joint_winding"], [2, -2, 1, 0, 0])
        self.assertEqual(numerical["winding_vector"], constraints["unit_B0_joint_winding"])
        self.assertEqual(numerical["asymptotic_angular_gauge_fields"], [0.5, -1.5])
        self.assertEqual(len(numerical["runs"]), 3)
        for run in numerical["runs"]:
            self.assertTrue(run["converged"])
            self.assertAlmostEqual(run["dimensionless_tension"], 23.49151, places=4)
            self.assertEqual(run["collocation_relative_rms_upper_bound"], 1e-7)

    def test_bound_lineage_and_gate_scope(self):
        self.assertEqual(self.report["parent_core_sha256"], audit.PARENT_CORE)
        self.assertEqual(self.report["core_sha256"], audit.common.canonical_sha(self.report))
        self.assertEqual(self.report["gate_ledger"], {f"G{i}": "OPEN" for i in range(1, 9)})
        verdict = self.report["terminal_decision"]
        self.assertFalse(verdict["matched_inherited_fermion_phase_off_split"])
        self.assertFalse(verdict["microscopic_same_action_inflow_or_vortex_constructed"])
        self.assertEqual(verdict["closed_gates"], [])
        with patch.object(audit.common, "file_sha", return_value="0"*64):
            with self.assertRaisesRegex(RuntimeError, "pinned V115 method"):
                audit.build_report()

    def test_written_reports_match_fresh_arithmetic(self):
        self.assertEqual(json.loads(audit.OUT_JSON.read_text(encoding="utf-8")), self.report)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), audit.render_markdown(self.report))


if __name__ == "__main__":
    unittest.main()
