"""F111: regular chart 0 after the V106 unique-h substitution."""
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
import v110_q2_chart1_unique_h_audit as parent

ROOT = Path(__file__).resolve().parent
PARENTS = {
    "v110_route": ("SUSY_V110_Q2_CHART1_UNIQUE_H_AUDIT.json", "fc1e1616dec6fe21e909a8490fa79b2fc7ea05cfd4084344a981d28cd68b0f3d"),
    "v110_master": ("SUSY_V110_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.json", "3c8a2ef7655f6ed3c080a704467f60eba075c3f42cbc086bb852b0047d2fa33b"),
}
PARENT_OBLIGATION = "F111_REMAINING_REGULAR_CHARTS_CHART4_Q1_AND_COVARIANT_ACTION_REPAIR"
PARENT_HELPER_CORE = "4a7fd20b580633b5f4a323525b5316c29a9daf8b017e90202b566de17e6c26a5"
V105_HELPER_CORE = "feac12b210706c2d64b1a7a280f38b13412d45128864be4d31070557b185806c"
V105_ROUTE_CORE = "75d6be819200079760202dd9cd4dadf13cb0978717edf677149caa00eb8aa045"
PRIME = 101
T_WITNESSES = (2, 3, 5, 7)
ELL3_CORE_SHA = "e20c41c1ccf06af83d55b0d55906f7f07d741513861c039370b0cbe0907020e5"
ELL2_CORE_SHA = "9074ad132e4a9db11ec0d1387ba2224b7e78d0c30a277d3ad1ff3cc87ca0178d"
ELL1_CORE_SHA = "dfd5f13b7b330eb7c0beaae91fb49ab58af019fd16cfb6155771254799716844"
MU4_CORE_SHA = "e6a3f0fb19271c1b0542cb73dcf68b212549cd2b43b2707a8d74f1b63bbaec35"
MU3_CORE_SHA = "b6282acab9c9204216d6b4bcf62bc402a4aa242a1be55219f841b33d781cf934"
MU2_CORE_SHA = "7609602844ec70987d89db4261cd487e23b3ba03054f94f574aa344dd0b98ac1"
MU1_CORE_SHA = "138532a636fa772a72a0538ffa4892e13e2c8db297746e17566191a0bf663b03"
CHART0_P_DEGREES = {"ell3": 7, "R0": 45}
CHART0_WITNESSES = {"R0": [42, 23, 1, 85]}
canonical_sha, file_sha = common.canonical_sha, common.file_sha
p_symbol = v105.p


def load_inputs():
    bound = {key: common.load_bound(ROOT/name, core) for key, (name, core) in PARENTS.items()}
    route, master = bound["v110_route"], bound["v110_master"]
    if master["input_core_hashes"]["v110_route"] != PARENTS["v110_route"][1]:
        raise RuntimeError("the immutable V110 master-to-route edge changed")
    if route["next_required_action"]["id"] != PARENT_OBLIGATION:
        raise RuntimeError("the original F111 obligation changed")
    for key, base in (("v110_route", "susy_v110_q2_chart1_unique_h_audit"),
                      ("v110_master", "susy_v110_multipath_g1_frontier_master_audit")):
        report = bound[key]
        for name, pin in ((base+".py", "generator_sha256"), ("test_"+base+".py", "test_sha256")):
            if file_sha(ROOT/name) != report["artifact_hashes"][pin]:
                raise RuntimeError("frozen V110 integration source/test changed: "+name)
    for name, sha in route["artifact_hashes"].items():
        if name.endswith(".py") and file_sha(ROOT/name) != sha:
            raise RuntimeError("frozen V110 helper source/test changed: "+name)
    helper = route["q2_chart1_unique_h"]
    if helper.get("core_sha256") != PARENT_HELPER_CORE or canonical_sha(helper) != PARENT_HELPER_CORE:
        raise RuntimeError("the bound V110 helper core changed")
    if helper != parent.build_certificate():
        raise RuntimeError("the bound V110 helper differs from its fresh derivation")
    v105_route = common.load_bound(ROOT/"SUSY_V105_Q2_REPAIR_FULL_REDUCTION_AUDIT.json", V105_ROUTE_CORE)
    if v105_route["q2_repair_full_reduction"].get("core_sha256") != V105_HELPER_CORE:
        raise RuntimeError("the V105 helper bound by this line changed")
    bound["v105_route"] = v105_route
    return bound


