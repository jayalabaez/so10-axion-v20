"""F109: regular chart 2 after the V106 unique-h substitution."""
from __future__ import annotations

import copy
from functools import lru_cache
import json
from pathlib import Path

import sympy as sp

import susy_v91_multipath_g1_frontier_master_audit as common
import v105_q2_repair_and_full_reduction_audit as v105
import v106_q2_reconstruction_chart_audit as v106
import v107_q2_zero_slope_tail_audit as v107
import v108_q2_chart3_unique_h_audit as parent

ROOT = Path(__file__).resolve().parent
PARENTS = {
    "v108_route": ("SUSY_V108_Q2_CHART3_UNIQUE_H_AUDIT.json", "16eeab3be18829ae2da01eaeae4fdde2881d3fda46aaee0c989415b0c49f4afb"),
    "v108_master": ("SUSY_V108_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.json", "ca8dbcfca674b942d27999e46b8fab5849e64a8d84758fbd5db4537977dd75ba"),
}
PARENT_OBLIGATION = "F109_REMAINING_REGULAR_CHARTS_CHART4_Q1_AND_COVARIANT_ACTION_REPAIR"
PARENT_HELPER_CORE = "3842ef989368e749a45b818fdd3930bcdad2e8390b8106ad7f98e9837bce4665"
V105_HELPER_CORE = "feac12b210706c2d64b1a7a280f38b13412d45128864be4d31070557b185806c"
V105_ROUTE_CORE = "75d6be819200079760202dd9cd4dadf13cb0978717edf677149caa00eb8aa045"
PRIME = 101
T_WITNESSES = (2, 3, 5, 7)
ELL3_CORE_SHA = "e20c41c1ccf06af83d55b0d55906f7f07d741513861c039370b0cbe0907020e5"
MU4_CORE_SHA = "e6a3f0fb19271c1b0542cb73dcf68b212549cd2b43b2707a8d74f1b63bbaec35"
MU3_CORE_SHA = "b6282acab9c9204216d6b4bcf62bc402a4aa242a1be55219f841b33d781cf934"
CHART2_P_DEGREES = {"ell3": 7, "R2": 35, "C21": 33, "C20": 37}
CHART2_WITNESSES = {
    "R2": [52, 66, 99, 41],
    "C21": [42, 9, 91, 16],
    "C20": [78, 60, 21, 19],
}
canonical_sha, file_sha = common.canonical_sha, common.file_sha
p_symbol = v105.p


def load_inputs():
    bound = {key: common.load_bound(ROOT/name, core) for key, (name, core) in PARENTS.items()}
    route, master = bound["v108_route"], bound["v108_master"]
    if master["input_core_hashes"]["v108_route"] != PARENTS["v108_route"][1]:
        raise RuntimeError("the immutable V108 master-to-route edge changed")
    if route["next_required_action"]["id"] != PARENT_OBLIGATION:
        raise RuntimeError("the original F109 obligation changed")
    for key, base in (("v108_route", "susy_v108_q2_chart3_unique_h_audit"),
                      ("v108_master", "susy_v108_multipath_g1_frontier_master_audit")):
        report = bound[key]
        for name, pin in ((base+".py", "generator_sha256"), ("test_"+base+".py", "test_sha256")):
            if file_sha(ROOT/name) != report["artifact_hashes"][pin]:
                raise RuntimeError("frozen V108 integration source/test changed: "+name)
    for name, sha in route["artifact_hashes"].items():
        if name.endswith(".py") and file_sha(ROOT/name) != sha:
            raise RuntimeError("frozen V108 helper source/test changed: "+name)
    helper = route["q2_chart3_unique_h"]
    if helper.get("core_sha256") != PARENT_HELPER_CORE or canonical_sha(helper) != PARENT_HELPER_CORE:
        raise RuntimeError("the bound V108 helper core changed")
    if helper != parent.build_certificate():
        raise RuntimeError("the bound V108 helper differs from its fresh derivation")
    v105_route = common.load_bound(ROOT/"SUSY_V105_Q2_REPAIR_FULL_REDUCTION_AUDIT.json", V105_ROUTE_CORE)
    if v105_route["q2_repair_full_reduction"].get("core_sha256") != V105_HELPER_CORE:
        raise RuntimeError("the V105 helper bound by this line changed")
    bound["v105_route"] = v105_route
    return bound


