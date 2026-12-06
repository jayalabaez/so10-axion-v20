"""Cross-check the two marked repairs against their physical inputs."""

import json
from fractions import Fraction
from pathlib import Path
import re
import unittest
from unittest.mock import patch

import sympy as sp

import susy_v129_lift_projection_and_geometry_audit as audit


class LiftProjectionAndGeometryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_reproducible_report_and_gate_scope(self):
        saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
        self.assertEqual(saved, self.report)
        rendered = audit.render_markdown(saved)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), rendered)
        self.assertEqual(saved.pop("core_sha256"), audit.common.canonical_sha(saved))
        for name in re.findall(r"\]\(([^:)]+\.md)\)", rendered):
            self.assertTrue((Path(audit.ROOT)/name).is_file())
        self.assertEqual(saved["gate_ledger"], {f"G{i}": "OPEN" for i in range(1,9)})
        self.assertEqual(saved["terminal_decision"]["closed_gates"], [])
        self.assertFalse(saved["terminal_decision"]["absolute_microscopic_regulator_or_stabilizer_changing_interfaces_established"])

    def test_parent_input_change_is_rejected(self):
        with patch.object(audit.common, "file_sha", return_value="changed"):
            with self.assertRaisesRegex(RuntimeError, "pinned V128 source changed"):
                audit.load_parents()

    def test_root_and_gauge_obstructions_use_the_full_selected_charges(self):
        original = self.report["original_gauge_action"]
        rooted = self.report["existing_root_or_charge_retune"]
        pair = rooted["actual_packets"]["z11"]["tagged_pair_at_j_one"]
        self.assertEqual(pair["new_cover_weights"], [-1,5])
        self.assertEqual(pair["required_inverse_level_in_r"], 14)
        self.assertEqual(Fraction(pair["required_inverse_level_in_r"], 8) % 1, Fraction(3,4))
        self.assertEqual(original["neutral_operator_test"]["total_coordinates"], [0,0,0,0,1])
        target = self.report["independent_relative_gauging"]["closed_character"]["activation_bits"]
        for label, row in original["four_sectors"].items():
            self.assertEqual(row["wall_Hlambda3_bit"], target[label])
            self.assertEqual(row["H267_Hlambda3_bit"] ^ target[label], 1)

    def test_compensated_curvature_is_inherited_density(self):
        # Independently differentiate the proposed compensating five-form
        # on the affine normal-connection cylinder. This uses the actual
        # Spin-c density, rather than only the congruence of its periods.
        c,u,x,p1 = sp.symbols("c u x p1")
        old = self.report["normal_connection_geometry"]["point_formulas"]
        for site, row in self.report["combined_spin_refinement"]["sites"].items():
            P = sp.sympify(old[site]["density_P"])
            corrected = sp.sympify(row["corrected_density"]).subs(x, 2*u)
            a,b = row["chosen_coefficients"]
            transgression_derivative = u*(a*c*u+b*u**2)
            self.assertEqual(sp.expand(corrected-transgression_derivative-P), 0)
            self.assertEqual(row["residual_gL_gM_for_two_presentations_of_same_Spin_c"], [0,0])
            self.assertEqual(row["residual_gL_gM_at_fixed_tangent_spin"][1],
                             int(row["corrected_Spin_c_basis_A_Q_B_I"][-1]) % 4)

    def test_gauge_sum_with_interactions_and_an_inactive_sector(self):
        # Distinct sample amplitudes, including a kernel zero, in the four
        # flat classes. In an inactive sector no b is added.
        weights = {(0,0): Fraction(16), (1,0): Fraction(0),
                   (0,1): Fraction(11,5), (1,1): Fraction(1,3)}
        for comparison in weights:
            self.assertEqual(audit.projection.finite_integral(weights, comparison), sum(weights.values())/2)
        self.assertEqual(audit.projection.finite_integral(dict.fromkeys(weights,Fraction(1)),(0,0)),2)
        closed = self.report["independent_relative_gauging"]["closed_character"]
        self.assertEqual(closed["combined_character_including_external_inverse"], "1")

    def test_reference_choices_on_the_same_compensated_lens_family(self):
        lens = self.report["combined_spin_refinement"]["normal_reference_lens8_times_sphere"]
        others = self.report["remaining_projected_lens_modes"]
        self.assertEqual(others["sum_mod_one"], "0")
        self.assertEqual(others["named_fermions_deck_changes_mod_one"],
                         {"A0":"1/4","B0":"0","H_dC":"0","H_dSigma":"3/4",
                          "H_uA":"0","H_uB":"1/4","P_A":"3/4"})
        for name, row in lens["sectors"].items():
            self.assertEqual(row["H267_plus_active_packets_turns"], "0")
            self.assertEqual(row["option_subtracting_entire_reference_turns"], "0")
            self.assertEqual(Fraction(row["option_retaining_Q_reference_turns"]),
                             Fraction(int(name[1]),2))


if __name__ == "__main__":
    unittest.main()
