"""Regression and independent finite-cover checks for the V124 wall calculation."""

from fractions import Fraction
import json
import unittest
from unittest.mock import patch

import susy_v124_normal_holonomy_audit as audit


class NormalHolonomyAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_saved_artifacts_and_closed_gate_scope(self):
        saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
        self.assertEqual(self.report, saved)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), audit.render_markdown(saved))
        self.assertEqual(saved.pop("core_sha256"), audit.common.canonical_sha(saved))
        self.assertEqual(saved["gate_ledger"], {f"G{i}": "OPEN" for i in range(1, 9)})
        self.assertEqual(saved["terminal_decision"]["closed_gates"], [])

    def test_bound_parent_methods(self):
        with patch.object(audit.common, "file_sha", return_value="changed"):
            with self.assertRaisesRegex(RuntimeError, "pinned V123 source"):
                audit.load_parent()

    def test_moments_before_and_after_actual_dressing(self):
        by_corner = self.report["independent_full_trace"]["normal_linear_moments_by_physical_stratum"]
        keys = ("required_all_Weyls", "carried_by_actual_packet", "required_additional_Weyls")
        self.assertEqual([tuple(by_corner[corner][k] for k in keys) for corner in ("z00", "z11", "z10")],
                         [(3, 24, -21), (6, -12, 18), (0, -8, 8)])
        ranks = self.report["verified_additional_projected_modes"]
        self.assertEqual([ranks[key] for key in sorted(ranks)], [0, 11, 11, 12])

    def test_sector_phases_on_two_independent_detectors(self):
        parity = self.report["parity_tagged_inverse"]
        rows = parity["sectors_for_a_common_independent_M_and_sigma"]
        ordered = [rows[k] for k in sorted(rows)]
        self.assertEqual([r["common_normal_character_mod4"] for r in ordered], [0, 2, 1, 3])
        self.assertEqual([r["RP3_times_S2_eta_mod_one"] for r in ordered], ["0", "1/2", "1/4", "3/4"])
        self.assertEqual([r["C8_disk_eta_mod_one"] for r in ordered], ["0", "0", "1/2", "1/2"])

    def test_all_central_double_covers_and_two_sufficient_lifts(self):
        covers = self.report["parity_tagged_inverse"]["cover_pullbacks_of_one_generator"]
        names = ("split_trivial_extension", "double_normal", "lifted_parity_C4",
                 "double_normal_diagonal_parity", "fourth_normal", "double_normal_and_lifted_parity")
        self.assertEqual([covers[n]["order"] for n in names], [4, 2, 2, 2, 1, 1])
        for name, degree in zip(names, [4, 2, 2, 2, 1, 1], strict=True):
            self.assertEqual(Fraction(covers[name]["lens_times_unit_flux_exponent_mod_one"]).denominator,
                             degree)

    def test_signed_inverse_addition_with_zero_curvature_moments(self):
        # Tensoring (L-1)^2 (M-1)^2 with an odd parity line has zero six-form.
        # Its signed lines must preserve all finite coordinates.
        rows = [(k, nu, 0, 1, a*b) for k, a in enumerate((1, -2, 1))
                for nu, b in enumerate((1, -2, 1))]
        self.assertEqual(audit.character.spectrum_coordinates(rows), (0,)*12)


if __name__ == "__main__":
    unittest.main()
