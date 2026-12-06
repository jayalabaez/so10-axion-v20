"""F107: remaining zero-slope Res_h(ell_4, ell_i/mu_j) tails on Q2."""
from __future__ import annotations

import copy
from functools import lru_cache
import json
from pathlib import Path

import sympy as sp

import susy_v91_multipath_g1_frontier_master_audit as common
import v105_q2_repair_and_full_reduction_audit as v105
import v106_q2_reconstruction_chart_audit as parent

ROOT = Path(__file__).resolve().parent
PARENTS = {
    "v106_route": ("SUSY_V106_Q2_RECONSTRUCTION_CHART_AUDIT.json", "86725919141794239e1d8bf96bda76897ecb25a09baba325dee1668644b530dc"),
    "v106_master": ("SUSY_V106_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.json", "e1788f1d857ecf256bdde64b31e0ed4f1ee78431e35ee7e80111cdfd361526be"),
}
PARENT_OBLIGATION = "F107_REMAINING_Q2_CHARTS_ZERO_SLOPE_TAILS_Q1_AND_COVARIANT_ACTION_REPAIR"
PARENT_HELPER_CORE = "51435df94ec7c961c5945bf90491bb017046d902d1d74bff48d36aa2a4803745"
V105_HELPER_CORE = "feac12b210706c2d64b1a7a280f38b13412d45128864be4d31070557b185806c"
V105_ROUTE_CORE = "75d6be819200079760202dd9cd4dadf13cb0978717edf677149caa00eb8aa045"
PRIME = 101
T_WITNESSES = (2, 3, 5, 7)
TAIL_SPECS = {
    "ell3": {"h_input_degree": 1, "p_degree": 7, "t_degree": 14, "term_count": 94, "removed_t_M_powers": [12, 2], "against_ell3": None},
    "ell2": {"h_input_degree": 2, "p_degree": 12, "t_degree": 24, "term_count": 580, "removed_t_M_powers": [21, 3], "against_ell3": [62, 80, 19, 85]},
    "ell1": {"h_input_degree": 2, "p_degree": 13, "t_degree": 25, "term_count": 691, "removed_t_M_powers": [21, 3], "against_ell3": [63, 41, 100, 58]},
    "ell0": {"h_input_degree": 2, "p_degree": 15, "t_degree": 30, "term_count": 1360, "removed_t_M_powers": [21, 3], "against_ell3": [54, 44, 20, 13]},
    "mu4": {"h_input_degree": 2, "p_degree": 12, "t_degree": 24, "term_count": 582, "removed_t_M_powers": [18, 2], "against_ell3": [1, 80, 6, 52]},
    "mu3": {"h_input_degree": 2, "p_degree": 13, "t_degree": 25, "term_count": 705, "removed_t_M_powers": [18, 2], "against_ell3": [27, 39, 13, 58]},
    "mu2": {"h_input_degree": 2, "p_degree": 14, "t_degree": 26, "term_count": 844, "removed_t_M_powers": [18, 3], "against_ell3": [64, 39, 57, 85]},
    "mu1": {"h_input_degree": 2, "p_degree": 13, "t_degree": 26, "term_count": 809, "removed_t_M_powers": [18, 3], "against_ell3": [39, 3, 58, 68]},
    "mu0": {"h_input_degree": 3, "p_degree": 18, "t_degree": 36, "term_count": 2978, "removed_t_M_powers": [27, 4], "against_ell3": [2, 40, 92, 32]},
}
canonical_sha, file_sha = common.canonical_sha, common.file_sha


def load_inputs():
    bound = {key: common.load_bound(ROOT/name, core) for key, (name, core) in PARENTS.items()}
    route, master = bound["v106_route"], bound["v106_master"]
    if master["input_core_hashes"]["v106_route"] != PARENTS["v106_route"][1]:
        raise RuntimeError("the immutable V106 master-to-route edge changed")
    if route["next_required_action"]["id"] != PARENT_OBLIGATION:
        raise RuntimeError("the original F107 obligation changed")
    for key, base in (("v106_route", "susy_v106_q2_reconstruction_chart_audit"),
                      ("v106_master", "susy_v106_multipath_g1_frontier_master_audit")):
        report = bound[key]
        for name, pin in ((base+".py", "generator_sha256"), ("test_"+base+".py", "test_sha256")):
            if file_sha(ROOT/name) != report["artifact_hashes"][pin]:
                raise RuntimeError("frozen V106 integration source/test changed: "+name)
    for name, sha in route["artifact_hashes"].items():
        if name.endswith(".py") and file_sha(ROOT/name) != sha:
            raise RuntimeError("frozen V106 helper source/test changed: "+name)
    helper = route["q2_reconstruction_charts"]
    if helper.get("core_sha256") != PARENT_HELPER_CORE or canonical_sha(helper) != PARENT_HELPER_CORE:
        raise RuntimeError("the bound V106 helper core changed")
    if helper != parent.build_certificate():
        raise RuntimeError("the bound V106 helper differs from its fresh derivation")
    v105_route = common.load_bound(ROOT/"SUSY_V105_Q2_REPAIR_FULL_REDUCTION_AUDIT.json", V105_ROUTE_CORE)
    if v105_route["q2_repair_full_reduction"].get("core_sha256") != V105_HELPER_CORE:
        raise RuntimeError("the V105 helper bound by V106 changed")
    bound["v105_route"] = v105_route
    return bound


