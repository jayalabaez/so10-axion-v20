"""F110: regular chart 1 after the V106 unique-h substitution."""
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
import v109_q2_chart2_unique_h_audit as parent

ROOT = Path(__file__).resolve().parent
PARENTS = {
    "v109_route": ("SUSY_V109_Q2_CHART2_UNIQUE_H_AUDIT.json", "6375a0bea0e7592bed47a8734fbe2604c8fd2ad3cd5f8538c03edd1d880f0dfa"),
    "v109_master": ("SUSY_V109_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.json", "eb70d089173c490abd0f334b8c19740c84cd05dacd642064a9116d727f4a7b7c"),
}
PARENT_OBLIGATION = "F110_REMAINING_REGULAR_CHARTS_CHART4_Q1_AND_COVARIANT_ACTION_REPAIR"
PARENT_HELPER_CORE = "391ff8377f7f614901e0c79d0b292b50404fade371d4679607386f4620f6368c"
V105_HELPER_CORE = "feac12b210706c2d64b1a7a280f38b13412d45128864be4d31070557b185806c"
V105_ROUTE_CORE = "75d6be819200079760202dd9cd4dadf13cb0978717edf677149caa00eb8aa045"
PRIME = 101
T_WITNESSES = (2, 3, 5, 7)
ELL3_CORE_SHA = "e20c41c1ccf06af83d55b0d55906f7f07d741513861c039370b0cbe0907020e5"
ELL2_CORE_SHA = "9074ad132e4a9db11ec0d1387ba2224b7e78d0c30a277d3ad1ff3cc87ca0178d"
MU4_CORE_SHA = "e6a3f0fb19271c1b0542cb73dcf68b212549cd2b43b2707a8d74f1b63bbaec35"
MU3_CORE_SHA = "b6282acab9c9204216d6b4bcf62bc402a4aa242a1be55219f841b33d781cf934"
MU2_CORE_SHA = "7609602844ec70987d89db4261cd487e23b3ba03054f94f574aa344dd0b98ac1"
CHART1_P_DEGREES = {"ell3": 7, "R1": 37, "C10": 38}
CHART1_WITNESSES = {
    "R1": [95, 29, 87, 34],
    "C10": [84, 20, 47, 10],
}
canonical_sha, file_sha = common.canonical_sha, common.file_sha
p_symbol = v105.p


def load_inputs():
    bound = {key: common.load_bound(ROOT/name, core) for key, (name, core) in PARENTS.items()}
    route, master = bound["v109_route"], bound["v109_master"]
    if master["input_core_hashes"]["v109_route"] != PARENTS["v109_route"][1]:
        raise RuntimeError("the immutable V109 master-to-route edge changed")
    if route["next_required_action"]["id"] != PARENT_OBLIGATION:
        raise RuntimeError("the original F110 obligation changed")
    for key, base in (("v109_route", "susy_v109_q2_chart2_unique_h_audit"),
                      ("v109_master", "susy_v109_multipath_g1_frontier_master_audit")):
        report = bound[key]
        for name, pin in ((base+".py", "generator_sha256"), ("test_"+base+".py", "test_sha256")):
            if file_sha(ROOT/name) != report["artifact_hashes"][pin]:
                raise RuntimeError("frozen V109 integration source/test changed: "+name)
    for name, sha in route["artifact_hashes"].items():
        if name.endswith(".py") and file_sha(ROOT/name) != sha:
            raise RuntimeError("frozen V109 helper source/test changed: "+name)
    helper = route["q2_chart2_unique_h"]
    if helper.get("core_sha256") != PARENT_HELPER_CORE or canonical_sha(helper) != PARENT_HELPER_CORE:
        raise RuntimeError("the bound V109 helper core changed")
    if helper != parent.build_certificate():
        raise RuntimeError("the bound V109 helper differs from its fresh derivation")
    v105_route = common.load_bound(ROOT/"SUSY_V105_Q2_REPAIR_FULL_REDUCTION_AUDIT.json", V105_ROUTE_CORE)
    if v105_route["q2_repair_full_reduction"].get("core_sha256") != V105_HELPER_CORE:
        raise RuntimeError("the V105 helper bound by this line changed")
    bound["v105_route"] = v105_route
    return bound


