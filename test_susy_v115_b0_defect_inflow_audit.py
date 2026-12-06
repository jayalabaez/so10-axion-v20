"""Regressions for the inverse defect phase and gauge-only obstructions."""

import json
import unittest
from unittest.mock import patch

import susy_v115_b0_defect_inflow_audit as audit


class V115B0DefectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_normal_spin_root_matches_both_mass_bundles(self):
        defect = self.report["defect_symbol_and_relative_response"]
        weights = defect["normal_weights"]
        self.assertEqual(weights["left_before_normal_spin"] + weights["normal_line"],
                         weights["right_before_normal_spin"])
        self.assertEqual(weights["left_after_normal_spin"], weights["right_after_normal_spin"])
        self.assertEqual(weights["left_after_normal_spin"], -1)
        self.assertEqual(defect["existing_relative_eta"], "-xi_Z((rho^-1-1)F) mod 1")
        self.assertEqual(defect["inverse_defect_eta"], "+xi_Z((rho^-1-1)F) mod 1")

    def test_flux_and_torsion_counterexamples_have_exact_inverse(self):
        cases = self.report["exact_witnesses"]["inherited_witnesses"]
        self.assertEqual(set(cases), {
            "nonliftable_mapping_torus", "torsion_background", "Bockstein_only_background",
        })
        for result in cases.values():
            self.assertEqual(result, {"bare_phase": "-1", "inverse_phase": "-1", "product_phase": "1"})

    def test_sheet_normalization_distinguishes_two_representatives(self):
        self.assertEqual(self.report["exact_witnesses"]["two_sheet_flux_example"], {
            "eta_inverse_phase_each": "-i", "alternative_inverse_phase_each": "i", "total_phase": "-1",
        })

    def test_same_ordinary_gauge_bundle_gives_two_signs(self):
        data = self.report["inflow_obstructions"]["forgetting_weak_color"]
        self.assertEqual(data["required_inverse_phases"], ["-1", "1"])

    def test_gauge_twist_ratio_fails_composition(self):
        data = self.report["inflow_obstructions"]["induced_gauge_ratio"]
        self.assertEqual([data[key] for key in ("nu_P_a", "nu_twisted_P_a", "nu_P_2a")], ["-1", "1", "1"])
        self.assertFalse(data["identity_holds"])

    def test_local_vacua_resolve_the_color_determinant(self):
        data = self.report["stratum_sensitive_split_response"]
        self.assertEqual(data["local_rank_five_vectors"], {"z00": "E_w+E_c", "z11": "E_w+E_c^dual"})
        self.assertEqual(data["exact_relative_line"], "K_- tensor K_+^-1 = det E_c on the connected common centralizer.")
        self.assertEqual(data["central_twisted_relative_line_extra_charge_mod4"], 1)

    def test_lineage_and_scope(self):
        verdict = self.report["terminal_decision"]
        self.assertTrue(verdict["quantized_inverse_on_closed_split_backgrounds"])
        self.assertFalse(verdict["equivariant_microscopic_response_constructed"])
        self.assertFalse(verdict["same_action_microscopic_parent_accepted"])
        self.assertEqual(verdict["closed_gates"], [])
        self.assertEqual(self.report["gate_ledger"], {f"G{i}": "OPEN" for i in range(1, 9)})
        self.assertEqual(self.report["core_sha256"], audit.common.canonical_sha(self.report))
        with patch.object(audit.common, "file_sha", return_value="0"*64):
            with self.assertRaisesRegex(RuntimeError, "pinned V114 method"):
                audit.build_report()

    def test_written_reports_match_fresh_arithmetic(self):
        self.assertEqual(json.loads(audit.OUT_JSON.read_text(encoding="utf-8")), self.report)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), audit.render_markdown(self.report))


if __name__ == "__main__":
    unittest.main()