def resultant_with_linear(linear, other):
    a, b = parent.h_part(linear, 1), parent.h_part(linear, 0)
    n = max((pw[3] for pw in other), default=0)
    total = v105.RING.zero
    for k in range(n+1):
        total += parent.h_part(other, k)*(a**(n-k))*((-b)**k)
    return total, n


def linear_power_resultant_theorem():
    a, b, h = sp.symbols("a b h")
    residuals = []
    for degree, coeffs in ((1, sp.symbols("c0 c1")), (2, sp.symbols("c0 c1 c2")), (3, sp.symbols("c0 c1 c2 c3"))):
        other = sum(coeff*h**k for k, coeff in enumerate(coeffs))
        formula = sum(coeffs[k]*a**(degree-k)*((-b)**k) for k in range(degree+1))
        evaluation = sp.together(sp.expand(a**degree*other.subs(h, -b/a))-formula)
        residuals.append(str(sp.expand(evaluation)))
    if residuals != ["0", "0", "0"]:
        raise RuntimeError("the linear power-resultant identities failed")
    return {"formula": "a^n f(-b/a)=sum c_k a^{n-k} (-b)^k for f=sum c_k h^k; this vanishes iff Res_h(a h+b, f)=0 when a!=0",
            "checked_degrees": [1, 2, 3], "checked_abstract_identity_residuals": residuals,
            "sylvester_sign_is_not_used_for_vanishing": True}


@lru_cache(maxsize=2)
def tail_json(reduced_json, parent_zero_json):
    reduced = json.loads(reduced_json)
    parent_zero = json.loads(parent_zero_json)
    _a2, _a1, _a0, M, pairs = v105.load_polynomials(reduced)
    ell4 = pairs[4][0]
    targets = [("ell"+str(i), pairs[i][0]) for i in (3, 2, 1, 0)]
    targets += [("mu"+str(i), pairs[i][1]) for i in (4, 3, 2, 1, 0)]
    cores = {}
    rows = []
    for name, poly in targets:
        spec = TAIL_SPECS[name]
        raw, n = resultant_with_linear(ell4, poly)
        if n != spec["h_input_degree"]:
            raise RuntimeError("a zero-slope input h-degree changed: "+name)
        core, tp, mp = v105.clear_nonzero_factors(raw, M)
        info = parent.degrees(core)
        if [tp, mp] != spec["removed_t_M_powers"] or info["p_degree"] != spec["p_degree"] or info["t_degree"] != spec["t_degree"] or info["term_count"] != spec["term_count"] or info["h_degree"] != 0:
            raise RuntimeError("a zero-slope tail core changed: "+name)
        powers = next(iter(core)) if len(core) == 1 else None
        if powers is not None and not any(powers):
            raise RuntimeError("a tail core is a unit on Q2, which would exclude zero-slope and must be reviewed: "+name)
        cores[name] = core
        rows.append({"id": name, "h_input_degree": n, "removed_t_M_powers": [tp, mp], **info,
                     "core_sparse_sha256": v105.sparse_sha(core), "constant_on_Q2": False})
    if v105.sparse_sha(cores["ell3"]) != parent_zero["Res_h_ell4_ell3"]["core_sparse_sha256"]:
        raise RuntimeError("the F107 ell_3 core does not recover the V106 hash")
    if v105.sparse_sha(cores["mu4"]) != parent_zero["Res_h_ell4_mu4"]["core_sparse_sha256"]:
        raise RuntimeError("the F107 mu_4 core does not recover the V106 hash")
    witnesses = []
    ell3 = cores["ell3"]
    for name, spec in TAIL_SPECS.items():
        if spec["against_ell3"] is None:
            continue
        row = {"against": "ell3", "core": name, "p_degrees": [7, spec["p_degree"]],
               "fixed_Sylvester_size": 7+spec["p_degree"], "values_mod101": []}
        for t_value, expected in zip(T_WITNESSES, spec["against_ell3"]):
            first, second = parent.slice_p(ell3, t_value), parent.slice_p(cores[name], t_value)
            if [first.degree(), second.degree()] != [7, spec["p_degree"]]:
                raise RuntimeError("a tail p-resultant specialization dropped degree: "+name)
            value = v105.sylvester_mod(first, second)
            if value != expected:
                raise RuntimeError("a tail p-resultant witness changed: "+name)
            row["values_mod101"].append({"t": t_value, "fixed_Sylvester_determinant_mod101": value})
        if len({item["fixed_Sylvester_determinant_mod101"] for item in row["values_mod101"]}) < 2:
            raise RuntimeError("a tail t-resultant looks constant: "+name)
        witnesses.append(row)
    return json.dumps({"cores": rows, "p_resultants_against_ell3": witnesses}, sort_keys=True)