def chart2_reduction_theorem():
    a2, a1, a0, a, e4, e3, e2, e1, e0, m4, m3, m2, m1, m0 = sp.symbols("a2 a1 a0 a e4 e3 e2 e1 e0 m4 m3 m2 m1 m0")
    c24 = e2*m4 - e4*m2
    c23 = e2*m3 - e3*m2
    c21 = e2*m1 - e1*m2
    c20 = e2*m0 - e0*m2
    r2 = a2*m2**2 - a1*e2*m2 + a0*e2**2
    ev_e2, ev_e1, ev_e0 = a**2*e2, a**2*e1, a**2*e0
    ev_m2, ev_m1, ev_m0 = a**2*m2, a**2*m1, a**3*m0
    identities = [
        sp.expand(c24.subs(e4, 0) - e2*m4),
        sp.expand(c23.subs(e3, 0) - e2*m3),
        sp.expand(a**4*c21 - (ev_e2*ev_m1 - ev_e1*ev_m2)),
        sp.expand(a**5*c20 - (ev_e2*ev_m0 - a*ev_e0*ev_m2)),
        sp.expand(a**4*r2 - (a2*ev_m2**2 - a1*ev_e2*ev_m2 + a0*ev_e2**2)),
    ]
    if identities != [0]*5:
        raise RuntimeError("the chart-2 reduction identities failed")
    return {
        "on_ell4_zero_ell3_zero": "C24=ell2 mu4 and C23=ell2 mu3",
        "C24_vanishes_iff_mu4_vanishes_when_ell2_nonzero": True,
        "C23_vanishes_iff_mu3_vanishes_when_ell2_nonzero": True,
        "remaining_equations_after_unique_h": ["ell_3=0", "mu_4=0", "mu_3=0", "R2=0", "C21=0", "C20=0"],
        "cleared_C21_is_a4_C21": True,
        "cleared_C20_is_a5_C20": True,
        "cleared_R2_is_a4_R2": True,
        "chart2_requires_ell2_nonzero": True,
        "checked_abstract_identity_residuals": [str(z) for z in identities],
    }


@lru_cache(maxsize=2)
def chart2_json(reduced_json):
    reduced = json.loads(reduced_json)
    a2, a1, a0, M, pairs = v105.load_polynomials(reduced)
    ell4 = pairs[4][0]
    if v106.degrees(a1)["h_degree"] != 0 or v106.degrees(a0)["h_degree"] != 0:
        raise RuntimeError("A1 or A0 acquired an h dependence")
    ev = {}
    for i in range(3, -1, -1):
        ev[("ell", i)], n = v107.resultant_with_linear(ell4, pairs[i][0])
        if n != (1 if i == 3 else 2):
            raise RuntimeError("an ell ev-degree changed: "+str(i))
    for i in range(4, -1, -1):
        ev[("mu", i)], n = v107.resultant_with_linear(ell4, pairs[i][1])
        if n != (3 if i == 0 else 2):
            raise RuntimeError("a mu ev-degree changed: "+str(i))
    recovered = {}
    for name, key, expected, clears in (
        ("ell3", ("ell", 3), ELL3_CORE_SHA, [12, 2]),
        ("mu4", ("mu", 4), MU4_CORE_SHA, [18, 2]),
        ("mu3", ("mu", 3), MU3_CORE_SHA, [18, 2]),
    ):
        core, tp, mp = v105.clear_nonzero_factors(ev[key], M)
        if v105.sparse_sha(core) != expected or [tp, mp] != clears:
            raise RuntimeError("a chart-2 parent core was not recovered: "+name)
        recovered[name] = core
    a4 = v106.h_part(ell4, 1)
    witnesses = []
    for t_value, *expected in zip(T_WITNESSES, CHART2_WITNESSES["R2"], CHART2_WITNESSES["C21"], CHART2_WITNESSES["C20"]):
        expected_map = {"R2": expected[0], "C21": expected[1], "C20": expected[2]}
        s = {key: v106.slice_p(poly, t_value) for key, poly in ev.items()}
        sa2, sa1, sa0, sa4 = (v106.slice_p(poly, t_value) for poly in (a2, a1, a0, a4))
        e2, m2 = s[("ell", 2)], s[("mu", 2)]
        formed = {
            "R2": sa2*m2**2 - sa1*e2*m2 + sa0*e2**2,
            "C21": e2*s[("mu", 1)] - s[("ell", 1)]*m2,
            "C20": e2*s[("mu", 0)] - sa4*s[("ell", 0)]*m2,
        }
        sell = v106.slice_p(recovered["ell3"], t_value)
        if sell.degree() != CHART2_P_DEGREES["ell3"]:
            raise RuntimeError("the ell3 p-degree dropped")
        row = {"t": t_value, "ell3_p_degree": sell.degree()}
        for name, poly in formed.items():
            univariate = sp.Poly(poly.as_expr(), p_symbol, modulus=PRIME)
            if univariate.degree() != CHART2_P_DEGREES[name]:
                raise RuntimeError("a chart-2 p-degree dropped: "+name)
            value = v105.sylvester_mod(sell, univariate)
            if value != expected_map[name]:
                raise RuntimeError("a chart-2 p-resultant witness changed: "+name)
            row[name+"_p_degree"] = univariate.degree()
            row[name+"_Res_p_against_ell3_mod101"] = value
        witnesses.append(row)
    if any(len({row[name+"_Res_p_against_ell3_mod101"] for row in witnesses}) < 2 for name in CHART2_WITNESSES):
        raise RuntimeError("a chart-2 t-resultant looks constant")
    return json.dumps({
        "A1_and_A0_are_h_free": True,
        "recovered_ell3_core_sha256": ELL3_CORE_SHA,
        "recovered_mu4_core_sha256": MU4_CORE_SHA,
        "recovered_mu3_core_sha256": MU3_CORE_SHA,
        "uncleared_p_degrees": CHART2_P_DEGREES,
        "witnesses": witnesses,
    }, sort_keys=True)


