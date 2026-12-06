"""F106: Q2 reconstruction charts from the corrected V105 ell/mu atlas."""
from __future__ import annotations

import copy
from functools import lru_cache
import json
from pathlib import Path

import sympy as sp

import susy_v91_multipath_g1_frontier_master_audit as common
import v104_q2_core_reduction_audit as historical
import v105_q2_repair_and_full_reduction_audit as previous

ROOT = Path(__file__).resolve().parent
PARENTS = {
    "v105_route": ("SUSY_V105_Q2_REPAIR_FULL_REDUCTION_AUDIT.json", "75d6be819200079760202dd9cd4dadf13cb0978717edf677149caa00eb8aa045"),
    "v105_master": ("SUSY_V105_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.json", "fb349158ceae8970bf288921159b793de7a63f290f74499ca9e3c7e1a2e18c8d"),
}
PARENT_OBLIGATION = "F106_Q2_RECONSTRUCTION_CHARTS_Q1_TARGETS_AND_COVARIANT_ACTION_REPAIR"
PARENT_HELPER_CORE = "feac12b210706c2d64b1a7a280f38b13412d45128864be4d31070557b185806c"
PRIME = 101
P_DEGREE_PAIR = (7, 12)
P_RESULTANT_WITNESSES = ((2, 1), (3, 80), (5, 6), (7, 52))
CHART4_H_DEGREES = {"R4": 4, "C43": 3, "C42": 4, "C41": 4, "C40": 4}
CHART4_WITNESSES = {
    "C43": [81, 14, 16],
    "C42": [25, 24, 3],
    "C41": [56, 89, 74],
    "C40": [9, 49, 48],
}
canonical_sha, file_sha = common.canonical_sha, common.file_sha
p_symbol = previous.p


def load_inputs():
    bound = {key: common.load_bound(ROOT/name, core) for key, (name, core) in PARENTS.items()}
    route, master = bound["v105_route"], bound["v105_master"]
    if master["input_core_hashes"]["v105_route"] != PARENTS["v105_route"][1]:
        raise RuntimeError("the immutable V105 master-to-route edge changed")
    if route["next_required_action"]["id"] != PARENT_OBLIGATION:
        raise RuntimeError("the original F106 obligation changed")
    for key, base in (("v105_route", "susy_v105_q2_repair_full_reduction_audit"),
                      ("v105_master", "susy_v105_multipath_g1_frontier_master_audit")):
        report = bound[key]
        for name, pin in ((base+".py", "generator_sha256"), ("test_"+base+".py", "test_sha256")):
            if file_sha(ROOT/name) != report["artifact_hashes"][pin]:
                raise RuntimeError("frozen V105 integration source/test changed: "+name)
    for name, sha in route["artifact_hashes"].items():
        if name.endswith(".py") and file_sha(ROOT/name) != sha:
            raise RuntimeError("frozen V105 helper source/test changed: "+name)
    helper = route["q2_repair_full_reduction"]
    if helper.get("core_sha256") != PARENT_HELPER_CORE or canonical_sha(helper) != PARENT_HELPER_CORE:
        raise RuntimeError("the bound V105 helper core changed")
    if helper != previous.build_certificate():
        raise RuntimeError("the bound V105 helper differs from its fresh derivation")
    return bound


def h_part(poly, degree):
    out = previous.RING.zero
    for powers, coefficient in poly.items():
        if powers[3] == degree:
            monomial = list(powers)
            monomial[3] = 0
            out[tuple(monomial)] = coefficient
    return out


def slice_p(poly, t_value, prime=PRIME):
    values = [t_value, 0, 0, 0, *[int(previous.geometry.SPECIAL_VALUES[z]) for z in previous.PARAMETERS]]
    out = {}
    for powers, coefficient in poly.items():
        if powers[2] or powers[3]:
            raise ValueError("slice_p requires a q-free h-free polynomial")
        scalar = int(coefficient.numerator)*pow(int(coefficient.denominator), -1, prime) % prime
        for i, exponent in enumerate(powers):
            if i != 1:
                scalar = scalar*pow(values[i], exponent, prime) % prime
        out[powers[1]] = (out.get(powers[1], 0)+scalar) % prime
    return sp.Poly.from_dict({(i,): v for i, v in out.items() if v}, p_symbol, modulus=prime)


