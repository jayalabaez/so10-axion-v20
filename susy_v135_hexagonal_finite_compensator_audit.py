"""Test the V134 order-three compensator on smooth spin backgrounds."""

import argparse
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

import sympy as sp

import susy_v134_untwisted_gauge_hexagonal_vacuum_audit as previous
from v133_central_source import r_index


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V135_HEXAGONAL_FINITE_COMPENSATOR_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
PARENT_CORE = "61dca0d16d13a60ef99af24becf0ca9de96e96eada20667a88170dd6c85b24fa"
common = previous.common
P, x, lam, t = sp.symbols("P x lambda t")


def liftable_source(line):
    return (lam+2*P-236*line**2, lam-P-74*line**2)


def relative_tensor(beta=(0,0), gamma=(0,0)):
    baseline = liftable_source(x)
    twisted = liftable_source(x-t)
    source = [y+b*x*t+g*t*t for y,b,g in zip(twisted,beta,gamma,strict=True)]
    return sp.expand(source[0]*source[1]-baseline[0]*baseline[1])


def relative_matter(neutrals):
    # Each of the two rank-11 hypers changes by cosh(t)-1 after
    # adding their opposite compensator assignments. Both carry q=6.
    r_lambda,r_p,_,r_squared = map(sp.Rational,r_index(1,56))
    hyper_index_four = 2*P+198*x*x-sp.Rational(11,12)*lam
    return sp.expand((hyper_index_four-r_lambda*lam-2*r_p*P-neutrals*lam/24)*t*t
                     +(sp.Rational(11,12)+r_squared+sp.Rational(neutrals,24))*t**4)


def product_probes(matter,tensor):
    # The unique spin L(3;1) has positive linking. The relative spin
    # quadratic refinement for either nontrivial character is -1/3.
    cup = Fraction(1,3)
    eta = Fraction(-1,3)
    k3 = {lam:-24,P:0,x:0}
    instanton = {lam:0,P:1,x:0}
    probes = {}
    for name,values in (("S4_instanton_times_L3",instanton),("K3_times_L3",k3)):
        fermion = Fraction(matter.coeff(t,2).subs(values))*cup
        green_schwarz = Fraction(tensor.coeff(t,2).subs(values))*cup
        probes[name] = [str(term%1) for term in (fermion,green_schwarz,fermion-green_schwarz)]
    if Fraction(matter.coeff(t,2).subs(instanton))*cup % 1 != (4-18)*eta % 1:
        raise ValueError("sphere index and lens eta disagree")
    return probes


def wall_preserving_vector_choices(charges):
    asymmetry = {0:1,1:0,2:-1}
    choices = {}
    for phases in product(range(3),repeat=len(charges)):
        if sum(q*asymmetry[m] for q,m in zip(charges,phases,strict=True)):
            continue
        nontrivial = sum(m != 1 for m in phases)
        choices["".join(map(str,phases))] = (nontrivial-9-88)%3
    return choices


