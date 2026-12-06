"""Regressions for the auxiliary lift and ordinary tensor obstructions."""

import json
import unittest
from unittest.mock import patch

import susy_v119_retune_and_response_compatibility_audit as audit


class V119ResponseCompatibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_full_auxiliary_pullback_has_empty_projected_vertical_kernel(self):
        data = self.report["full_auxiliary_compact_index"]
        naive = data["sign_only_projection_test"]
        self.assertEqual(naive["sphere_product_index"], -2)
        self.assertEqual(naive["relative_phase"], "-1")
        altered = data["coefficient_pullback"]
        self.assertEqual(altered["auxiliary_effective_translation_phases"], [-1, -1])
        self.assertEqual(altered["vertical_zero_mode_count"], 0)
        self.assertEqual(altered["split_relative_phase"], "1")
        self.assertFalse(data["microscopic_action_constructed"])
        self.assertIn("even", self.report["fixed_atlas_eta_deformation"]["SMW_normalization"])

    def test_even_u_relative_response_uses_the_inherited_coefficients(self):
        data = self.report["prescribed_smooth_and_split_response"]
        self.assertEqual(data["inherited_connected_Y"], ["-2*ell - 60*h**2 + lambda", "ell - 18*h**2 + lambda"])
        self.assertEqual(data["relative_Y_shift"],
                         ["-64*beta**2 - 118*beta*h + 2*beta*s", "-16*beta**2 - 37*beta*h - beta*s"])
        self.assertIn("p^3*h_bar", data["split_wall_inverse"])
        self.assertFalse(data["same_microscopic_action"])

    def test_mass_preserving_retunes_cannot_match_both_gauge_witnesses(self):
        data = self.report["same_spectrum_retune_constraints"]["joint_and_gauge_constraints"]
        rows = data["gauge_requirements_by_odd_pair_count"]
        self.assertEqual([row["lens_matches_some_integral_source_by_itself"] for row in rows],
                         [False, True, False, True])
        self.assertEqual([row["circle_matches_some_integral_source_by_itself"] for row in rows],
                         [True, False, True, False])
        self.assertFalse(data["simultaneous_gauge_matching_in_retune_class"])
        self.assertEqual(data["P_odd_odd_weight_residue_mod8"], 6)
        self.assertEqual(data["mixed_D_R_P_Klein_exponents"], ["1/4", "3/4"])
        witness = self.report["same_spectrum_retune_constraints"]["S4_counterfactual_witness"]
        self.assertEqual(witness["three_sphere_circle_index_mod4"], 0)
        self.assertEqual(witness["lens_gauge_exponents_mod1"], ["1/4", "1/4"])

    def test_both_rank_two_gram_realizations_and_source_free_index(self):
        data = self.report["tensor_lattice_and_tadpole_constraints"]["fixed_continuous_factorization"]
        self.assertEqual(data["preserved_Gram_abc"], [[8, 2, -1240], [2, -4, 176], [-1240, 176, 139712]])
        self.assertEqual(len(data["embeddings"]), 2)
        rows = self.report["source_free_index_crosscheck"]["crosscheck_against_full_APS"]
        self.assertEqual([row["weighted_Dirac_index"] for row in rows], [414, 198])
        for row in rows:
            self.assertEqual(row["source_class_coefficients"], [0, 0])
            self.assertEqual((row["fermion_phase"], row["ordinary_tensor_ratio"]), ("-1", "1"))

    def test_lineage_gate_scope_and_saved_artifacts(self):
        self.assertEqual(self.report["parent_core_sha256"], audit.PARENT_CORE)
        self.assertEqual(self.report["core_sha256"], audit.common.canonical_sha(self.report))
        self.assertEqual(self.report["gate_ledger"], {f"G{i}": "OPEN" for i in range(1, 9)})
        verdict = self.report["terminal_decision"]
        self.assertEqual(verdict["closed_gates"], [])
        self.assertFalse(verdict["arbitrary_off_split_orbifold_phase_matched"])
        self.assertFalse(verdict["same_action_microscopic_parent_accepted"])
        self.assertEqual(json.loads(audit.OUT_JSON.read_text(encoding="utf-8")), self.report)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), audit.render_markdown(self.report))
        with patch.object(audit.common, "file_sha", return_value="0"*64):
            with self.assertRaisesRegex(RuntimeError, "pinned V118 method"):
                audit.build_report()


if __name__ == "__main__":
    unittest.main()
