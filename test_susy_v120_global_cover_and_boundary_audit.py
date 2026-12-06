"""Verify the V120 relative anomaly calculations and their stated scope."""

from fractions import Fraction
import json
import unittest
from unittest.mock import patch

import sympy as sp

import susy_v120_global_cover_and_boundary_audit as audit


class V120GlobalCoverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_frozen_files_match_recomputation(self):
        frozen = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
        self.assertEqual(frozen, self.report)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), audit.render_markdown(frozen))
        core = frozen.pop("core_sha256")
        self.assertEqual(audit.common.canonical_sha(frozen), core)
        self.assertEqual(frozen["parent_core_sha256"], audit.PARENT_CORE)

    def test_modified_v119_method_rejected(self):
        with patch.object(audit.common, "file_sha", return_value="altered"):
            with self.assertRaisesRegex(RuntimeError, "pinned V119 method changed"):
                audit.load_inputs()

    def test_exact_determinant_comparison_and_tensor_cup(self):
        data = self.report["determinant_reduction"]
        self.assertTrue(data["bare_fermion_phase_equals_same_determinant_reference"])
        self.assertEqual(data["inherited_even_U"]["relative_phase"], "1")
        quotient = sp.sympify(data["integral_boundary_factor_of_four_a"])
        a, h, k, half_lambda = sp.symbols("a h k half_lambda")
        self.assertEqual(quotient.subs({a: 0, k: 1, sp.Symbol("d"): 0}),
                         sp.expand(half_lambda + 11*h*h - ((h+2)**3-h**3)/2))

    def test_cover_filling_and_two_independent_residual_checks(self):
        cover = self.report["minimal_product_cover"]
        self.assertEqual(cover["cover"]["central_kernel_invariant_factors"], [4, 8])
        ahss = cover["cover_compatible_spin_filling"]
        self.assertEqual(ahss["mod2_dimensions_H4_H6_H8"], [17, 46, 108])
        self.assertEqual(ahss["AHSS_incoming_d2_rank"] + ahss["AHSS_outgoing_d2_rank"], 46)
        factors = cover["smooth_relative_index"]["multiples_by_flat_factor_after_Wu"]
        for terms, order in zip(factors.values(), (4, 16), strict=True):
            self.assertTrue(terms)
            self.assertTrue(all(c % order == 0 for c in terms))
        check = self.report["independent_determinant_cover_check"]["monomials_annihilated"]
        self.assertTrue(all(n > 0 for n in check.values()))

    def test_product_cover_minimality_and_higher_extension_bounds(self):
        bounds = self.report["minimal_product_cover"]["minimality_within_product_ansatz"]
        self.assertTrue(bounds["connected_root_degree_must_be_multiple_of_four"])
        self.assertEqual(bounds["parity_lens_third_multiple_exponents_mod1_up_to_orientation"],
                         {"4": "3/4", "8": "1/2"})
        data = self.report["extension_obstructions"]
        finite = data["ordinary_finite_extensions_over_fixed_connected_group"]
        self.assertEqual(Fraction(finite["inherited_circle_exponent_mod1"]), Fraction(1, 2))
        higher = data["one_stage_parity_postnikov_extensions"]
        self.assertEqual(higher["pure_parity_lens_exponents_mod1"], ["1/4", "3/4"])
        self.assertFalse(higher["pullback_trivializes_inherited_response"])

    def test_split_weighted_lift_count(self):
        lift = self.report["lift_groupoid_and_split_sector"]
        self.assertFalse(lift["Wall_witness_lifts"])
        self.assertFalse(lift["RP7_parity_witness_lifts"])
        self.assertEqual(lift["ordinary_six_dimensional_relative_theory"]["empty_lift_sum"], "0")
        split = lift["split_cochain_descent"]
        self.assertEqual(split["weighted_T4_trivial"], str(32**3))
        self.assertEqual(split["weighted_T4_nontrivial_color_character"], "0")

    def test_reconstructed_spectrum_and_original_ordinary_phase(self):
        data = self.report["empty_orbit_reconstruction"]
        self.assertEqual(len(data["replacement_orbits"]), 7)
        self.assertEqual(data["same_H_V_T"], [300, 56, 1])
        self.assertEqual(data["remaining_H267_parity_odd_count"], 240)
        self.assertTrue(data["split_four_dimensional_zero_modes_preserved"])
        self.assertTrue(data["unchanged_geometric_cyclic_traces_at_all_four_strata"])
        self.assertEqual(data["pure_finite_index"]["vanishing_residues"], [0] * 5)
        mixed = data["gauge_dependent_index"]
        hnf = sp.Matrix(mixed["relation_lattice_hermite_columns_in_basis"]).T
        self.assertEqual(hnf * sp.Matrix(mixed["coordinates_in_relation_lattice"]),
                         sp.Matrix(mixed["coefficient_vector"]))
        self.assertEqual(data["relative_ordinary_smooth_anomaly_phase"], "1")

    def test_reconstructed_wall_obstruction_and_refined_local_shift(self):
        wall = self.report["reconstructed_wall_checks"]
        self.assertEqual(wall["split_witness_phase_after_reconstruction"], "-1")
        ap = wall["conditional_AP_diagonal_isotropy"]
        self.assertEqual(ap["signed_sum_over_P_odd_lines"], 3)
        self.assertEqual(ap["change_in_pure_normal_polynomial_coefficients_at_z00"],
                         {"x3": "-11/32", "x_p1T4": "-1/32"})

    def test_original_gate_scope_retained(self):
        decision = self.report["terminal_decision"]
        self.assertTrue(decision["ordinary_relative_anomaly_vanishes_on_cover"])
        self.assertTrue(decision["displayed_split_relative_anomaly_vanishes_on_cover"])
        self.assertFalse(decision["cover_preserves_original_background_category"])
        self.assertTrue(decision["reconstruction_trivializes_original_ordinary_relative_anomaly"])
        self.assertFalse(decision["reconstruction_trivializes_inherited_basic_split_character"])
        self.assertFalse(decision["same_action_microscopic_parent_accepted"])
        self.assertFalse(decision["arbitrary_nonsplit_equivariant_anomaly_evaluated"])
        self.assertEqual(decision["closed_gates"], [])
        self.assertEqual(self.report["gate_ledger"], {f"G{i}": "OPEN" for i in range(1, 9)})


if __name__ == "__main__":
    unittest.main()
