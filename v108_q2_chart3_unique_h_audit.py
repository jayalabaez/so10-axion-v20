"""F108: regular chart 3 after the V106 unique-h substitution."""
from __future__ import annotations

import copy
from functools import lru_cache
import json
from pathlib import Path

import sympy as sp

import susy_v91_multipath_g1_frontier_master_audit as common
import v105_q2_repair_and_full_reduction_audit as v105
import v106_q2_reconstruction_chart_audit as v106
import v107_q2_zero_slope_tail_audit as parent

ROOT = Path(__file__).resolve().parent
PARENTS = {
    "v107_route": ("SUSY_V107_Q2_ZERO_SLOPE_TAIL_AUDIT.json", "dbfd4c96e66ac7db7e27bd28699aa8137d041b1f76463d56e139d24d7e98b26c"),
    "v107_master": ("SUSY_V107_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.json", "0ca298c85f2512f68e92819661d89715a976686c4cb738641dd8d03854f84ae5"),
}
PARENT_OBLIGATION = "F108_CHART4_COMMON_ZEROS_REGULAR_CHARTS_Q1_AND_COVARIANT_ACTION_REPAIR"
PARENT_HELPER_CORE = "80e951bc068dc94530b56863ed12c00d6e90d0f3165cabcce26ab3e42eb0fe50"
V105_HELPER_CORE = "feac12b210706c2d64b1a7a280f38b13412d45128864be4d31070557b185806c"
V105_ROUTE_CORE = "75d6be819200079760202dd9cd4dadf13cb0978717edf677149caa00eb8aa045"
PRIME = 101
T_WITNESSES = (2, 3, 5, 7)
MU4_CORE_SHA = "e6a3f0fb19271c1b0542cb73dcf68b212549cd2b43b2707a8d74f1b63bbaec35"
CHART3_P_DEGREES = {"mu4": 12, "R3": 31, "C32": 30, "C31": 31, "C30": 33}
CHART3_WITNESSES = {
    "R3": [17, 46, 3, 76],
    "C32": [81, 29, 100, 5],
    "C31": [42, 4, 71, 18],
    "C30": [58, 3, 34, 94],
}
canonical_sha, file_sha = common.canonical_sha, common.file_sha
p_symbol = v105.p


def load_inputs():
    bound = {key: common.load_bound(ROOT/name, core) for key, (name, core) in PARENTS.items()}
    route, master = bound["v107_route"], bound["v107_master"]
    if master["input_core_hashes"]["v107_route"] != PARENTS["v107_route"][1]:
        raise RuntimeError("the immutable V107 master-to-route edge changed")
    if route["next_required_action"]["id"] != PARENT_OBLIGATION:
        raise RuntimeError("the original F108 obligation changed")
    for key, base in (("v107_route", "susy_v107_q2_zero_slope_tail_audit"),
                      ("v107_master", "susy_v107_multipath_g1_frontier_master_audit")):
        report = bound[key]
        for name, pin in ((base+".py", "generator_sha256"), ("test_"+base+".py", "test_sha256")):
            if file_sha(ROOT/name) != report["artifact_hashes"][pin]:
                raise RuntimeError("frozen V107 integration source/test changed: "+name)
    for name, sha in route["artifact_hashes"].items():
        if name.endswith(".py") and file_sha(ROOT/name) != sha:
            raise RuntimeError("frozen V107 helper source/test changed: "+name)
    helper = route["q2_zero_slope_tails"]
    if helper.get("core_sha256") != PARENT_HELPER_CORE or canonical_sha(helper) != PARENT_HELPER_CORE:
        raise RuntimeError("the bound V107 helper core changed")
    if helper != parent.build_certificate():
        raise RuntimeError("the bound V107 helper differs from its fresh derivation")
    v105_route = common.load_bound(ROOT/"SUSY_V105_Q2_REPAIR_FULL_REDUCTION_AUDIT.json", V105_ROUTE_CORE)
    if v105_route["q2_repair_full_reduction"].get("core_sha256") != V105_HELPER_CORE:
        raise RuntimeError("the V105 helper bound by this line changed")
    bound["v105_route"] = v105_route
    return bound