def chart0_reduction_theorem():
    a2, a1, a0, a, e4, e3, e2, e1, e0, m4, m3, m2, m1, m0 = sp.symbols("a2 a1 a0 a e4 e3 e2 e1 e0 m4 m3 m2 m1 m0")
    c04 = e0*m4 - e4*m0
    c03 = e0*m3 - e3*m0
    c02 = e0*m2 - e2*m0
    c01 = e0*m1 - e1*m0
    r0 = a2*m0**2 - a1*e0*m0 + a0*e0**2
    ev_e0, ev_m0 = a**2*e0, a**3*m0
    identities = [
        sp.expand(c04.subs(e4, 0) - e0*m4),
        sp.expand(c03.subs(e3, 0) - e0*m3),
        sp.expand(c02.subs(e2, 0) - e0*m2),
        sp.expand(c01.subs(e1, 0) - e0*m1),
        sp.expand(a**6*r0 - (a2*ev_m0**2 - a1*a*ev_e0*ev_m0 + a0*(a**2)*ev_e0**2)),
    ]
    if identities != [0]*5:
        raise RuntimeError("the chart-0 reduction identities failed")
    return {
        "on_earlier_ell_zero": "C04=ell0 mu4, C03=ell0 mu3, C02=ell0 mu2, C01=ell0 mu1",
        "C0j_vanish_iff_mu_j_vanish_when_ell0_nonzero": True,
        "remaining_equations_after_unique_h": ["ell_3=0", "ell_2=0", "ell_1=0", "mu_4=0", "mu_3=0", "mu_2=0", "mu_1=0", "R0=0"],
        "cleared_R0_is_a6_R0": True,
        "chart0_requires_ell0_nonzero": True,
        "checked_abstract_identity_residuals": [str(z) for z in identities],
    }


@lru_cache(maxsize=2)
def chart0_json(reduced_json):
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
        ("ell1", ("ell", 1), ELL1_CORE_SHA, [21, 3]),
        ("mu4", ("mu", 4), MU4_CORE_SHA, [18, 2]),
        ("mu3", ("mu", 3), MU3_CORE_SHA, [18, 2]),
        ("mu2", ("mu", 2), MU2_CORE_SHA, [18, 3]),
        ("mu1", ("mu", 1), MU1_CORE_SHA, [18, 3]),
    ):
        core, tp, mp = v105.clear_nonzero_factors(ev[key], M)
        if v105.sparse_sha(core) != expected or [tp, mp] != clears:
            raise RuntimeError("a chart-0 parent core was not recovered: "+name)
        recovered[name] = core
    a4 = v106.h_part(ell4, 1)
    witnesses = []
    for t_value, expected in zip(T_WITNESSES, CHART0_WITNESSES["R0"]):
        s = {key: v106.slice_p(poly, t_value) for key, poly in ev.items()}
        sa2, sa1, sa0, sa4 = (v106.slice_p(poly, t_value) for poly in (a2, a1, a0, a4))
        e0, m0 = s[("ell", 0)], s[("mu", 0)]
        formed = sa2*m0**2 - sa1*sa4*e0*m0 + sa0*(sa4**2)*e0**2
        sell = v106.slice_p(recovered["ell3"], t_value)
        if sell.degree() != CHART0_P_DEGREES["ell3"]:
            raise RuntimeError("the ell3 p-degree dropped")
        univariate = sp.Poly(formed.as_expr(), p_symbol, modulus=PRIME)
        if univariate.degree() != CHART0_P_DEGREES["R0"]:
            raise RuntimeError("the chart-0 R0 p-degree dropped")
        value = v105.sylvester_mod(sell, univariate)
        if value != expected:
            raise RuntimeError("the chart-0 R0 p-resultant witness changed")
        witnesses.append({"t": t_value, "ell3_p_degree": sell.degree(),
                          "R0_p_degree": univariate.degree(), "R0_Res_p_against_ell3_mod101": value})
    if len({row["R0_Res_p_against_ell3_mod101"] for row in witnesses}) < 2:
        raise RuntimeError("the chart-0 t-resultant looks constant")
    return json.dumps({
        "A1_and_A0_are_h_free": True,
        "recovered_ell3_core_sha256": ELL3_CORE_SHA,
        "recovered_ell2_core_sha256": ELL2_CORE_SHA,
        "recovered_ell1_core_sha256": ELL1_CORE_SHA,
        "recovered_mu4_core_sha256": MU4_CORE_SHA,
        "recovered_mu3_core_sha256": MU3_CORE_SHA,
        "recovered_mu2_core_sha256": MU2_CORE_SHA,
        "recovered_mu1_core_sha256": MU1_CORE_SHA,
        "uncleared_p_degrees": CHART0_P_DEGREES,
        "witnesses": witnesses,
    }, sort_keys=True)


