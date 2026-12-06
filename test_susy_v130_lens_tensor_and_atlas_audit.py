import json
from fractions import Fraction
import unittest

import susy_v130_lens_tensor_and_atlas_audit as audit


class LensTensorAndAtlasTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_saved_results_rebuild(self):
        saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
        self.assertEqual(saved, self.report)
        self.assertEqual(audit.OUT_MD.read_text(encoding="utf-8"), audit.render_markdown(saved))
        self.assertEqual(saved.pop("core_sha256"), audit.common.canonical_sha(saved))
        self.assertEqual(len(saved["artifact_hashes"]), 10)

    def test_primitive_lens_has_nonzero_source_and_common_named_fermion_phase(self):
        s = self.report["smooth_tensor"]
        self.assertEqual(s["integral_tadpole"]["pi_push_cY_lens_Z8"], [0,4])
        self.assertEqual(s["integral_tadpole"]["split_t0_atlas_pi_push_cY_lens_Z8"], [0,0])
        self.assertEqual(set(s["ordinary_smooth_turns_by_sector"].values()), {"0"})
        rows = self.report["projected_fermions"]["sectors"]
        self.assertEqual({r["all_64_transports_turns_mod_one"] for r in rows.values()}, {"3/8"})
        historical = self.report["projected_fermions"]["conditional_historical_z00_wall"]
        self.assertEqual(historical["additional_index"], -62)
        self.assertEqual(historical["conditional_L8_turns_mod_one"], "11/16")

    def test_charge_matching_and_root_change(self):
        source = self.report["source_charge_comparison"]
        levels = set(source["coarse_z00_correction_levels_in_primitive_lens_units"])
        self.assertEqual(levels, {1,3,5,7})
        self.assertFalse(levels.intersection(source["coarse_levels_from_normal_line_alone_in_primitive_lens_units"]))
        self.assertEqual(set(source["checks"].values()), {"1/2"})
        # Lens charges of the C8 root M and C4 normal N=2M on L(8k).
        for k in range(1,9):
            for j in range(8):
                order, m = 8*k, k*j
                current = (-4*m) % order
                relative = Fraction(4*m*m,order) % 1
                self.assertEqual(-Fraction(m*current,order) % 1, relative)
                self.assertEqual(-Fraction((m+order//2)*current,order) % 1, relative)
                for net_level in (0,-44,-55,-37):
                    self.assertEqual(net_level*(relative+Fraction(m*current,order)) % 1, 0)
                if current == 0:
                    self.assertEqual(relative, 0)

    def test_countertwisted_deck_has_split_tags_in_every_sector(self):
        atlas = self.report["quotient_atlas_comparison"]
        for row in atlas["sectors"].values():
            self.assertEqual(row["split_t_a_p"], [0,0,0])
            self.assertEqual(Fraction(row["raw_Q_turns"]), Fraction(row["alpha"],2))
        self.assertEqual(self.report["gate_ledger"], {"G"+str(i):"OPEN" for i in range(1,9)})
        self.assertFalse(self.report["terminal_decision"]["absolute_equivariant_tensor_and_source_action_derived"])


if __name__ == "__main__":
    unittest.main()
