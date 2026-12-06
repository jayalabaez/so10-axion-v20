"""Cross-check the corrected wall and the absolute phase near a Higgs zero."""

from fractions import Fraction
import json
import unittest
from unittest.mock import patch

import sympy as sp

import susy_v126_defect_line_gluing_audit as audit


class DefectLineGluingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_saved_certificate_and_gate_scope(self):
        saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
        self.assertEqual(self.report, saved)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), audit.render_markdown(saved))
        self.assertEqual(saved.pop("core_sha256"), audit.common.canonical_sha(saved))
        self.assertEqual(saved["gate_ledger"], {f"G{i}": "OPEN" for i in range(1, 9)})
        self.assertFalse(saved["terminal_decision"]["same_action_regulator_or_arbitrary_stabilizer_gluing_established"])

    def test_rejects_changed_parent(self):
        with patch.object(audit.common, "file_sha", return_value="changed"):
            with self.assertRaisesRegex(RuntimeError, "pinned V125 source changed"):
                audit.load_parents()

    def test_two_realizations_of_wall_correction(self):
        self.assertEqual(set(self.report["ordinary_inverse_minus_defect_mapping_torus_exponents"].values()),
                         {"0"})
        self.assertEqual(self.report["normalized_boundary_line_gluing"]
                         ["V121_partition_on_V125_witness_for_two_representatives"], [2, 2])
        mass = self.report["existing_mass_symbol_test"]
        self.assertEqual(mass["two_sheet_doublet_exponents_for_unit_or_scalar_minus_one"], ["0", "0"])
        self.assertEqual(mass["required_two_sheet_exponent"], "1/2")

    def test_angular_current_meridian_sign(self):
        # Local positive zero b=exp(i phi), connection d-2πi t r² dphi/(2π).
        # On the annulus ∮Gamma=2t r²-1 and h=2t r dr dphi/(2π).
        r, radius, t = sp.symbols("r radius t", positive=True)
        boundary = 2*t*radius**2-1
        smooth_bulk = sp.integrate(4*t*r, (r, 0, radius))
        self.assertEqual(boundary-smooth_bulk, -1)

    def test_dynamical_surface_modes_change_the_magnitude(self):
        rows = self.report["dynamical_surface_pair_test"]["comparison_trivial_then_primitive"]
        self.assertEqual([r["charged_kernel_complex_dimension_all_sheets"] for r in rows], [0, 4])
        self.assertEqual([r["neutral_kernel_complex_dimension_all_sheets"] for r in rows], [0, 0])
        self.assertEqual([r["free_surface_partition_vanishes_without_insertions"] for r in rows], [False, True])
        self.assertEqual([r["unchanged_finite_wall_sum"] for r in rows], ["2", "2"])

    def test_nontrivial_connected_correction(self):
        data = self.report["H267_connected_defect_transgression"]["four_sectors"]
        rows = [data[name]["bulk_defect_and_correction_variations_mod_one"] for name in sorted(data)]
        self.assertEqual(rows, [["3/8", "7/8", "1/2"], ["0"]*3, ["0"]*3, ["3/4", "7/8", "7/8"]])
        for bulk, defect, correction in rows:
            self.assertEqual((Fraction(defect)+Fraction(correction)) % 1, Fraction(bulk))

    def test_geometric_hopf_connection_conjugation(self):
        data = self.report["H267_connected_defect_transgression"]["four_sectors"]
        self.assertEqual([data[name]["S5_exponents_d_plus_and_d_minus_pi_i_theta"] for name in sorted(data)],
                         [["3/4", "1/4"], ["0", "0"], ["0", "0"], ["1/6", "5/6"]])


if __name__ == "__main__":
    unittest.main()
