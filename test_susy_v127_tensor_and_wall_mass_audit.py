"""Independent checks of the V127 source obstruction and massive pair response."""

import copy
import itertools
import json
import math
import unittest
from unittest.mock import patch

import sympy as sp

import susy_v127_tensor_and_wall_mass_audit as audit
from v122_split_flat_character import reduce_split_flat_character


class TensorAndWallMassTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_saved_certificate_and_gate_ledger(self):
        saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
        self.assertEqual(self.report, saved)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), audit.render_markdown(saved))
        self.assertEqual(saved.pop("core_sha256"), audit.common.canonical_sha(saved))
        self.assertEqual(saved["gate_ledger"], {f"G{i}": "OPEN" for i in range(1, 9)})
        self.assertEqual(saved["terminal_decision"]["closed_gates"], [])
        self.assertFalse(saved["terminal_decision"]["original_action_or_full_orbifold_regulator_established"])

    def test_reject_changed_parent_source(self):
        with patch.object(audit.common, "file_sha", return_value="modified"):
            with self.assertRaisesRegex(RuntimeError, "pinned V126 source changed"):
                audit.build_report()

    def test_kunneth_torsion_from_cellular_complex(self):
        # Each sphere contributes a copy of the RP³ cellular cochain complex
        # in degrees 0 and 2. Its only nonzero integral coboundary is 1 -> 2,
        # multiplication by two. Enumerate each direct summand separately.
        torsion_basis = []
        free_rank = 0
        for h_degree, t_degree in itertools.product((0, 2), repeat=2):
            rp_degree = 4-h_degree-t_degree
            if rp_degree == 2:
                torsion_basis.append((h_degree, t_degree))
            elif rp_degree in (0, 3):
                free_rank += 1
        self.assertEqual(sorted(torsion_basis), [(0, 2), (2, 0)])
        self.assertEqual(free_rank, 1)
        self.assertEqual(self.report["ordinary_tensor_comparison"]["linking_matrix_in_turns"],
                         [["0", "1/2"], ["1/2", "0"]])

    def test_every_successful_source_change_is_a_basis(self):
        data = self.report["ordinary_tensor_comparison"]
        rows = data["all_ordered_source_characteristic_shifts"]
        self.assertEqual(len({tuple(r["left"] + r["right"]) for r in rows}), 16)
        for row in rows:
            independent = int(sp.Matrix([row["left"], row["right"]]).det()) % 2
            self.assertEqual(row["phase"], 1-2*independent)
            if independent:
                self.assertNotIn([0, 0], [row["left"], row["right"]])
        self.assertEqual(data["negative_phases"], 6)
        self.assertEqual(data["pulled_back_flat_Thom_shift_coefficient_mod2"], 0)

    def test_probe_sign_and_unactivated_sector(self):
        data = self.report["ordinary_tensor_comparison"]
        wanted = self.report["tagged_wall_pair"]["target_bits"]
        self.assertEqual(data["sectors_unit_flux"], {s: (-1)**d for s, d in wanted.items()})
        self.assertEqual(data["sectors_unit_flux"]["A1_T1"], 1)

    def test_full_mixed_eta_when_comparison_is_the_independent_sign(self):
        # Keep rho arbitrary and set the old effective parity to zero. The
        # reducer projects onto six independent V122 spin-five characters.
        for pair in self.report["tagged_wall_pair"]["pairs"].values():
            rows = []
            for k, r, _ in pair["weights_k_r_p"]:
                rows.extend(((k, r, 1, 1), (k, r, 0, -1)))
            self.assertEqual(reduce_split_flat_character(rows), (0, 0, 0, 0, 2, 0))
            self.assertEqual(pair["probe_exponents_at_both_common_signs"], ["1/2", "1/2"])

    def test_all_site_assignments_and_complements(self):
        packet = self.report["tagged_wall_pair"]
        self.assertEqual(len(packet["site_assignments"]), 8)
        self.assertEqual(packet["solutions"], [["z11"], ["z00", "z10"]])
        responses = {tuple(row["twisted_sites"]): row["sector_bits"] for row in packet["site_assignments"]}
        for subset, response in responses.items():
            complement = tuple(s for s in packet["site_order"] if s not in subset)
            self.assertEqual(responses[complement], response)

    def test_packet_input_drift_caught_before_enumeration(self):
        _, _, v123, _, _ = audit.previous.load_parents()
        changed = copy.deepcopy(v123)
        changed["conditional_wall_packets"]["packet_data"]["z11"]["left_Weyl_weights_k_r_p"][0][0] = 1
        with self.assertRaisesRegex(ValueError, "weight sum changed"):
            audit.candidates.packet_test({}, changed, {})

    def test_reduced_mass_has_zero_total_weight(self):
        wall = self.report["tagged_wall_pair"]
        pair = wall["pairs"]["z11"]["weights_k_r_p"]
        self.assertEqual(sum(k for k, _, _ in pair)+sum(wall["determinant_exponents_of_coefficient"]), 0)
        self.assertEqual(wall["unit_vortex_winding_of_coefficient"], -1)

    def test_source_of_mass_determinant_degree_for_general_mixing(self):
        # A change of local frame by diag(z^k) acts contragrediently on M.
        z = sp.symbols("z", nonzero=True)
        a, b, c, d, e, f = sp.symbols("a b c d e f")
        mass = sp.Matrix([[a, b, c], [b, d, e], [c, e, f]])
        for weights in ((-1, 3, 0), (1, 2, -5), (5, -5, 0)):
            change = sp.diag(*(z**(-k) for k in weights))
            self.assertEqual(sp.expand((change*mass*change).det() - z**(-2*sum(weights))*mass.det()), 0)
        for row in self.report["bilinear_mass_obstruction"]["V123_odd_blocks"].values():
            self.assertEqual(row["mass_determinant_degree"], -4)

    def test_general_odd_block_residues(self):
        info = self.report["bilinear_mass_obstruction"]
        self.assertEqual([r["turns_mod_one"] for r in info["all_charge_residues"]], ["0", "1/4", "1/2", "3/4"])
        for k in range(-20, 21):
            row = info["all_charge_residues"][k % 4]
            self.assertEqual(row["mass_determinant_degree_mod8"], -2*k % 8)
            self.assertEqual(row["turns_mod_one"] == "1/2", row["mass_determinant_degree_mod8"] == 4)
        self.assertFalse(info["everywhere_nonsingular_mass_and_probe_minus_sign_compatible"])

    def test_composite_mass_divisor_and_spin_euler_factor(self):
        data = self.report["composite_mass_divisor"]
        self.assertEqual(sorted(data["sphere_simple_zero_orientations"]), [-1, -1, -1, -1, 1, 1])
        self.assertEqual(data["divisor_eta_in_turns"], "-1/2")
        self.assertEqual(data["pushed_relative_exponent_mod_one"], "1/2")
        L = sp.symbols("L", nonzero=True)
        a, b = (r[0] for r in self.report["tagged_wall_pair"]["pairs"]["z11"]["weights_k_r_p"])
        self.assertEqual(sp.expand(L**a - L**(-b) + (1/L-L)*L**data["V_determinant_weight"]), 0)

    def test_temporal_determinant_from_discrete_periodic_laplacian(self):
        # N-site nearest-neighbor circle, with diagonal 2 cosh(x/N).
        # The same common normalization cancels for periodic and twisted times.
        x, n = 1.3, 12
        def eigen_product(twist):
            return math.prod(2*(math.cosh(x/n)-math.cos(2*math.pi*(k+twist)/n)) for k in range(n))
        ratio = eigen_product(0) / eigen_product(0.5)
        self.assertAlmostEqual(ratio, math.tanh(x/2)**2, places=12)
        self.assertAlmostEqual(ratio**4, math.tanh(x/2)**8, places=12)

    def test_massive_amplitude_and_exponential_tail(self):
        result = self.report["free_massive_amplitude"]
        cutoff = result["cube_cutoff"]
        upper = float(result["whole_pair_ratio_truncated"])
        self.assertGreater(upper, 0)
        self.assertLess(upper, math.tanh(0.5)**8)
        # Direct sum over new shells avoids subtracting rounded ratios near 1.
        shell = sum(16*math.atanh(math.exp(-math.sqrt(1+4*math.pi**2*sum(k*k for k in n))))
                    for n in itertools.product(range(-cutoff-2, cutoff+3), repeat=3) if max(map(abs, n)) > cutoff)
        self.assertGreater(shell, 0)
        self.assertLess(shell, float(result["omitted_absolute_log_ratio_upper_bound_estimate"]))


if __name__ == "__main__":
    unittest.main()