def degrees(poly):
    if not poly:
        return {"term_count": 0, "t_degree": -1, "p_degree": -1, "h_degree": -1}
    return {"term_count": len(poly), "t_degree": max(pw[0] for pw in poly),
            "p_degree": max(pw[1] for pw in poly), "h_degree": max(pw[3] for pw in poly)}


def constant_core(poly, M):
    core, t_power, m_power = previous.clear_nonzero_factors(poly, M)
    if len(core) != 1:
        return None, t_power, m_power
    powers, value = next(iter(core.items()))
    if any(powers):
        return None, t_power, m_power
    return int(value), t_power, m_power


def linear_quadratic_resultant(linear, quadratic):
    a, b = h_part(linear, 1), h_part(linear, 0)
    c, d, e = h_part(quadratic, 2), h_part(quadratic, 1), h_part(quadratic, 0)
    return a*a*e-a*b*d+b*b*c


def linear_resultant_theorem():
    a, b, c, d, e = sp.symbols("a b c d e")
    linear = a*previous.h+b
    quadratic = c*previous.h**2+d*previous.h+e
    residual = sp.resultant(linear, quadratic, previous.h)-(a*a*e-a*b*d+b*b*c)
    two = sp.resultant(a*previous.h+b, c*previous.h+d, previous.h)-(a*d-c*b)
    if sp.expand(residual) != 0 or sp.expand(two) != 0:
        raise RuntimeError("the exact linear resultant identities failed")
    return {"linear_linear": "Res_h(a h+b, c h+d)=a d-c b",
            "linear_quadratic": "Res_h(a h+b, c h^2+d h+e)=a^2 e-a b d+b^2 c",
            "checked_abstract_identity_residuals": ["0", "0"]}


