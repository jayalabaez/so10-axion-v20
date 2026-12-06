"""Cross-check all three normal counterterms on periods, torsion and connections."""

from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import unittest

import sympy as sp

import v126_combined_spin_periods as periods
import v129_quantized_normal_repair as repair


class QuantizedNormalRepairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parent
        def read(filename):
            return json.loads((root/filename).read_text(encoding="utf-8"))
        cls.v122 = read("SUSY_V122_MARKED_PARITY_ETA_AUDIT.json")
        cls.v123 = read("SUSY_V123_CONDITIONAL_WALL_COMPLETION_AUDIT.json")
        cls.v124 = read("SUSY_V124_NORMAL_HOLONOMY_AUDIT.json")
        cls.v126 = read("SUSY_V126_DEFECT_LINE_GLUING_AUDIT.json")
        cls.report = repair.build_quantized_normal_repair(cls.v123, cls.v124, cls.v126, cls.v122)

    def test_unique_residues_and_zero_sum(self):
        sites = self.report["sites"]
        self.assertEqual({site: row["unique_coefficients_mod4"] for site, row in sites.items()},
                         {"z00": [3, 2], "z11": [0, 2], "z10": [1, 0]})
        for i in (0, 1):
            self.assertEqual(sum(row["chosen_coefficients"][i] for row in sites.values()), 0)
        old = self.v126["combined_tangent_normal_spin_periods"]["classifications"]["V124_actual_inverse"]
        for site, row in sites.items():
            first = Fraction(old[site]["CP2_times_S2_periods"]["unit_external_flux"])
            second = Fraction(old[site]["CP2_times_S2_periods"]["topologically_trivial_external_line"])
            valid = [(a, b) for a, b in product(range(4), repeat=2)
                     if (first + Fraction(a, 4)).denominator == (second + Fraction(3*b, 4)).denominator == 1]
            self.assertEqual(valid, [tuple(row["unique_coefficients_mod4"])])

    def test_combined_integral_curvature_as_genuine_spin_c_indices(self):
        c, x = periods.c, periods.x
        j = periods.index
        basis = [j(x/2+c)+j(x/2-c)-2*j(x/2), c*x**2, j(3*x/2)-3*j(x/2), j(x/2)]
        for site, row in self.report["sites"].items():
            weights = row["corrected_Spin_c_basis_A_Q_B_I"]
            self.assertTrue(all(isinstance(k, int) for k in weights))
            reconstructed = sum(k*term for k, term in zip(weights, basis, strict=True))
            self.assertEqual(sp.expand(reconstructed - sp.sympify(row["corrected_density"])), 0)
        self.assertEqual(self.report["sites"]["z00"]["corrected_Spin_c_basis_A_Q_B_I"], [-39,-24,-16,-21])
        self.assertEqual(self.report["sites"]["z11"]["corrected_Spin_c_basis_A_Q_B_I"], [72,-31,4,18])
        self.assertEqual(self.report["sites"]["z10"]["corrected_Spin_c_basis_A_Q_B_I"], [36,-13,5,8])

    def test_fixed_spin_and_same_spin_c_independently_on_raw_C8_disk(self):
        # Re-evaluate the raw signed spectral eta at fixed determinant L=1.
        # V123 has xi(M^n - 1)=(n³-16n)/24; M^4 is the chosen sign.
        def eta(power):
            return Fraction(power**3-16*power, 24)
        virtual = self.v124["parity_tagged_inverse"]["physical_strata"]
        for site, row in self.report["sites"].items():
            raw = virtual[site]["inverse_signed_lines_k_nu_count"]
            for tangent_twist in (0, 1):
                turns = sum(n*(eta(v+4*(v+tangent_twist))-eta(v)) for _,v,n in raw) % 1
                key = ("residual_gL_gM_for_two_presentations_of_same_Spin_c" if tangent_twist
                       else "residual_gL_gM_at_fixed_tangent_spin")
                self.assertEqual(turns, Fraction(row[key][1], 2) % 1)
                if not tangent_twist:
                    reference_delta = row["reference_spin_c_eta_copies_to_subtract"]*(eta(5)-eta(1))
                    self.assertEqual((turns-reference_delta) % 1, 0)
                else:
                    self.assertEqual(turns, 0)
        rows = self.report["sectors"]
        self.assertEqual([rows[k]["C8_disk_L_trivial_M_primitive_lambda_M4_fixed_tangent_turns"]
                          for k in sorted(rows)], ["0", "0", "1/2", "1/2"])

    def test_rebased_signs_and_flat_reference_curvature(self):
        u, c, u0 = periods.u, periods.c, sp.Symbol("u0")
        for row in self.report["sites"].values():
            a, b = row["chosen_coefficients"]
            coefficient = sp.sympify(row["coefficient_of_alpha_in_new_cup_transgression"])
            drop = sp.expand((u-u0)*coefficient)
            self.assertEqual(sp.expand(drop-(a*c*(u**2-u0**2)+b*(u**3-u0**3))), 0)
            self.assertEqual(sp.expand(drop.subs(u0, 0)-repair.cup_at(u, a, b)), 0)
            self.assertEqual(row["residual_gL_gM_at_fixed_tangent_spin"][0], 0)
            self.assertEqual(row["residual_gL_gM_for_two_presentations_of_same_Spin_c"], [0, 0])
            self.assertEqual(row["after_reference_spin_c_subtraction_at_fixed_tangent"], [0, 0])

    def test_actual_lens_deck_and_distinct_absolute_torsion_normalizations(self):
        probe = self.report["normal_reference_lens8_times_sphere"]
        self.assertEqual(probe["Q_reference_turns_by_site"], {"z00": "0", "z11": "1/2", "z10": "1/2"})
        turns = []
        for sector in self.v122["projected_H267_spectra"]["spatial_sectors"]:
            name = f"A{sector['alpha']}_T{sector['tau']}"
            entry = probe["sectors"][name]
            # For the even lens powers 2r+4alpha p only odd r contributes
            # a nonintegral quarter. This test uses no spectral evaluator.
            odd_weight = sum(row["multiplicity"]*row["L2_exponent"] for row in sector["H267_modes"]
                             if row["rho_exponent_mod4"] % 2)
            self.assertEqual(Fraction(odd_weight, 4) % 1, Fraction(entry["H267_turns"]))
            self.assertEqual(entry["H267_plus_active_packets_turns"], "0")
            self.assertTrue(all(q == "1/2" for q in entry["active_packet_turns_by_site"].values()))
            turns.append(entry["option_retaining_Q_reference_turns"])
        self.assertEqual(turns, ["0", "0", "1/2", "1/2"])


if __name__ == "__main__":
    unittest.main()