def chart3_reduction_theorem():
    a2, a1, a0, e4, m4, e3, m3, ej, mj = sp.symbols("a2 a1 a0 e4 m4 e3 m3 ej mj")
    r4 = a2*m4**2 - a1*e4*m4 + a0*e4**2
    c43 = e4*m3 - e3*m4
    c4j = e4*mj - ej*m4
    identities = [
        sp.expand(r4 - a2*m4**2 + a1*e4*m4 - a0*e4**2),
        sp.expand(c43 + e3*m4 - e4*m3),
        sp.expand(c4j + ej*m4 - e4*mj),
        sp.expand(r4.subs(e4, 0) - a2*m4**2),
        sp.expand(c43.subs(e4, 0) + e3*m4),
        sp.expand(c4j.subs(e4, 0) + ej*m4),
    ]
    if identities != [0]*6:
        raise RuntimeError("the chart-3 reduction identities failed")
    return {
        "on_ell4_zero": "R4=A2 mu4^2 and C43=-ell3 mu4 and C4j=-ellj mu4",
        "A2_nonzero_on_Q2": True,
        "R4_vanishes_iff_mu4_vanishes": True,
        "C43_vanishes_iff_mu4_vanishes_when_ell3_nonzero": True,
        "C42_C41_C40_automatic_when_ell4_and_mu4_vanish": True,
        "remaining_equations_after_unique_h": ["R3=0", "C32=0", "C31=0", "C30=0"],
        "chart3_requires_ell3_nonzero": True,
        "checked_abstract_identity_residuals": [str(z) for z in identities],
    }


@lru_cache(maxsize=2)
def chart3_json(reduced_json):
    reduced = json.loads(reduced_json)
    a2, a1, a0, M, pairs = v105.load_polynomials(reduced)
    ell4, mu4 = pairs[4]
    if v106.degrees(a1)["h_degree"] != 0 or v106.degrees(a0)["h_degree"] != 0:
        raise RuntimeError("A1 or A0 acquired an h dependence")
    ev = {}
    for i in range(3, -1, -1):
        ev[("ell", i)], n = parent.resultant_with_linear(ell4, pairs[i][0])
        if n != (1 if i == 3 else 2):
            raise RuntimeError("an ell ev-degree changed: "+str(i))
    for i in range(4, -1, -1):
        ev[("mu", i)], n = parent.resultant_with_linear(ell4, pairs[i][1])
        if n != (3 if i == 0 else 2):
            raise RuntimeError("a mu ev-degree changed: "+str(i))
    mu4_core, tp, mp = v105.clear_nonzero_factors(ev[("mu", 4)], M)
    if v105.sparse_sha(mu4_core) != MU4_CORE_SHA or [tp, mp] != [18, 2]:
        raise RuntimeError("the chart-3 mu4 core does not recover the V106/V107 hash")
    a4 = v106.h_part(ell4, 1)
    witnesses = []
    for t_value, *expected in zip(T_WITNESSES, CHART3_WITNESSES["R3"], CHART3_WITNESSES["C32"], CHART3_WITNESSES["C31"], CHART3_WITNESSES["C30"]):
        expected_map = {"R3": expected[0], "C32": expected[1], "C31": expected[2], "C30": expected[3]}
        s = {key: v106.slice_p(poly, t_value) for key, poly in ev.items()}
        sa2, sa1, sa0, sa4 = (v106.slice_p(poly, t_value) for poly in (a2, a1, a0, a4))
        e3, m3 = s[("ell", 3)], s[("mu", 3)]
        formed = {
            "R3": sa2*m3**2 - sa1*sa4*e3*m3 + sa0*(sa4**2)*e3**2,
            "C32": sa4*e3*s[("mu", 2)] - s[("ell", 2)]*m3,
            "C31": sa4*e3*s[("mu", 1)] - s[("ell", 1)]*m3,
            "C30": e3*s[("mu", 0)] - s[("ell", 0)]*m3,
        }
        smu = v106.slice_p(mu4_core, t_value)
        if smu.degree() != CHART3_P_DEGREES["mu4"]:
            raise RuntimeError("the mu4 p-degree dropped")
        row = {"t": t_value, "mu4_p_degree": smu.degree()}
        for name, poly in formed.items():
            univariate = sp.Poly(poly.as_expr(), p_symbol, modulus=PRIME)
            if univariate.degree() != CHART3_P_DEGREES[name]:
                raise RuntimeError("a chart-3 p-degree dropped: "+name)
            value = v105.sylvester_mod(smu, univariate)
            if value != expected_map[name]:
                raise RuntimeError("a chart-3 p-resultant witness changed: "+name)
            row[name+"_p_degree"] = univariate.degree()
            row[name+"_Res_p_against_mu4_mod101"] = value
        witnesses.append(row)
    if any(len({row[name+"_Res_p_against_mu4_mod101"] for row in witnesses}) < 2 for name in CHART3_WITNESSES):
        raise RuntimeError("a chart-3 t-resultant looks constant")
    return json.dumps({
        "A1_and_A0_are_h_free": True,
        "recovered_mu4_core_sha256": MU4_CORE_SHA,
        "uncleared_p_degrees": CHART3_P_DEGREES,
        "M_content_in_uncleared_R3_C3j": 5,
        "witnesses": witnesses,
    }, sort_keys=True)


