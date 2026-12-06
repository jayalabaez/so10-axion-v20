from pathlib import Path
from fractions import Fraction
import json
import re
import unittest

import susy_v131_magnetic_source_and_string_audit as audit


class MagneticSourceAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_saved_report_reproduces_and_sources_are_pinned(self):
        saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
        self.assertEqual(saved,self.report)
        text = audit.OUT_MD.read_text(encoding="utf-8")
        self.assertEqual(text,audit.render_markdown(saved))
        self.assertEqual(saved.pop("core_sha256"),audit.common.canonical_sha(saved))
        self.assertEqual(len(saved["artifact_hashes"]),10)
        for target in re.findall(r"\]\(([^)]+\.md)\)",text):
            self.assertTrue((Path(audit.ROOT)/target).is_file())

    def test_smooth_current_uses_only_two_sections_and_instanton_charge(self):
        smooth = self.report["smooth_magnetic_class"]
        def coordinates(values):
            return [v % m for v,m in zip(values,(8,2,2,2),strict=True)]
        for a in range(4):
            # W=d²+(1+2a)f(E1-E0) and E1−E0=d−2u on this cover.
            w = [-2*(1+2*a),1+2*a,0,1]
            y1,y2 = smooth["unit_flux_Y_by_horizontal_DR_weight"][str(a)]
            self.assertEqual(coordinates(w),y2)
            self.assertEqual(coordinates([q+2*x for q,x in zip(y1,w,strict=True)]),[0,0,0,0])
        self.assertEqual(self.report["instanton_string_and_phase"]["inherited_charge"],[2,-1])

    def test_fixed_point_charge_and_geometric_candidate(self):
        lifted = self.report["lifted_orbifold"]
        self.assertEqual(lifted["fixed_restrictions"]["4"]["required_chi_current"],2)
        self.assertEqual(lifted["regular_section"]["Y1_Y2_in_units_of_fu_mod8"],[0,4])
        fibre = self.report["conditional_fibre_candidate"]
        self.assertEqual(fibre["candidate_charge_in_effective_orientation"],[-1,0])
        self.assertFalse(fibre["physical_curve_and_elliptic_model_established"])
        balances = lifted["integral_balancing_coupling"]["Y_plus_b_Wb_plus_e_We"]
        self.assertEqual(balances,[[0]*8,[0]*8])

    def test_worldsheet_scenario_does_not_change_gate_status(self):
        sector = self.report["instanton_string_and_phase"]["marked_worldsheet_fermions"]["checks_on_class_four_cycle"]
        self.assertEqual([sector[s]["unit_flux_turns"] for s in sorted(sector)],["0","0","1/2","1/2"])
        self.assertEqual(self.report["gate_ledger"],{"G"+str(n):"OPEN" for n in range(1,9)})
        self.assertFalse(self.report["terminal_decision"]["physical_equivariant_string_and_absolute_anomaly_action_derived"])

    def test_complete_cycle_determinant_choice_against_round_lens_eta(self):
        from v130_compensated_lens_operator import round_lens_xi
        unit = self.report["complete_smooth_string_phase"]["unit_level"]
        def mixed_xi(weight):
            return (round_lens_xi(8,weight+1)-round_lens_xi(8,weight)
                    -round_lens_xi(8,1)+round_lens_xi(8,0))
        for line, z11, z00 in (("weak_determinant",0,0), ("external_determinant",6,2),
                                ("external_minus_color_determinant",2,2)):
            phases = [Fraction(1,2),mixed_xi(z11),-mixed_xi(z00)]
            self.assertEqual([str(x % 1) for x in phases],unit[line]["signed_sheet_turns_mod_one"])
            self.assertEqual(str(sum(phases) % 1),unit[line]["total_turns_mod_one"])


if __name__ == "__main__":
    unittest.main()