def build_certificate():
    inputs = load_inputs()
    parent_helper = inputs["v110_route"]["q2_chart1_unique_h"]
    reduced = inputs["v105_route"]["q2_repair_full_reduction"]["corrected_reduction"]
    chart = json.loads(chart0_json(json.dumps(reduced, sort_keys=True)))
    out = {
        "schema": "v111_q2_chart0_unique_h_v1",
        "status": "Q2_CHART0_REDUCED_TO_SEVEN_PARENT_CORES_AND_R0__CONFINED_NOT_EXCLUDED__ALL_GATES_OPEN",
        "input_core_hashes": {k: v[1] for k, v in PARENTS.items()},
        "bound_v110_helper_core": PARENT_HELPER_CORE,
        "bound_v105_helper_core": V105_HELPER_CORE,
        "chart0_reduction_theorem": chart0_reduction_theorem(),
        "regular_chart_0": {
            "pivot": "ell_4=ell_3=ell_2=ell_1=0 and ell_0!=0",
            "unique_h_from_ell4": True,
            "equivalent_to": "ell_3=ell_2=ell_1=mu_4=mu_3=mu_2=mu_1=0, ell_0!=0, then R0=0 at that h",
            "A1_and_A0_are_h_free": chart["A1_and_A0_are_h_free"],
            "recovered_v107_ell3_ell2_ell1_mu4_mu3_mu2_mu1_cores": True,
            "recovered_ell3_core_sha256": chart["recovered_ell3_core_sha256"],
            "recovered_ell2_core_sha256": chart["recovered_ell2_core_sha256"],
            "recovered_ell1_core_sha256": chart["recovered_ell1_core_sha256"],
            "recovered_mu4_core_sha256": chart["recovered_mu4_core_sha256"],
            "recovered_mu3_core_sha256": chart["recovered_mu3_core_sha256"],
            "recovered_mu2_core_sha256": chart["recovered_mu2_core_sha256"],
            "recovered_mu1_core_sha256": chart["recovered_mu1_core_sha256"],
            "uncleared_p_degrees": chart["uncleared_p_degrees"],
            "one_p_resultant_against_ell3_nonzero": True,
            "witnesses": chart["witnesses"],
            "chart_solved": False, "chart_excluded": False,
            "proof": "On Q2, ell_4=0 fixes a unique h. Chart 0 also requires ell_3=ell_2=ell_1=0. Then C04=ell_0 mu_4, C03=ell_0 mu_3, C02=ell_0 mu_2 and C01=ell_0 mu_1, so on ell_0!=0 those vanishings force mu_4=mu_3=mu_2=mu_1=0. The remaining condition is R0 at that h. A1 and A0 are h-free, so R0 is the explicit combination A2 ev(mu_0)^2 - A1 a ev(ell_0) ev(mu_0) + A0 a^2 ev(ell_0)^2, which is a^6 R0. Seven V107 cores are recovered by hash. The uncleared R0 p-degree 45 is attained at t=2,3,5,7; the specialized Sylvester determinants against the ell_3 core are 42,23,1,85, hence nonzero and nonconstant in t. Chart 0 therefore lies in the common zeros of those seven parent cores and one further nonzero (t,p) condition. That locus is not proved empty. Charts 3,2,1, chart 4, zero-slope and Q1 are not decided here.",
        },
        "untouched_charts": {
            "zero_slope_excluded": False,
            "regular_charts_3_2_1_excluded": False,
            "regular_chart_4_common_zeros_decided": False,
            "Q1_advanced": False,
            "height_37_148_target_systems_solved": False,
        },
        "preserved_frontier": copy.deepcopy(parent_helper["preserved_frontier"]),
        "terminal_decision": {
            "bounded_F111_chart0_unique_h_step_completed": True,
            "Q2_solved": False, "Q2_excluded": False, "Q1_or_target_systems_solved": False,
            "actual_nonzero_original_section_constructed": False, "original_exact_MW_rank_computed": False,
            "covariant_action_repair_constructed": False, "same_action_microscopic_parent_accepted": False,
            "theory_complete": False, "closed_gates": [],
        },
        "primary_sources": [
            {"url": "https://math.berkeley.edu/~bernd/cbms.pdf",
             "use": "Chapter4 gives the Sylvester resultant. V111 uses the explicit p-resultant of unique-h R0 against the V107 ell_3 core, with a fixed degree attained, not a modular affine no-point search."},
            {"url": "https://docs.sympy.org/latest/modules/polys/internals.html",
             "use": "The V105 ring conversion and V107 linear evaluations are reused. V111 only combines those evaluations at the unique h and slices the p-univariates."},
            {"url": "https://arxiv.org/pdf/0907.0298",
             "use": "The inherited elliptic-surface height framework is retained. This step confines regular chart 0 and does not change rank, height targets, or physical gates."},
        ],
    }
    out["core_sha256"] = canonical_sha(out)
    return out


def validate_certificate(report):
    if report.get("core_sha256") != canonical_sha(report) or report != build_certificate():
        raise RuntimeError("V111 chart-0 arithmetic, lineage or scientific scope changed")


if __name__ == "__main__":
    result = build_certificate()
    print(json.dumps({"core": result["core_sha256"], "theorem": result["chart0_reduction_theorem"],
                      "witnesses": result["regular_chart_0"]["witnesses"]}, indent=2))