def build_report():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name) != digest:
            raise ValueError("V134 artifact changed: "+name)
    if previous.render_markdown(parent) != previous.OUT_MD.read_text(encoding="utf-8"):
        raise ValueError("V134 document changed")
    bulk = parent["bulk_local_index"]
    charges = bulk["vector_hyper_charge_magnitudes"]
    phases = bulk["total_chiral_rotation_phases_of_vector_hypers"]
    if charges != [6,4,6] or phases != [[0,2],[1,1],[2,0]] or bulk["singlet_hyper_phase_pair"] != [1,1]:
        raise ValueError("the V134 compensator representation changed")
    old = product_probes(relative_matter(0),relative_tensor())
    choices = wall_preserving_vector_choices(charges)
    if old != {"S4_instanton_times_L3":["2/3","1/3","1/3"],
               "K3_times_L3":["1/3","0","1/3"]} or choices != {"012":1,"111":2,"210":1}:
        raise ValueError("the unmodified smooth-compensator obstruction changed")
    beta,gamma = (0,1),(1,1)
    neutrals = 8
    if bulk["singlet_hyper_counts"][0] < neutrals:
        raise ValueError("the frozen spectrum has too few neutral hypers")
    matter = relative_matter(neutrals)
    tensor = relative_tensor(beta,gamma)
    difference = sp.Poly(4*(matter-tensor),P,x,lam,t,domain=sp.ZZ)
    if any(coefficient%3 or powers[3] == 0 for powers,coefficient in difference.terms()):
        raise ValueError("an ordinary flat relative term survived")
    probes = product_probes(matter,tensor)
    if any(row[2] != "0" for row in probes.values()):
        raise ValueError("a repaired product probe failed")
    files = [Path(__file__),ROOT/("test_"+Path(__file__).name)]
    report = {
        "version":"V135","schema":"susy_v135_hexagonal_finite_compensator_v1",
        "parent_core_sha256":PARENT_CORE,
        "background":"An auxiliary smooth spin seven-manifold with a separately lifted Spin(11) bundle, an ordinary charge-one line x and a flat order-three differential line t. P is p1(V)/2 and lambda is p1(T)/2. The independent C3 generator acts by the V134 internal compensator, with external charge-one weight -1, SU(2) R doublet weights +/-1, and net hyperino weights -1,0,+1 on the three vector hypers. The twisted actual determinant is h'=2(x-t). This removes the normal spin from the geometric action. One left hyperino has spin weight +1 modulo three, opposite to the vector gaugino. Removing it from the total scalar/superfield phases yields the stated net hyperino weights and zero for the V134 singlets. The relative comparison subtracts t=0 at fixed x and Spin(11) bundle.",
        "probe_column_order":["fermion_turns","inherited_tensor_turns","relative_turns"],
        "original_product_probes":old,
        "vector_phase_scan_residual_numerators_mod3":choices,
        "retune":"Choose eight existing neutral full hypers and give their positive hyperinos net weight +1. Their paired chiral superfields have total phases (2,0). Each contributes a neutral constant chiral mode. Neutral bilinears for these eight invariant fields can give them masses at the chosen wall with zero condensates. This changes the flavor boundary conditions while keeping the six-dimensional continuous charged spectrum and the local connected gauge polynomial.",
        "tensor_patch":{"beta_x_t":list(beta),"gamma_t_squared":list(gamma),
                        "matter_relative_I8":str(matter),"tensor_relative_I8":str(tensor),
                        "four_times_relative_difference":str(difference.as_expr()),
                        "repaired_product_probes":probes},
        "ordinary_relative_proof":"The even hyperbolic ordinary normalization uses Y1 cup Y2. The relative index of the R doublets, including the ghost-subtracted gravitino, follows from ch(R)/2. The fermionic and tensor variations have equal curvature for flat t. In spin bordism with BU(1)^2 x BSpin(11) the degree-seven group is zero after localization at three: only q=0 and 4 can occur in the spin AHSS, and both H7 and H3 of the base vanish there. Therefore an integer multiple prime to three of each spin background bounds with extensions of both lines and the Spin(11) bundle. The APS comparison after multiplication by four is the differential cup of the displayed integral polynomial. Every term has a factor of the flat character t and coefficient divisible by three. The reduced group with BC3, relative to t=0, is three-primary because the reduced BC3 homology is zero away from three. Multiplication by four and the filling multiple are invertible on this relative anomaly. This proves the repaired ordinary relative phase is trivial throughout the separately liftable smooth test category.",
        "locked_geometry":"Using the smooth patch literally at a geometric fixed point with t=N and x=0 would add (1,1)N² to the two magnetic sources. With the normal plane as separate marked flat data, one can instead write beta*x*(t-N)+gamma*(t²-N²). It reduces to the smooth patch when N=0 and is identically zero on the locked family where the differential lines agree. On the marked unit-flux test the halves pairing with order-three classes can be taken using the inverse of two. This is a correction on the two tested background families, without a construction of the equivariant tensor action on their full compactification.",
        "terminal_decision":{"inherited_gs_passes_independent_smooth_test":False,
                             "repaired_separately_liftable_ordinary_relative_phase_trivial":True,
                             "absolute_orbifold_anomaly_trivial":False,"closed_gates":[]},
        "gate_ledger":parent["gate_ledger"],
        "artifact_hashes":{f.name:common.file_sha(f) for f in files},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    return f"""# V135. A finite anomaly test of the hexagonal vacuum

V134 cancels the ordinary connected fixed-point gauge polynomial. Its order-three compensator has a further anomaly when tested as an independent internal symmetry on smooth, separately liftable spin backgrounds. The inherited tensor term leaves a relative phase of one third of a turn both on a unit Spin(11) instanton times a three-dimensional lens space and on K3 times the same lens space. Of the 27 uniform vector-hyper phase assignments, three keep the raw connected mixed gauge anomaly zero. All three leave a nonzero finite phase on the instanton probe. [V134 vacuum](SUSY_V134_UNTWISTED_GAUGE_HEXAGONAL_VACUUM_AUDIT.md) · [Dai–Freed determinant](https://arxiv.org/abs/hep-th/9405012)

## A repair for the smooth relative anomaly

Retune the rotation of eight existing neutral hypermultiplets and shift the two tensor sources by (0,1)xt+(1,1)t², with x the charge-one line before the twist and t the flat order-three character. The eight extra neutral zero modes can acquire ordinary wall bilinear masses at zero condensate. The connected gauge anomaly and the charged zero-mode calculation retain their V134 values.

Multiplying the relative one-loop minus tensor polynomial by four gives integral coefficients. Every term is then divisible by 3t. This gives a zero differential phase for flat t. The three-primary spin filling argument in the certificate extends the check from the two products to all smooth spin seven-manifolds in this category. It uses the ordinary even hyperbolic tensor cup and includes the R-charged gravitino and tensorino. [Green–Schwarz anomaly theory](https://arxiv.org/abs/1808.01334)

## Compatibility with the marked vacuum

The smooth correction applied literally to the geometric stabilizer would reintroduce a magnetic charge. When a separate flat normal character N is specified, replacing xt and t² by x(t−N) and t²−N² gives back the smooth correction at N=0 and vanishes when t=N on the locked V134 family. This preserves the earlier integral magnetic test. It leaves the absolute orbifold determinant, normal-rotation inflow and extension to general Spin-c bundles and curved normal data to be verified.

**G1–G8 remain open.** The smooth relative anomaly has a repair under the stated change of boundary conditions and tensor couplings. The compact quantum theory remains open.

Certificate SHA-256 core `{report['core_sha256']}`.
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    result = build_report()
    if args.write:
        OUT_JSON.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n",encoding="utf-8",newline="\n")
        OUT_MD.write_text(render_markdown(result),encoding="utf-8",newline="\n")
    print(json.dumps({"version":result["version"],"core_sha256":result["core_sha256"],
                      "closed_gates":result["terminal_decision"]["closed_gates"]}))
