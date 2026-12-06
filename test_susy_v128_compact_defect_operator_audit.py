"""Cross-check the compact flux certificate and physical trace interpretation."""

from fractions import Fraction
from itertools import product
import json
import unittest
from unittest.mock import patch

import susy_v128_compact_defect_operator_audit as audit


class CompactDefectAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_saved_reproducibility_and_gate_scope(self):
        saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
        self.assertEqual(self.report, saved)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), audit.render_markdown(saved))
        self.assertEqual(saved.pop("core_sha256"), audit.common.canonical_sha(saved))
        self.assertEqual(saved["gate_ledger"], {f"G{i}": "OPEN" for i in range(1, 9)})
        self.assertFalse(saved["terminal_decision"]["original_spin_lift_or_full_microscopic_action_derived"])
        self.assertEqual(saved["terminal_decision"]["closed_gates"], [])

    def test_frozen_parent_file_drift_is_rejected(self):
        with patch.object(audit.common, "file_sha", return_value="altered"):
            with self.assertRaisesRegex(RuntimeError, "pinned V127 source changed"):
                audit.load_parents()

    def test_independent_index_determinations_and_flux_parity(self):
        coupled = self.report["compact_operator"]
        split = self.report["separated_zeros"]["flux_examples"]
        extension = self.report["finite_symmetry_extension"]
        for n, key in ((1, "sphere_unit_flux"), (2, "sphere_even_flux")):
            comparison = self.report["flux_crosschecks"][str(n)]
            self.assertEqual(coupled[key]["locked_positive_scale_ker_coker"],
                             split[str(n)]["exact_kernel_cokernel"])
            self.assertEqual(comparison["net_complex_chiral_modes"], 2*n)
            self.assertEqual(comparison["original_T2_wall_root_weight"],
                             extension["inherited_V121_four_wall_root_on_T2_x_S2_by_flux"][str(n)])
            residual = Fraction(comparison["round_closed_relative_eta_mod_one"])
            self.assertEqual((-1)**int(2*residual), extension["RP3_primitive_sign_by_flux_n_0_1_2"][n])
        torus = coupled["even_flux_torus_rows"]
        self.assertEqual([r["complex_zero_modes_of_chiral_wall_operator"] for r in torus], [0, 4])
        self.assertEqual(self.report["thermal_trace"]["number_of_complex_zero_oscillators"],
                         torus[1]["complex_zero_modes_of_chiral_wall_operator"])

    def test_interacting_trace_twist_by_direct_state_sum(self):
        even = odd = Fraction(0)
        for state in product((0, 1), repeat=4):
            j = sum(state)
            weight = Fraction(1, 2**(j*(j-1)//2))
            if j % 2:
                odd += weight
            else:
                even += weight
        traces = self.report["thermal_trace"]["interacting_occupancy_example"]
        self.assertEqual((Fraction(traces["even"]), Fraction(traces["odd"])), (even, odd))
        self.assertEqual(traces["with_sign"], "-31/64")
        self.assertEqual(traces["ordinary"], "545/64")
        self.assertEqual(even+odd-abs(even-odd), 2*min(even, odd))
        self.assertEqual(self.report["thermal_trace"]["free_zero_mode_subspace"],
                         {"even": "8", "odd": "8", "ordinary": "16", "with_sign": "0"})

    def test_single_vortex_carries_half_the_compact_unit_flux(self):
        plane = self.report["straight_string"]
        self.assertEqual(plane["positive_mass_angular_count"]["complex_ker_and_coker"], [1, 0])
        self.assertEqual([2*Fraction(value) for value in plane["unit_core_fluxes_F_G"]],
                         self.report["compact_operator"]["sphere_unit_flux"]["degrees_F_G"])
        numeric = self.report["canonical_radial_wavefunction"]
        self.assertEqual([[r["inner_radius"], r["outer_radius"]] for r in numeric["runs"]],
                         plane["V116_numerical_annuli"])
        self.assertTrue(all(0.99 < r["rms_radius_with_vacuum_exterior"] < 1.01 for r in numeric["runs"]))
        self.assertFalse(plane["infinite_domain_stationarity_follows_from_V116"])

    def test_thermal_equality_boundary_case(self):
        self.assertEqual(audit.thermal_traces([3]), {"even": "3", "odd": "0", "ordinary": "3", "with_sign": "3"})
        for bad in ([], [1, 0], [1, -1]):
            with self.assertRaisesRegex(ValueError, "positive thermal weight"):
                audit.thermal_traces(bad)


if __name__ == "__main__":
    unittest.main()
