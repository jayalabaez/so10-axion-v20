import json
import re
import unittest

import susy_v132_bulk_sign_and_fibre_viability_audit as audit


class BulkSignAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_source_hashes_saved_reports_and_links(self):
        saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
        self.assertEqual(saved,self.report)
        document = audit.OUT_MD.read_text(encoding="utf-8")
        self.assertEqual(document,audit.render_markdown(saved))
        self.assertEqual(saved.pop("core_sha256"),audit.common.canonical_sha(saved))
        self.assertEqual(len(saved["artifact_hashes"]),10)
        for link in re.findall(r"\]\(([^)]+\.md)\)",document):
            self.assertTrue((audit.ROOT/link).is_file())

    def test_independent_sign_and_current_calculations_agree(self):
        bulk = self.report["bulk_and_fibre"]["perturbative_calibration"]
        self.assertEqual(bulk["hyper_minus_vector_index_and_gravity"],bulk["half_tensor_square_by_sign"]["plus_b"])
        self.assertNotEqual(bulk["hyper_minus_vector_index_and_gravity"],bulk["half_tensor_square_by_sign"]["minus_b"])
        corrected = self.report["corrected_lens"]
        self.assertEqual(corrected["smooth_Y_in_V131_coordinates"],[[4,0,0,0],[6,1,0,0]])
        for row in corrected["smooth_phase_on_complete_current"].values():
            self.assertEqual(row["raw_reference"],row["external_determinant"])
            self.assertEqual(row["weak_determinant"],"0")

    def test_effective_phases_do_not_supply_a_geometric_source(self):
        phase = self.report["effective_string_phase"]
        rows = phase["fixed_points"]["aligned_plus_b"]
        self.assertEqual([rows[s]["relative_lens_turns"] for s in ("z00","z11","z10_z01")],["1/2","0","1/2"])
        magnetic = phase["geometric_magnetic_source_test"]
        self.assertNotIn(magnetic["required_transverse_current_at_z00"],magnetic["ordinary_quarter_turn_pullback_image_in_Z8"])
        self.assertEqual(self.report["gate_ledger"],{"G"+str(i):"OPEN" for i in range(1,9)})

    def test_current_algebra_and_compactification_have_distinct_outcomes(self):
        fibre = self.report["bulk_and_fibre"]
        self.assertEqual(fibre["positive_current_sector"]["level"],148)
        bounds = fibre["smooth_heterotic_bundle_tests"]["spin32"]
        self.assertGreater(bounds["charge6_singlet_lower_bound"],bounds["available_charge6_singlets"])
        for h,lower in (("37",[5,26]),("148",[23,122])):
            route = self.report["height_and_geometry"]["fibre_slice_results"][h]
            self.assertEqual(route["conditional_global_F4_bounds"]["primitive_scale_divisor_lower_bounds_S_F"],lower)


if __name__ == "__main__":
    unittest.main()