def chart1_reduction_theorem():
    a2, a1, a0, a, e4, e3, e2, e1, e0, m4, m3, m2, m1, m0 = sp.symbols("a2 a1 a0 a e4 e3 e2 e1 e0 m4 m3 m2 m1 m0")
    c14 = e1*m4 - e4*m1
    c13 = e1*m3 - e3*m1
    c12 = e1*m2 - e2*m1
    c10 = e1*m0 - e0*m1
    r1 = a2*m1**2 - a1*e1*m1 + a0*e1**2
    ev_e1, ev_e0, ev_m1, ev_m0 = a**2*e1, a**2*e0, a**2*m1, a**3*m0
    identities = [
        sp.expand(c14.subs(e4, 0) - e1*m4),
        sp.expand(c13.subs(e3, 0) - e1*m3),
        sp.expand(c12.subs(e2, 0) - e1*m2),
        sp.expand(a**4*r1 - (a2*ev_m1**2 - a1*ev_e1*ev_m1 + a0*ev_e1**2)),
        sp.expand(a**5*c10 - (ev_e1*ev_m0 - a*ev_e0*ev_m1)),
    ]
    if identities != [0]*5:
        raise RuntimeError("the chart-1 reduction identities failed")
    return {
        "on_earlier_ell_zero": "C14=ell1 mu4, C13=ell1 mu3, C12=ell1 mu2",
        "C14_vanishes_iff_mu4_vanishes_when_ell1_nonzero": True,
        "C13_vanishes_iff_mu3_vanishes_when_ell1_nonzero": True,
        "C12_vanishes_iff_mu2_vanishes_when_ell1_nonzero": True,
        "remaining_equations_after_unique_h": ["ell_3=0", "ell_2=0", "mu_4=0", "mu_3=0", "mu_2=0", "R1=0", "C10=0"],
        "cleared_R1_is_a4_R1": True,
        "cleared_C10_is_a5_C10": True,
        "chart1_requires_ell1_nonzero": True,
        "checked_abstract_identity_residuals": [str(z) for z in identities],
    }


@lru_cache(maxsize=2)
def chart1_json(reduced_json):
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
        ("ell2", ("ell", 2), ELL2_CORE_SHA, [21, 3]),
        ("mu4", ("mu", 4), MU4_CORE_SHA, [18, 2]),
        ("mu3", ("mu", 3), MU3_CORE_SHA, [18, 2]),
        ("mu2", ("mu", 2), MU2_CORE_SHA, [18, 3]),
    ):
        core, tp, mp = v105.clear_nonzero_factors(ev[key], M)
        if v105.sparse_sha(core) != expected or [tp, mp] != clears:
            raise RuntimeError("a chart-1 parent core was not recovered: "+name)
        recovered[name] = core
    a4 = v106.h_part(ell4, 1)
    witnesses = []
    for t_value, *expected in zip(T_WITNESSES, CHART1_WITNESSES["R1"], CHART1_WITNESSES["C10"]):
        expected_map = {"R1": expected[0], "C10": expected[1]}
        s = {key: v106.slice_p(poly, t_value) for key, poly in ev.items()}
        sa2, sa1, sa0, sa4 = (v106.slice_p(poly, t_value) for poly in (a2, a1, a0, a4))
        e1, m1 = s[("ell", 1)], s[("mu", 1)]
        formed = {
            "R1": sa2*m1**2 - sa1*e1*m1 + sa0*e1**2,
            "C10": e1*s[("mu", 0)] - sa4*s[("ell", 0)]*m1,
        }
        sell = v106.slice_p(recovered["ell3"], t_value)
        if sell.degree() != CHART1_P_DEGREES["ell3"]:
            raise RuntimeError("the ell3 p-degree dropped")
        row = {"t": t_value, "ell3_p_degree": sell.degree()}
        for name, poly in formed.items():
            univariate = sp.Poly(poly.as_expr(), p_symbol, modulus=PRIME)
            if univariate.degree() != CHART1_P_DEGREES[name]:
                raise RuntimeError("a chart-1 p-degree dropped: "+name)
            value = v105.sylvester_mod(sell, univariate)
            if value != expected_map[name]:
                raise RuntimeError("a chart-1 p-resultant witness changed: "+name)
            row[name+"_p_degree"] = univariate.degree()
            row[name+"_Res_p_against_ell3_mod101"] = value
        witnesses.append(row)
    if any(len({row[name+"_Res_p_against_ell3_mod101"] for row in witnesses}) < 2 for name in CHART1_WITNESSES):
        raise RuntimeError("a chart-1 t-resultant looks constant")
    return json.dumps({
        "A1_and_A0_are_h_free": True,
        "recovered_ell3_core_sha256": ELL3_CORE_SHA,
        "recovered_ell2_core_sha256": ELL2_CORE_SHA,
        "recovered_mu4_core_sha256": MU4_CORE_SHA,
        "recovered_mu3_core_sha256": MU3_CORE_SHA,
        "recovered_mu2_core_sha256": MU2_CORE_SHA,
        "uncleared_p_degrees": CHART1_P_DEGREES,
        "witnesses": witnesses,
    }, sort_keys=True)