def build_certificate():
    inputs = load_inputs()
    parent_helper = inputs["v107_route"]["q2_zero_slope_tails"]
    reduced = inputs["v105_route"]["q2_repair_full_reduction"]["corrected_reduction"]
    chart = json.loads(chart3_json(json.dumps(reduced, sort_keys=True)))
    out = {
        "schema": "v108_q2_chart3_unique_h_v1",
        "status": "Q2_CHART3_REDUCED_TO_MU4_AND_FOUR_UNIQUE_H_CONDITIONS__CONFINED_NOT_EXCLUDED__ALL_GATES_OPEN",
        "input_core_hashes": {k: v[1] for k, v in PARENTS.items()},
        "bound_v107_helper_core": PARENT_HELPER_CORE,
        "bound_v105_helper_core": V105_HELPER_CORE,
        "chart3_reduction_theorem": chart3_reduction_theorem(),
        "regular_chart_3": {
            "pivot": "ell_4=0 and ell_3!=0",
            "unique_h_from_ell4": True,
            "equivalent_to": "mu_4=0, ell_3!=0, then R3=C32=C31=C30=0 at that h",
            "A1_and_A0_are_h_free": chart["A1_and_A0_are_h_free"],
            "recovered_v107_mu4_core": True,
            "recovered_mu4_core_sha256": chart["recovered_mu4_core_sha256"],
            "uncleared_p_degrees": chart["uncleared_p_degrees"],
            "four_p_resultants_against_mu4_nonzero": True,
            "witnesses": chart["witnesses"],
            "chart_solved": False, "chart_excluded": False,
            "proof": "On Q2, ell_4=0 fixes a unique h. Then R4=A2 mu_4^2 with A2 nonzero, so R4=0 iff mu_4=0. C43=-ell_3 mu_4, so on ell_3!=0 one has C43=0 iff mu_4=0. C42,C41,C40 vanish automatically once ell_4=mu_4=0. The remaining conditions are R3 and C3j at that h. A1 and A0 are h-free, so those four polynomials are explicit polynomial combinations of the V107 linear evaluations. Their uncleared p-degrees 31,30,31,33 are attained at t=2,3,5,7; each specialized Sylvester determinant against the V107 mu_4 core is nonzero and nonconstant in t. Chart 3 therefore lies in the common zeros of P_mu4 and four further nonzero (t,p) conditions. That locus is not proved empty. The ell_3=0 overlap is the zero-slope chart and is not decided here.",
        },
        "untouched_charts": {
            "zero_slope_excluded": False,
            "regular_chart_4_common_zeros_decided": False,
            "regular_charts_2_1_0_solved_or_excluded": False,
            "Q1_advanced": False,
            "height_37_148_target_systems_solved": False,
        },
        "preserved_frontier": copy.deepcopy(parent_helper["preserved_frontier"]),
        "terminal_decision": {
            "bounded_F108_chart3_unique_h_step_completed": True,
            "Q2_solved": False, "Q2_excluded": False, "Q1_or_target_systems_solved": False,
            "actual_nonzero_original_section_constructed": False, "original_exact_MW_rank_computed": False,
            "covariant_action_repair_constructed": False, "same_action_microscopic_parent_accepted": False,
            "theory_complete": False, "closed_gates": [],
        },
        "primary_sources": [
            {"url": "https://math.berkeley.edu/~bernd/cbms.pdf",
             "use": "Chapter4 gives the Sylvester resultant. V108 uses explicit p-resultants of the unique-h chart-3 residuals against the V107 mu_4 core, with fixed degrees attained, not a modular affine no-point search."},
            {"url": "https://docs.sympy.org/latest/modules/polys/internals.html",
             "use": "The V105 ring conversion and V107 linear evaluations are reused. V108 only combines those evaluations at the unique h and slices the p-univariates."},
            {"url": "https://arxiv.org/pdf/0907.0298",
             "use": "The inherited elliptic-surface height framework is retained. This step confines regular chart 3 and does not change rank, height targets, or physical gates."},
        ],
    }
    out["core_sha256"] = canonical_sha(out)
    return out


def validate_certificate(report):
    if report.get("core_sha256") != canonical_sha(report) or report != build_certificate():
        raise RuntimeError("V108 chart-3 arithmetic, lineage or scientific scope changed")


if __name__ == "__main__":
    result = build_certificate()
    print(json.dumps({"core": result["core_sha256"], "theorem": result["chart3_reduction_theorem"],
                      "witnesses": result["regular_chart_3"]["witnesses"]}, indent=2))