@lru_cache(maxsize=2)
def reconstruction_json(reduced_json):
    reduced = json.loads(reduced_json)
    a2, a1, a0, M, pairs = previous.load_polynomials(reduced)
    ell4, mu4 = pairs[4]
    ell3, mu3 = pairs[3]
    a4, b4 = h_part(ell4, 1), h_part(ell4, 0)
    a3, b3 = h_part(ell3, 1), h_part(ell3, 0)
    unit, t_power, m_power = constant_core(a4, M)
    if unit is None or t_power != 9 or m_power != 2:
        raise RuntimeError("the leading h-coefficient of ell_4 is not a unit times t^9 M^2")
    if a4 != unit*previous.rt**9*M**2:
        raise RuntimeError("the exact ell_4 leading-coefficient identity failed")
    if h_part(ell3, 2) or max((pw[3] for pw in ell3), default=-1) != 1:
        raise RuntimeError("ell_3 is not linear in h")
    if h_part(mu4, 3) or max((pw[3] for pw in mu4), default=-1) != 2:
        raise RuntimeError("mu_4 is not quadratic in h")
    res43_raw = a4*b3-a3*b4
    res43, tp43, mp43 = previous.clear_nonzero_factors(res43_raw, M)
    resmu_raw = linear_quadratic_resultant(ell4, mu4)
    resmu, tpmu, mpmu = previous.clear_nonzero_factors(resmu_raw, M)
    if degrees(res43)["p_degree"] != P_DEGREE_PAIR[0] or degrees(resmu)["p_degree"] != P_DEGREE_PAIR[1]:
        raise RuntimeError("the universal p-degrees of the zero-slope cores changed")
    p_witnesses = []
    for t_value, expected in P_RESULTANT_WITNESSES:
        first, second = slice_p(res43, t_value), slice_p(resmu, t_value)
        if [first.degree(), second.degree()] != list(P_DEGREE_PAIR):
            raise RuntimeError("a zero-slope p-resultant specialization dropped degree")
        value = previous.sylvester_mod(first, second)
        if value != expected:
            raise RuntimeError("a zero-slope p-resultant witness changed")
        p_witnesses.append({"t": t_value, "p_degrees": list(P_DEGREE_PAIR),
                            "fixed_Sylvester_size": sum(P_DEGREE_PAIR),
                            "fixed_Sylvester_determinant_mod101": value})
    if len({row["fixed_Sylvester_determinant_mod101"] for row in p_witnesses}) < 2:
        raise RuntimeError("the t-resultant of the zero-slope cores looks constant, which this step does not claim")
    r4, r4t, r4m = previous.clear_nonzero_factors(a2*mu4**2-a1*ell4*mu4+a0*ell4**2, M)
    cores = {"R4": (r4, r4t, r4m)}
    for j in (3, 2, 1, 0):
        ellj, muj = pairs[j]
        core, tp, mp = previous.clear_nonzero_factors(ell4*muj-ellj*mu4, M)
        cores["C4"+str(j)] = (core, tp, mp)
        if degrees(core)["h_degree"] != CHART4_H_DEGREES["C4"+str(j)]:
            raise RuntimeError("a chart-4 core h-degree changed")
    if degrees(r4)["h_degree"] != CHART4_H_DEGREES["R4"]:
        raise RuntimeError("the R4 core h-degree changed")
    chart4_rows = []
    for t_value, p_value in historical.WITNESS_POINTS:
        first = previous.slice_h(r4, t_value, p_value)
        row = {"t": t_value, "p": p_value, "M_mod101": (-int(previous.geometry.SPECIAL_VALUES[previous.geometry.alpha])*t_value*t_value+4*p_value*t_value+64) % PRIME,
               "R4_h_degree": first.degree()}
        if first.degree() != CHART4_H_DEGREES["R4"] or row["M_mod101"] == 0:
            raise RuntimeError("a chart-4 witness left Q2 or dropped R4 degree")
        for name, expected in CHART4_WITNESSES.items():
            second = previous.slice_h(cores[name][0], t_value, p_value)
            if second.degree() != CHART4_H_DEGREES[name]:
                raise RuntimeError("a chart-4 core specialization dropped h-degree: "+name)
            value = previous.sylvester_mod(first, second)
            index = historical.WITNESS_POINTS.index((t_value, p_value))
            if value != expected[index]:
                raise RuntimeError("a chart-4 h-resultant witness changed: "+name)
            row[name+"_h_degree"] = second.degree()
            row[name+"_Res_h_mod101"] = value
        chart4_rows.append(row)
    core_rows = []
    for name, (core, tp, mp) in cores.items():
        info = degrees(core)
        core_rows.append({"id": name, "removed_t_M_powers": [tp, mp], **info,
                          "core_sparse_sha256": previous.sparse_sha(core)})
    return json.dumps({
        "ell4_leading_coefficient": {
            "statement": "a4 = "+str(unit)+" * t^9 * M^2",
            "unit": unit, "removed_t_M_powers": [t_power, m_power],
            "verified_exactly": True, "a4_never_zero_on_Q2": True,
            "a4_sparse_sha256": previous.sparse_sha(a4),
        },
        "zero_slope_necessary_cores": {
            "Res_h_ell4_ell3": {**degrees(res43), "removed_t_M_powers": [tp43, mp43],
                                "core_sparse_sha256": previous.sparse_sha(res43)},
            "Res_h_ell4_mu4": {**degrees(resmu), "removed_t_M_powers": [tpmu, mpmu],
                               "core_sparse_sha256": previous.sparse_sha(resmu)},
            "p_resultant_witnesses": p_witnesses,
        },
        "regular_chart_4_cores": core_rows,
        "regular_chart_4_witnesses": chart4_rows,
    }, sort_keys=True)


