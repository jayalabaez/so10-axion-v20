"""Regression checks for the spectral reduction and quotient anomaly witnesses."""

import json
import unittest
from unittest.mock import patch

import sympy as sp

import susy_v114_compensated_kk_anomaly_audit as audit


class V114CompensatedKKAnomalyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()
        cls.kernel = cls.report["smooth_zero_mode_holonomy"]
        cls.wall = cls.report["existing_wall_mass_cancellation"]
        cls.anomaly = cls.report["relative_split_fermion_anomaly"]

    def test_massive_spectrum_pairs_including_horizontal_zero_modes(self):
        spectral = self.report["split_spectral_reduction"]
        lam, mu = sp.symbols("lambda mu", real=True)
        entries = {"lambda": lam, "-lambda": -lam, "mu": mu}
        block = sp.Matrix([[entries[value] for value in row] for row in spectral["paired_block"]])
        self.assertEqual(block.subs(lam, 0).eigenvals(), {mu: 1, -mu: 1})
        self.assertEqual(block.det(), -lam**2 - mu**2)
        self.assertEqual(spectral["kernel_from_positive_vertical_modes"], 0)
        self.assertEqual(spectral["positive_mode_eta_contribution"], 0)

    def test_physical_smooth_charges_include_the_singlet_and_dual_doublets(self):
        self.assertEqual(self.kernel["nontrivial_smooth_D_R_charges"],
                         {"A0": -1, "H_uB": -1, "H_dSigma": 1})
        fields = self.kernel["charged_bulk_fields"]
        self.assertEqual(fields["H_uB"]["gauge_bundle_without_external_line"], "E_w")
        self.assertEqual(fields["H_dSigma"]["gauge_bundle_without_external_line"], "E_w^dual")
        self.assertEqual((fields["H_uB"]["external_charge"], fields["H_dSigma"]["external_charge"]), (-4, 0))
        self.assertEqual(self.kernel["D_R_neutral_H267_modes"], 11)
        self.assertEqual(self.kernel["D_R_neutral_Spin11_vector_gaugino_components"], 13)

    def test_wall_line_lifts_to_the_quotient_and_descends_in_existing_mass(self):
        line = self.wall["P_A_line"]
        self.assertEqual(line["geometric_A_isotropy"], 1)
        self.assertEqual(line["Spin11_center_action"] * line["external_minus_one_action"], 1)
        self.assertEqual(line["D_R_charge"], -self.kernel["nontrivial_smooth_D_R_charges"]["A0"])
        self.assertEqual([row["operator_id"] for row in self.wall["saved_mass_operators"]], ["V90_4", "V90_5"])
        self.assertEqual({row["D_R_superpotential_charge"] for row in self.wall["saved_mass_operators"]}, {0})

    def test_bulk_pure_anomaly_and_wall_matching(self):
        self.assertEqual(self.anomaly["bare_smooth_pure_linear_and_cubic_moments"], [-1, -1])
        self.assertEqual(self.anomaly["bare_smooth_pure_Hsieh_2_31_coordinates_mod1"], ["3/4", "1/2"])
        k3 = self.anomaly["examples"]["pure_bulk_spin_gravity"]
        self.assertEqual((k3["bare_smooth_phase"], k3["phase_with_P_A"]), (-1, 1))
        self.assertEqual(self.anomaly["wall_completed_relative_character_with_everywhere_nonzero_B0"], 1)

    def test_integral_factor_and_counterexample(self):
        self.assertEqual(self.anomaly["integral_minus_c2_of_reduced_factor"], "-6*beta*h - 2*e*h + 6*h^2")
        self.assertEqual(self.anomaly["wall_completed_order_on_general_split_quotient"], 2)
        example = self.anomaly["examples"]["nonliftable_mapping_torus"]
        self.assertEqual(example["Dirac_index_of_doublet_bundle_difference"], -2)
        self.assertEqual(example["D_R_exponent_mod4"], 2)
        self.assertEqual(example["phase_after_P_A"], -1)

    def test_torsion_lens_witnesses_agree_with_the_sign(self):
        first = self.anomaly["examples"]["torsion_background"]
        self.assertTrue(first["Phi_lines_topologically_trivial"])
        self.assertEqual(first["B0_line_c1"], "2 c1(T) (nonzero torsion)")
        second = self.anomaly["examples"]["Bockstein_only_background"]
        self.assertEqual(second["E_c"], "trivial rank three")
        self.assertEqual(second["sphere_Dirac_index_difference"], -4)
        for example in (first, second):
            self.assertEqual(example["reduced_relative_eta_mod1"], "1/2")
            self.assertEqual(example["phase_after_P_A"], -1)

    def test_pinned_lineage_and_scope(self):
        self.assertEqual(self.report["parent_core_sha256"], audit.PARENT_CORE)
        self.assertEqual(self.report["gate_ledger"], {f"G{i}": "OPEN" for i in range(1, 9)})
        verdict = self.report["terminal_decision"]
        self.assertTrue(verdict["relative_fermion_obstruction_on_general_split_quotient"])
        self.assertFalse(verdict["local_or_quotient_inflow_constructed"])
        self.assertFalse(verdict["same_action_microscopic_parent_accepted"])
        self.assertEqual(verdict["closed_gates"], [])
        self.assertEqual(self.report["core_sha256"], audit.common.canonical_sha(self.report))
        with patch.object(audit.common, "file_sha", return_value="0" * 64):
            with self.assertRaisesRegex(RuntimeError, "pinned V113 method"):
                audit.build_report()

    def test_written_reports_match_the_calculation(self):
        self.assertEqual(json.loads(audit.OUT_JSON.read_text(encoding="utf-8")), self.report)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), audit.render_markdown(self.report))


if __name__ == "__main__":
    unittest.main()
