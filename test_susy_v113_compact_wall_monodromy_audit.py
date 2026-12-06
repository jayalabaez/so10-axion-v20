"""Regressions for the finite compact lift and the relative light calculation."""

import json
import unittest
from unittest.mock import patch

import sympy as sp

import susy_v113_compact_wall_monodromy_audit as audit


class V113CompactWallMonodromyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()
        cls.lift = cls.report["compact_classical_wall_lift"]
        cls.anomaly = cls.report["relative_ordinary_light_anomaly"]

    def test_cover_relators_use_the_original_kernel(self):
        self.assertEqual(self.lift["full_cover_power_and_relator_bits"], {
            "A4": [0, 1, 1, 1, 1, 1, 0],
            "B4": [0, 1, 0, 1, 1, 1, 1],
            "D4": [0, 0, 1, 0, 0, 0, 1],
            "BUB_inverse_V_inverse": [0] * 7,
            "BVB_inverse_U": [0, 0, 1, 0, 0, 0, 1],
            "ABA_inverse_B_inverse": [0] * 7,
        })

    def test_compensator_covers_the_frozen_flavor_sector(self):
        flavor = self.lift["flavor_checks"]
        self.assertEqual(flavor["four_orbit_block_count"], 64)
        self.assertEqual(sum(row["copies"] * row["hypermultiplets_per_copy"]
                             for row in flavor["all_H267_block_rows"]), 267)
        self.assertTrue(flavor["compensator_preserves_all_constant_modes"])

    def test_vertical_holonomies_are_independent_of_spin_gauge_and_R(self):
        probes = {row["kind"]: row for row in self.lift["flavor_checks"]["all_H267_block_rows"]
                  if row["charge_magnitude"] == 6}
        self.assertEqual(probes["line"]["Rtilde_flavor_exponent_mod4"],
                         probes["four_orbit"]["Rtilde_flavor_exponent_mod4"])
        self.assertEqual(audit.matrix(probes["four_orbit"]["D_flavor_plus"]), sp.eye(4))
        self.assertEqual(audit.matrix(probes["line"]["D_flavor_plus"]), sp.Matrix([[sp.I]]))
        self.assertTrue(self.lift["R_compensated_variant"]["independent_internal_C4_D_R"])

    def test_quarter_turn_and_marked_torsion_example(self):
        self.assertEqual(self.lift["map_on_fixed_strata"],
                         {"z00": "z00", "z11": "z11", "z10": "z01", "z01": "z10"})
        self.assertEqual(self.lift["marked_torsion_example"]["marked_normal_line_order"], 4)
        self.assertIn("product", self.lift["unmarked_geometry"])

    def test_both_lifts_preserve_the_singlet_mass_tensor(self):
        fields = self.lift["flavor_checks"]["selected_constant_mode_phases"]
        self.assertEqual(sum(fields[name]["multiplicity"] for name in ("S2", "S4", "S6")), 9)
        self.assertEqual({fields[name]["B_scalar_phase"] for name in ("Phi_plus", "Phi_minus")}, {"1"})
        self.assertEqual({fields[name]["B_scalar_phase"] for name in ("S2", "S4", "S6")}, {"I"})
        self.assertEqual({row["B_R_scalar_phase"] for row in fields.values()}, {"1"})
        for names in (("Phi_minus", "S2", "S6"), ("Phi_minus", "S4", "S4")):
            product = sp.prod(sp.sympify(fields[name]["B_scalar_phase"]) for name in names)
            self.assertEqual(str(product), self.lift["relative_wall_superspace_phases"]["B_W"])

    def test_R_compensation_has_trivial_supercharge_and_derivative_pairing(self):
        self.assertEqual(self.lift["relative_wall_superspace_phases"]["B_theta"], "I")
        self.assertFalse(self.lift["parallel_flat_supercharge_with_primitive_base_holonomy"])
        repaired = self.lift["R_compensated_variant"]
        self.assertEqual(repaired["B_R_theta"], "1")
        self.assertEqual(repaired["B_R_W"], "1")
        self.assertEqual(repaired["normal_derivative_and_hyper_pair_product"], "1")
        self.assertEqual(self.anomaly["R_compensated_D_R_relative_light_phase"], 1)

    def test_primitive_anomaly_reduces_to_one_trace_mod_four(self):
        self.assertEqual(self.anomaly["pure_linear_and_cubic_moments"], [8, 8])
        self.assertEqual(self.anomaly["Hsieh_2_31_coordinates_before_mod1"], [10, 4])
        self.assertEqual(self.anomaly["pure_C4_and_gravity_coordinates_mod1"], [0, 0])
        self.assertEqual(self.anomaly["integral_difference"], "-4c2(E3)")
        self.assertEqual(self.anomaly["instantons_bare_phase_mod4"], [2, 2])
        for row, expected in zip(self.anomaly["index_examples"], (2, 2, 0, 0), strict=True):
            self.assertEqual(row["bare_index_mod4"], expected)
            self.assertEqual((row["bare_index_mod4"] + row["inverse_response_exponent_mod4"]) % 4, 0)

    def test_torsion_lens_eta_and_characteristic_sign_agree(self):
        lens = self.anomaly["nontrivial_torsion_example"]
        self.assertEqual(lens["p1_torsion_class"], "2uv")
        self.assertEqual(lens["sphere_index_as_lens_bundle_after_t4_equals_1"], "t - 1/t")
        self.assertEqual(lens["relative_APS_eta_mod1"], "1/2")
        self.assertEqual(lens["characteristic_exponent_mod4"], 2)
        self.assertEqual(lens["relative_phase"], -1)

    def test_parent_source_pin_fails_closed(self):
        self.assertEqual(self.report["parent_core_sha256"], audit.PARENT_CORE)
        with patch.object(audit.common, "file_sha", return_value="0" * 64):
            with self.assertRaisesRegex(RuntimeError, "pinned V112 method"):
                audit.build_report()

    def test_gate_and_certificate_scope(self):
        self.assertEqual(self.report["gate_ledger"], {f"G{i}": "OPEN" for i in range(1, 9)})
        decision = self.report["terminal_decision"]
        self.assertTrue(decision["R_compensated_flat_parallel_supercharge_witness"])
        self.assertFalse(decision["full_six_dimensional_vacuum_or_anomaly_inflow_constructed"])
        self.assertFalse(decision["same_action_microscopic_parent_accepted"])
        self.assertEqual(decision["closed_gates"], [])
        self.assertEqual(self.report["core_sha256"], audit.common.canonical_sha(self.report))

    def test_written_reports_match_fresh_calculation(self):
        self.assertEqual(json.loads(audit.OUT_JSON.read_text(encoding="utf-8")), self.report)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), audit.render_markdown(self.report))


if __name__ == "__main__":
    unittest.main()