def build_certificate():
    inputs = load_inputs()
    quartic = inputs["v105_route"]["q2_repair_full_reduction"]["preserved_frontier"]
    parent = inputs["v105_route"]["q2_repair_full_reduction"]
    reduced = parent["corrected_reduction"]
    reconstructed = json.loads(reconstruction_json(json.dumps(reduced, sort_keys=True)))
    theorem = linear_resultant_theorem()
    out = {
        "schema": "v106_q2_reconstruction_charts_v1",
        "status": "Q2_ELL4_GENUINE_LINEAR__ZERO_SLOPE_AND_CHART4_CONFINED_NOT_EXCLUDED__ALL_GATES_OPEN",
        "input_core_hashes": {k: v[1] for k, v in PARENTS.items()},
        "bound_v105_helper_core": PARENT_HELPER_CORE,
        "bound_reduced_equations_sha256": parent["bound_reduced_equations_sha256"],
        "linear_resultant_identities": theorem,
        "ell4_genuine_linear_on_Q2": reconstructed["ell4_leading_coefficient"],
        "zero_slope_chart": {
            "all_ell_and_mu_must_vanish": True,
            "ell4_zero_fixes_a_unique_h_on_Q2": True,
            "a4_equals_zero_degeneracy_empty_on_Q2": True,
            "necessary_after_unique_h": ["Res_h(ell_4,ell_3)=0", "Res_h(ell_4,mu_4)=0"],
            "cores": reconstructed["zero_slope_necessary_cores"],
            "p_resultant_is_nonzero_polynomial_in_t": True,
            "fixed_Sylvester_size": sum(P_DEGREE_PAIR),
            "fixed_p_degrees": list(P_DEGREE_PAIR),
            "witnesses_mod101": [row[1] for row in P_RESULTANT_WITNESSES],
            "t_resultant_is_constant_or_monomial_in_t": False,
            "zero_slope_confined_to_proper_subvariety": True,
            "zero_slope_excluded": False,
            "remaining_ell2_ell1_ell0_and_mu3_through_mu0_imposed": False,
            "proof": "On Q2, t and M are nonzero, so a4=unit*t^9*M^2 never vanishes and ell_4 is a genuine linear polynomial in h. The zero-slope chart therefore determines a unique h from ell_4=0. Vanishing of ell_3 and mu_4 is then equivalent to two h-free polynomial conditions. Those cores have universal p-degrees 7 and 12, attained at t=2,3,5,7. Their explicitly assembled 19x19 Sylvester determinants are 1,80,6,52 modulo 101, hence the determinant polynomial in t is not identically zero. Distinct nonzero values show it is not a constant; they do not exclude its own roots. Remaining ell_2,ell_1,ell_0 and mu_3,...,mu_0 are not imposed here.",
        },
        "regular_chart_4": {
            "pivot": "ell_4 != 0",
            "necessary_equations": ["R4=0", "C43=0", "C42=0", "C41=0", "C40=0"],
            "q_reconstruction": "q=-mu_4/ell_4",
            "cores": reconstructed["regular_chart_4_cores"],
            "witnesses": reconstructed["regular_chart_4_witnesses"],
            "four_h_resultants_are_nonzero_polynomials": True,
            "confined_to_common_zeros_of_four_projection_polynomials": True,
            "chart_solved": False, "chart_excluded": False,
            "proof": "The M-cleared cores of R4 and C4j, j=3,2,1,0, retain universal h-degrees 4,3,4,4,4 at the three X=1 witnesses with M nonzero. Each pairwise h-resultant with R4 is a nonzero specialized fixed Sylvester determinant, so each is a nonzero polynomial in t,p. Chart 4 therefore lies in their common zero locus. That locus is not proved empty, and charts 3,2,1,0 remain untouched.",
        },
        "untouched_charts": {
            "regular_charts_3_2_1_0_solved_or_excluded": False,
            "Q1_advanced": False,
            "height_37_148_target_systems_solved": False,
        },
        "preserved_frontier": copy.deepcopy(quartic),
        "terminal_decision": {
            "bounded_F106_reconstruction_chart_step_completed": True,
            "Q2_solved": False, "Q2_excluded": False, "Q1_or_target_systems_solved": False,
            "actual_nonzero_original_section_constructed": False, "original_exact_MW_rank_computed": False,
            "covariant_action_repair_constructed": False, "same_action_microscopic_parent_accepted": False,
            "theory_complete": False, "closed_gates": [],
        },
        "primary_sources": [
            {"url": "https://math.berkeley.edu/~bernd/cbms.pdf",
             "use": "Chapter4 gives the Sylvester resultant. V106 uses an explicit 19x19 determinant in p for two h-free zero-slope cores of fixed degrees 7 and 12, and explicit h-resultants for the four chart-4 cross-conditions, not a modular affine no-point search."},
            {"url": "https://docs.sympy.org/latest/modules/polys/internals.html",
             "use": "The V105 ring conversion and sparse monomial ordering are reused unchanged. V106 only extracts h-coefficients and clears already-nonzero t,M powers."},
            {"url": "https://arxiv.org/pdf/0907.0298",
             "use": "The inherited elliptic-surface height and globally integral degree framework is retained. This step confines two Q2 reconstruction charts and does not change rank, height targets, or physical gates."},
        ],
    }
    out["core_sha256"] = canonical_sha(out)
    return out


def validate_certificate(report):
    if report.get("core_sha256") != canonical_sha(report) or report != build_certificate():
        raise RuntimeError("V106 reconstruction arithmetic, lineage or scientific scope changed")


if __name__ == "__main__":
    result = build_certificate()
    print(json.dumps({"core": result["core_sha256"], "ell4": result["ell4_genuine_linear_on_Q2"],
                      "zero_slope_witnesses": result["zero_slope_chart"]["witnesses_mod101"],
                      "chart4": [{k: v for k, v in row.items() if k != "M_mod101" or True}
                                 for row in result["regular_chart_4"]["witnesses"]]}, indent=2))