def build_certificate():
    inputs = load_inputs()
    parent_helper = inputs["v108_route"]["q2_chart3_unique_h"]
    reduced = inputs["v105_route"]["q2_repair_full_reduction"]["corrected_reduction"]
    chart = json.loads(chart2_json(json.dumps(reduced, sort_keys=True)))
    out = {
        "schema": "v109_q2_chart2_unique_h_v1",
        "status": "Q2_CHART2_REDUCED_TO_ELL3_MU4_MU3_AND_THREE_UNIQUE_H_CONDITIONS__CONFINED_NOT_EXCLUDED__ALL_GATES_OPEN",
        "input_core_hashes": {k: v[1] for k, v in PARENTS.items()},
        "bound_v108_helper_core": PARENT_HELPER_CORE,
        "bound_v105_helper_core": V105_HELPER_CORE,
        "chart2_reduction_theorem": chart2_reduction_theorem(),
        "regular_chart_2": {
            "pivot": "ell_4=ell_3=0 and ell_2!=0",
            "unique_h_from_ell4": True,
            "equivalent_to": "ell_3=mu_4=mu_3=0, ell_2!=0, then R2=C21=C20=0 at that h",
            "A1_and_A0_are_h_free": chart["A1_and_A0_are_h_free"],
            "recovered_v107_ell3_mu4_mu3_cores": True,
            "recovered_ell3_core_sha256": chart["recovered_ell3_core_sha256"],
            "recovered_mu4_core_sha256": chart["recovered_mu4_core_sha256"],
            "recovered_mu3_core_sha256": chart["recovered_mu3_core_sha256"],
            "uncleared_p_degrees": chart["uncleared_p_degrees"],
            "three_p_resultants_against_ell3_nonzero": True,
            "witnesses": chart["witnesses"],
            "chart_solved": False, "chart_excluded": False,
            "proof": "On Q2, ell_4=0 fixes a unique h. Chart 2 also requires ell_3=0. Then C24=ell_2 mu_4 and C23=ell_2 mu_3, so on ell_2!=0 one has C24=C23=0 iff mu_4=mu_3=0. The remaining conditions are R2, C21 and C20 at that h. A1 and A0 are h-free, so those three polynomials are explicit combinations of the V107 linear evaluations, with clearing a^4 R2, a^4 C21 and a^5 C20. The V107 ell_3, mu_4 and mu_3 cores are recovered by hash. The uncleared p-degrees 35,33,37 are attained at t=2,3,5,7; each specialized Sylvester determinant against the ell_3 core is nonzero and nonconstant in t. Chart 2 therefore lies in the common zeros of P_ell3, P_mu4, P_mu3 and three further nonzero (t,p) conditions. That locus is not proved empty. Charts 3,1,0, chart 4, zero-slope and Q1 are not decided here.",
        },
        "untouched_charts": {
            "zero_slope_excluded": False,
            "regular_chart_3_excluded": False,
            "regular_chart_4_common_zeros_decided": False,
            "regular_charts_1_0_solved_or_excluded": False,
            "Q1_advanced": False,
            "height_37_148_target_systems_solved": False,
        },
        "preserved_frontier": copy.deepcopy(parent_helper["preserved_frontier"]),
        "terminal_decision": {
            "bounded_F109_chart2_unique_h_step_completed": True,
            "Q2_solved": False, "Q2_excluded": False, "Q1_or_target_systems_solved": False,
            "actual_nonzero_original_section_constructed": False, "original_exact_MW_rank_computed": False,
            "covariant_action_repair_constructed": False, "same_action_microscopic_parent_accepted": False,
            "theory_complete": False, "closed_gates": [],
        },
        "primary_sources": [
            {"url": "https://math.berkeley.edu/~bernd/cbms.pdf",
             "use": "Chapter4 gives the Sylvester resultant. V109 uses explicit p-resultants of the unique-h chart-2 residuals against the V107 ell_3 core, with fixed degrees attained, not a modular affine no-point search."},
            {"url": "https://docs.sympy.org/latest/modules/polys/internals.html",
             "use": "The V105 ring conversion and V107 linear evaluations are reused. V109 only combines those evaluations at the unique h and slices the p-univariates."},
            {"url": "https://arxiv.org/pdf/0907.0298",
             "use": "The inherited elliptic-surface height framework is retained. This step confines regular chart 2 and does not change rank, height targets, or physical gates."},
        ],
    }
    out["core_sha256"] = canonical_sha(out)
    return out


def validate_certificate(report):
    if report.get("core_sha256") != canonical_sha(report) or report != build_certificate():
        raise RuntimeError("V109 chart-2 arithmetic, lineage or scientific scope changed")


if __name__ == "__main__":
    result = build_certificate()
    print(json.dumps({"core": result["core_sha256"], "theorem": result["chart2_reduction_theorem"],
                      "witnesses": result["regular_chart_2"]["witnesses"]}, indent=2))
