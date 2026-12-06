"""Regression checks for the normal-jet screen and reduced wall representation."""

import json
import unittest
from unittest.mock import patch

import sympy as sp

import susy_v112_diagonal_wall_mass_covariance_audit as audit


class V112DiagonalWallMassTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()
        cls.group = cls.report["diagonal_wall_group"]
        cls.screen = cls.report["normal_derivative_screen"]

    def test_holomorphic_jet_is_inverse_rotation_eigenspace(self):
        scalar = sp.diag(1, sp.I, -1, -sp.I)
        self.assertEqual(audit.first_jet_projector(scalar, 4), sp.diag(0, 0, 0, 1))
        self.assertEqual(audit.first_jet_projector(scalar**2, 2), sp.diag(0, 1, 0, 1))
        self.assertEqual(audit.first_jet_projector(sp.eye(3), 4), sp.zeros(3))

    def test_h267_invariant_jet_census_and_parity_even_R_charge(self):
        singlets = self.screen["H267"]
        self.assertEqual(singlets["first_jet_dimensions_at_each_stratum_by_P265"], {
            "z00": {"even": 2, "odd": 137}, "z11": {"even": 2, "odd": 137},
            "z10": {"even": 2, "odd": 265}, "z01": {"even": 2, "odd": 265},
        })
        self.assertEqual(singlets["frozen_singlet_zero_modes_annihilated"], 11)
        self.assertEqual({row["Rtilde_charge"] for row in singlets["P_even_first_jets"]}, {2})
        self.assertEqual({row["signed_charge"] for row in singlets["P_even_first_jets"]}, {-8, 8})

    def test_H3_singlet_jet_phases_and_charge_mismatch(self):
        rows = self.screen["SM_singlet_H3_jets"]
        self.assertEqual([(r["species"], r["side"], r["Rtilde_charge"], r["signed_external_charge"])
                          for r in rows], [("A", "plus", 0, 6), ("B", "minus", 2, -4), ("C", "plus", 0, 6)])
        self.assertEqual(rows[2]["strata"], ["z10", "z01"])
        self.assertTrue(all(r["Rtilde_charge"] != 0 or r["signed_external_charge"] % 4 for r in rows))
        self.assertEqual(self.screen["direct_derivative_mass_rank_on_frozen_zero_modes"], 0)
        self.assertFalse(self.screen["any_single_hyper_jet_with_neutral_VEV_dressing_passes"])

    def test_spin_c_projection_and_odd_mass_determinant(self):
        proof = self.report["odd_rank_global_spin_condition"]
        self.assertEqual(proof["kernel_tangent_and_theta_phase_signs"], [[1, 1], [1, 1], [0, 0]])
        cases = proof["odd_rank_cases"]
        self.assertEqual([item["rank"] for item in cases], [3, 9])
        self.assertEqual(cases[0]["root"], "det(E_3) tensor W^(-1)")
        self.assertEqual(cases[1]["root"], "det(E_9) tensor W^(-4)")
        self.assertEqual(proof["nonspin_test_wall"]["S4_mass_determinant_Chern_class"], "3H")
        self.assertFalse(proof["nonspin_test_wall"]["everywhere_invertible_mass_possible"])

    def test_diagonal_group_endpoint_and_only_gauge_kernel(self):
        self.assertEqual(self.group["circle_lift_endpoint_KN_KS"], [0, 1, 0, 1, 1, 1, 1])
        self.assertEqual(self.group["A_fourth_power_before_quotient"], [0, 1, 1, 1, 1, 1, 0])
        self.assertEqual(self.group["A_nonscalar_powers_on_bound_four_orbit"], [True, True, True])
        self.assertEqual(self.group["restricted_kernel"], [[0]*7, [0, 0, 1, 0, 0, 0, 1]])

    def test_written_circle_weights_and_selected_mass_phases(self):
        action = self.group["mass_bundle_action"]
        self.assertEqual(len(action["all_18_component_circle_rows"]), 18)
        self.assertTrue(all(row["diagonal_weight"] == row["required_weight"]
                            for row in action["all_18_component_circle_rows"]))
        weights = action["diag_weights"]
        self.assertEqual([weights[name] for name in audit.driver.VEVS], [0]*5)
        self.assertEqual([weights[name] for name in audit.SINGLET_ORDER], [1]*3)
        self.assertEqual((weights["theta"], weights["W"]), (1, 2))
        self.assertEqual(action["Rtilde_theta_W_phases"], ["I", "-1"])
        self.assertEqual(action["continuous_external_charges"], {"Phi_-": -8, "S2": 2, "S4": 4, "S6": 6})

    def test_square_compact_gluing_uses_all_four_rotations(self):
        gluing = self.report["frozen_square_gluing"]
        self.assertEqual(len(gluing["all_rotation_and_twist_checks"]), 16)
        self.assertEqual(gluing["allowed_rotation_and_twist_powers"], [[k, k] for k in range(4)])
        self.assertFalse(gluing["more_general_compact_gluing_constructed"])

    def test_rigid_vacuum_nonzero_symbolic_mass_and_gauge_kernel(self):
        vacuum = self.report["rigid_zero_mode_vacuum"]
        self.assertEqual(vacuum["driver_Jacobian_rank"], 3)
        self.assertEqual(vacuum["complexified_gauge_kernel_dimension"], 2)
        self.assertEqual(vacuum["finite_stabilizer_order_in_saved_group"], 16)
        self.assertEqual(vacuum["singlet_mass_rank"], 9)
        self.assertEqual(vacuum["singlet_mass_determinant_identity_normalized_couplings"], "-phi_minus**9")
        m, A, B = sp.symbols("m A B")
        f = sp.sympify(vacuum["positive_D_flat_radial_equation"], locals={"m": m, "A": A, "B": B})
        # m=2, |Phi_+|=1 and |B0|^2=6 solve the original D equation.
        self.assertEqual(f.subs({m: 2, A: 2, B: 12}), 0)
        self.assertEqual(8*(1**2-2**2)+4*6, 0)

    def test_mixed_anomaly_is_not_a_single_spin11_trace(self):
        anomaly = self.report["conditional_mixed_anomaly"]
        self.assertEqual(anomaly["bare_light_spectrum_coefficients"], [6, 2])
        self.assertEqual(anomaly["Spin11_vector_trace_restriction_indices"], [2, 2])
        self.assertEqual(anomaly["mixed_coefficient_difference"], 4)
        self.assertEqual(anomaly["required_nonuniversal_contribution_color_minus_weak"], -4)
        self.assertFalse(anomaly["single_universal_Spin11_trace_can_cancel_both"])

    def test_source_binding_and_gate_scope(self):
        self.assertEqual(self.report["input_core_hashes"]["v103_route"], audit.PARENT_CORE)
        self.assertEqual(self.report["core_sha256"], audit.common.canonical_sha(self.report))
        self.assertEqual(set(self.report["gate_ledger"].values()), {"OPEN"})
        self.assertEqual(len(self.report["gate_ledger"]), 8)
        decision = self.report["terminal_decision"]
        self.assertTrue(decision["reduced_classical_z00_singlet_wall_action_constructed"])
        self.assertFalse(decision["same_action_microscopic_parent_accepted"])
        self.assertFalse(decision["full_quantum_anomaly_cancelled"])
        self.assertEqual(decision["closed_gates"], [])
        with patch.object(audit.common, "file_sha", return_value="0"*64):
            with self.assertRaisesRegex(RuntimeError, "frozen V103 source"):
                audit.build_report()

    def test_written_reports_match_fresh_calculation(self):
        self.assertEqual(json.loads(audit.OUT_JSON.read_text(encoding="utf-8")), self.report)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), audit.render_markdown(self.report))


if __name__ == "__main__":
    unittest.main()