def build_certificate():
    inputs = load_inputs()
    parent_helper = inputs["v109_route"]["q2_chart2_unique_h"]
    reduced = inputs["v105_route"]["q2_repair_full_reduction"]["corrected_reduction"]
    chart = json.loads(chart1_json(json.dumps(reduced, sort_keys=True)))
    out = {
        "schema": "v110_q2_chart1_unique_h_v1",
        "status": "Q2_CHART1_REDUCED_TO_ELL3_ELL2_MU4_MU3_MU2_AND_TWO_UNIQUE_H_CONDITIONS__CONFINED_NOT_EXCLUDED__ALL_GATES_OPEN",
        "input_core_hashes": {k: v[1] for k, v in PARENTS.items()},
        "bound_v109_helper_core": PARENT_HELPER_CORE,
        "bound_v105_helper_core": V105_HELPER_CORE,
        "chart1_reduction_theorem": chart1_reduction_theorem(),
        "regular_chart_1": {
            "pivot": "ell_4=ell_3=ell_2=0 and ell_1!=0",
            "unique_h_from_ell4": True,
            "equivalent_to": "ell_3=ell_2=mu_4=mu_3=mu_2=0, ell_1!=0, then R1=C10=0 at that h",
            "A1_and_A0_are_h_free": chart["A1_and_A0_are_h_free"],
            "recovered_v107_ell3_ell2_mu4_mu3_mu2_cores": True,
            "recovered_ell3_core_sha256": chart["recovered_ell3_core_sha256"],
            "recovered_ell2_core_sha256": chart["recovered_ell2_core_sha256"],
            "recovered_mu4_core_sha256": chart["recovered_mu4_core_sha256"],
            "recovered_mu3_core_sha256": chart["recovered_mu3_core_sha256"],
            "recovered_mu2_core_sha256": chart["recovered_mu2_core_sha256"],
            "uncleared_p_degrees": chart["uncleared_p_degrees"],
            "two_p_resultants_against_ell3_nonzero": True,
            "witnesses": chart["witnesses"],
            "chart_solved": False, "chart_excluded": False,
            "proof": "On Q2, ell_4=0 fixes a unique h. Chart 1 also requires ell_3=ell_2=0. Then C14=ell_1 mu_4, C13=ell_1 mu_3 and C12=ell_1 mu_2, so on ell_1!=0 those vanishings force mu_4=mu_3=mu_2=0. The remaining conditions are R1 and C10 at that h. A1 and A0 are h-free, so those two polynomials are explicit combinations of the V107 linear evaluations, with clearing a^4 R1 and a^5 C10. The V107 ell_3, ell_2, mu_4, mu_3 and mu_2 cores are recovered by hash. The uncleared p-degrees 37,38 are attained at t=2,3,5,7; each specialized Sylvester determinant against the ell_3 core is nonzero and nonconstant in t. Chart 1 therefore lies in the common zeros of those five parent cores and two further nonzero (t,p) conditions. That locus is not proved empty. Charts 3,2,0, chart 4, zero-slope and Q1 are not decided here.",
        },
        "untouched_charts": {
            "zero_slope_excluded": False,
            "regular_chart_3_excluded": False,
            "regular_chart_2_excluded": False,
            "regular_chart_4_common_zeros_decided": False,
            "regular_chart_0_solved_or_excluded": False,
            "Q1_advanced": False,
            "height_37_148_target_systems_solved": False,
        },
        "preserved_frontier": copy.deepcopy(parent_helper["preserved_frontier"]),
        "terminal_decision": {
            "bounded_F110_chart1_unique_h_step_completed": True,
            "Q2_solved": False, "Q2_excluded": False, "Q1_or_target_systems_solved": False,
            "actual_nonzero_original_section_constructed": False, "original_exact_MW_rank_computed": False,
            "covariant_action_repair_constructed": False, "same_action_microscopic_parent_accepted": False,
            "theory_complete": False, "closed_gates": [],
        },
        "primary_sources": [
            {"url": "https://math.berkeley.edu/~bernd/cbms.pdf",
             "use": "Chapter4 gives the Sylvester resultant. V110 uses explicit p-resultants of the unique-h chart-1 residuals against the V107 ell_3 core, with fixed degrees attained, not a modular affine no-point search."},
            {"url": "https://docs.sympy.org/latest/modules/polys/internals.html",
             "use": "The V105 ring conversion and V107 linear evaluations are reused. V110 only combines those evaluations at the unique h and slices the p-univariates."},
            {"url": "https://arxiv.org/pdf/0907.0298",
             "use": "The inherited elliptic-surface height framework is retained. This step confines regular chart 1 and does not change rank, height targets, or physical gates."},
        ],
    }
    out["core_sha256"] = canonical_sha(out)
    return out


def validate_certificate(report):
    if report.get("core_sha256") != canonical_sha(report) or report != build_certificate():
        raise RuntimeError("V110 chart-1 arithmetic, lineage or scientific scope changed")


if __name__ == "__main__":
    result = build_certificate()
    print(json.dumps({"core": result["core_sha256"], "theorem": result["chart1_reduction_theorem"],
                      "witnesses": result["regular_chart_1"]["witnesses"]}, indent=2))
