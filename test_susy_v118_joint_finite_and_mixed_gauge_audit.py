"""Check exact joint eta, mixed gauge witnesses and saved V118 artifacts."""

import json
import unittest
from unittest.mock import patch

import sympy as sp

import susy_v118_joint_finite_and_mixed_gauge_audit as audit


class V118JointFiniteAndMixedGaugeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_joint_mixed_phase_survives_pure_axis_matching(self):
        data = self.report["joint_finite_lens_tests"]
        self.assertEqual(data["tagged_census"]["hyper_minus_vector"], [[-13, 1, -10, 1], [235, 5, 16, 9]])
        self.assertEqual(data["all_even_U_C2_exponents_mod1"], ["0", "1/2"])
        klein = data["spin_lens_restrictions"]["C2_Klein_diagonal"]
        self.assertEqual([row["mixed_exponent_mod1"] for row in klein], ["1/4", "3/4"])
        self.assertTrue(data["even_U_fails_even_after_pure_axis_responses"])

    def test_joint_smooth_inverse_is_quantized_and_split_trivial(self):
        data = self.report["joint_finite_character_and_inverse"]
        self.assertEqual(data["relative_character"], "7*w + 2*M")
        self.assertEqual(data["actual_mixed_character_order"], 4)
        self.assertEqual(data["representation_eta_character_factors"], [32, 2, 16, 8, 2])
        self.assertEqual(data["quantized_spin_filling_density"], "-3*lambda*y**2/8 - x**2*y**2/2 + 3*y**4/8")
        self.assertEqual(data["auxiliary_R_probe"]["split_equivariant_phase"], 1)

    def test_ordinary_smooth_tensor_product_obstruction(self):
        data = self.report["retuned_smooth_D_R_gauge_products"]
        self.assertEqual(data["nonliftable_flux_witness"]["fermion_phase_both_spin_lifts"], "-1")
        witness = data["circle_product_and_global_refinement_obstruction"]["three_sphere_product_witness"]
        self.assertEqual(witness["weighted_index"], 106)
        self.assertEqual(witness["fermion_phase_on_primitive_circle"], "-1")
        self.assertEqual(witness["any_integral_source_WCS_phase"], "1")

    def test_full_smooth_filling_matches_axial_and_circle_calculations(self):
        data = self.report["all_background_ordinary_smooth_index_response"]
        filling = data["spin_filling"]
        self.assertEqual(filling["cohomology_dimensions_mod2_H4_H6_H8"], [17, 46, 108])
        self.assertEqual(filling["homology_incoming_d2_rank"]+filling["homology_outgoing_d2_rank"], 46)
        self.assertEqual(filling["bordism_Omega7"], 0)
        inverse = sp.sympify(data["all_smooth_mixed_inverse"]["inverse_APS_density_I8"].replace("lambda", "lam"))
        parity = self.report["parity_external_and_split_wall"]["ordinary_smooth_P_axis_external"]
        axial = sp.sympify(parity["quantized_inverse_filling_density"].replace("lambda", "lam"))
        a, b, d, h, s1, s2, lam = sp.symbols("a b d h s1 s2 lam")
        self.assertEqual(sp.expand(inverse.subs({a: 0, b: d})-axial), 0)
        linear = -inverse.coeff(a).subs({b: 0, s1: h, s2: h**2, lam: 0})
        self.assertEqual(sp.expand(linear), sp.Rational(106, 6)*h**3)
        self.assertEqual([row["isolated_external_gauge_correction_mod1"]
                          for row in data["three_way_RP7_sign"]["phases"]], ["1/2", "1/2"])

    def test_split_parity_and_external_axial_phase(self):
        data = self.report["parity_external_and_split_wall"]
        split = data["retuned_split_joint_wall"]
        self.assertEqual(split["phase"], "-1")
        self.assertEqual(split["extra_split_D_R_P265_cross_character"], "1")
        axial = data["ordinary_smooth_P_axis_external"]
        self.assertEqual(axial["mixed_fermion_phase"], "-1")
        self.assertEqual(axial["pure_joint_inverse_phase"], "1")

    def test_lineage_gate_scope_and_artifacts(self):
        self.assertEqual(self.report["parent_core_sha256"], audit.PARENT_CORE)
        self.assertEqual(self.report["core_sha256"], audit.common.canonical_sha(self.report))
        self.assertEqual(self.report["gate_ledger"], {f"G{i}": "OPEN" for i in range(1, 9)})
        self.assertEqual(self.report["terminal_decision"]["closed_gates"], [])
        self.assertFalse(self.report["terminal_decision"]["same_action_microscopic_parent_accepted"])
        self.assertEqual(json.loads(audit.OUT_JSON.read_text(encoding="utf-8")), self.report)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), audit.render_markdown(self.report))
        with patch.object(audit.common, "file_sha", return_value="0"*64):
            with self.assertRaisesRegex(RuntimeError, "pinned V117 method"):
                audit.build_report()


if __name__ == "__main__":
    unittest.main()
