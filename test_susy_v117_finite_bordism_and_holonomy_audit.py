"""Regressions for finite detection, the inverse and the retuned lift."""

import json
import unittest
from fractions import Fraction
from unittest.mock import patch

import susy_v117_finite_bordism_and_holonomy_audit as audit


class V117FiniteBordismTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_eta_coordinates_reach_the_AHSS_bound(self):
        data = self.report["ordinary_spin_C4_bordism"]
        self.assertEqual(data["eta_image_size"], 64)
        self.assertEqual(data["eta_image_size"], data["upper_bound"])
        self.assertEqual(data["group_invariant_factors"], [2, 32])
        self.assertEqual(data["order_two_generator_numerators_over_32"], [0, 16])
        self.assertEqual(data["frozen_fermion_coordinates_on_A_and_delta"], ["1/16", "0"])
        self.assertEqual(data["frozen_character_as_multiple_of_xi_rho"], 6)
        self.assertEqual(data["order_modulo_even_U_WCS"], 4)

    def test_quantized_inverse_and_split_translation(self):
        data = self.report["frozen_branch_inverse_response"]
        self.assertEqual(data["spin_BU1_bordism_degree_seven"], 0)
        self.assertEqual(data["virtual_real_probe_complex_weights"], [-16, 5, 6, 5])
        self.assertEqual(set(data["kernel_sign_parities"].values()), {0})
        self.assertEqual(data["epsilon_space_group_character"], {"U": -1, "V": -1, "A": 1, "B_R": 1})
        self.assertEqual(data["split_equivariant_inverse_phase"], 1)
        self.assertFalse(data["same_action_microscopic_implementation"])

    def test_cyclic_extension_leaves_the_split_flux_obstruction(self):
        data = self.report["cyclic_extension_test"]
        self.assertEqual(data["minimal_cyclic_extension_order"], 32)
        lenses = data["lens_inverse_exponents_up_to_linking_orientation"]
        self.assertEqual(lenses, {"8": "3/4", "16": "1/2", "32": "0"})
        self.assertEqual(data["split_wall_flux_sign_after_extension"], "-1")

    def test_retune_preserves_the_written_sector_and_kills_both_generators(self):
        data = self.report["retuned_same_spectrum_branch"]
        self.assertEqual(data["H_V_T"], [300, 56, 1])
        self.assertEqual(data["protected_constant_modes"], 11)
        self.assertEqual(data["unchanged_P265_odd_hypers"], 265)
        self.assertEqual(data["hyper_weights"], [248, 11, 26, 15])
        self.assertEqual(data["odd_and_charge_two_difference"], [16, 6])
        self.assertEqual(set(data["changed_single_copies"]), {"S2", "S6", "q0_four_orbit"})
        self.assertTrue(all(row["updated_space_group_relators_verified"]
                            for row in data["changed_single_copies"].values()))
        self.assertTrue(all(Fraction(row["MM_bare_fermion_phase_exponent_mod1"]) == 0
                            for row in data["lens_eta_tests"]))

    def test_retune_removes_only_the_split_Bockstein_term(self):
        data = self.report["retuned_same_spectrum_branch"]["split_pair_correction"]
        wall = self.report["retuned_wall_response"]
        self.assertEqual(data["degree_four_minus_c2"], "6*beta*h + 2*h**2")
        self.assertEqual(data["total_retuned_sign"], wall["split_inverse"])
        self.assertEqual(wall["old_Bockstein_only_witness"], "1")
        self.assertEqual(wall["original_flux_witness"], "-1")

    def test_lineage_scope_and_saved_reports(self):
        self.assertEqual(self.report["parent_core_sha256"], audit.PARENT_CORE)
        self.assertEqual(self.report["core_sha256"], audit.common.canonical_sha(self.report))
        self.assertEqual(self.report["gate_ledger"], {f"G{i}": "OPEN" for i in range(1, 9)})
        self.assertEqual(self.report["terminal_decision"]["closed_gates"], [])
        self.assertFalse(self.report["terminal_decision"]["full_mixed_background_anomaly_matched"])
        self.assertEqual(json.loads(audit.OUT_JSON.read_text(encoding="utf-8")), self.report)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), audit.render_markdown(self.report))
        with patch.object(audit.common, "file_sha", return_value="0"*64):
            with self.assertRaisesRegex(RuntimeError, "pinned V116 method"):
                audit.build_report()


if __name__ == "__main__":
    unittest.main()