def build_certificate():
    inputs = load_inputs()
    parent_helper = inputs["v106_route"]["q2_reconstruction_charts"]
    reduced = inputs["v105_route"]["q2_repair_full_reduction"]["corrected_reduction"]
    tails = json.loads(tail_json(json.dumps(reduced, sort_keys=True),
                                 json.dumps(parent_helper["zero_slope_chart"]["cores"], sort_keys=True)))
    out = {
        "schema": "v107_q2_zero_slope_tails_v1",
        "status": "Q2_ZERO_SLOPE_NINE_CORES_AND_EIGHT_P_RESULTANTS__CONFINED_NOT_EXCLUDED__ALL_GATES_OPEN",
        "input_core_hashes": {k: v[1] for k, v in PARENTS.items()},
        "bound_v106_helper_core": PARENT_HELPER_CORE,
        "bound_v105_helper_core": V105_HELPER_CORE,
        "linear_power_resultant_identities": linear_power_resultant_theorem(),
        "zero_slope_tails": {
            "unique_h_from_ell4_retained": True,
            "necessary_h_free_cores": tails["cores"],
            "p_resultants_against_ell3": tails["p_resultants_against_ell3"],
            "recovered_v106_ell3_and_mu4_cores": True,
            "all_eight_p_resultants_nonzero": True,
            "any_tail_core_a_unit_on_Q2": False,
            "zero_slope_confined_to_common_zeros_of_nine_polynomials": True,
            "zero_slope_excluded": False,
            "proof": "On Q2, ell_4 is genuinely linear, so each remaining ell_i or mu_j vanishes at the unique h iff Res_h(ell_4, that polynomial) vanishes. The nine h-free cores are obtained by the exact linear power-resultant formula and clearing already-nonzero t,M powers. None is a unit on Q2. The V106 ell_3 and mu_4 cores are recovered by hash. Each of the other eight cores has its listed universal p-degree, attained at t=2,3,5,7, and a nonzero specialized Sylvester determinant against the ell_3 core. Distinct values show each t-resultant is nonconstant. The zero-slope chart therefore lies in the common zero of nine nonzero (t,p) polynomials; that locus is not proved empty. Regular charts 4,3,2,1,0 and Q1 are not solved here.",
        },
        "untouched_charts": {
            "regular_chart_4_common_zeros_decided": False,
            "regular_charts_3_2_1_0_solved_or_excluded": False,
            "Q1_advanced": False,
            "height_37_148_target_systems_solved": False,
        },
        "preserved_frontier": copy.deepcopy(parent_helper["preserved_frontier"]),
        "terminal_decision": {
            "bounded_F107_zero_slope_tail_step_completed": True,
            "Q2_solved": False, "Q2_excluded": False, "Q1_or_target_systems_solved": False,
            "actual_nonzero_original_section_constructed": False, "original_exact_MW_rank_computed": False,
            "covariant_action_repair_constructed": False, "same_action_microscopic_parent_accepted": False,
            "theory_complete": False, "closed_gates": [],
        },
        "primary_sources": [
            {"url": "https://math.berkeley.edu/~bernd/cbms.pdf",
             "use": "Chapter4 gives the Sylvester resultant. V107 uses explicit p-resultants of the ell_3 core against each remaining h-free tail, with fixed degrees attained, not a modular affine no-point search."},
            {"url": "https://docs.sympy.org/latest/modules/polys/internals.html",
             "use": "The V105 ring conversion is reused. V107 only evaluates the linear power-resultant in that ring and clears already-nonzero t,M powers."},
            {"url": "https://arxiv.org/pdf/0907.0298",
             "use": "The inherited elliptic-surface height framework is retained. This step confines the zero-slope Q2 chart further and does not change rank, height targets, or physical gates."},
        ],
    }
    out["core_sha256"] = canonical_sha(out)
    return out


def validate_certificate(report):
    if report.get("core_sha256") != canonical_sha(report) or report != build_certificate():
        raise RuntimeError("V107 tail arithmetic, lineage or scientific scope changed")


if __name__ == "__main__":
    result = build_certificate()
    print(json.dumps({"core": result["core_sha256"],
                      "cores": result["zero_slope_tails"]["necessary_h_free_cores"],
                      "resultants": result["zero_slope_tails"]["p_resultants_against_ell3"]}, indent=2))
