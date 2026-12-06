"""Descend the V135 finite tensor correction to smooth Spin-c(11) bundles."""

import argparse
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

import sympy as sp

import susy_v135_hexagonal_finite_compensator_audit as previous


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V136_SPINC_COMPENSATOR_DESCENT_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
PARENT_CORE = "58f44c1d3babc31681d67def0b3c4cd783a8e90f9333c38cd7ad0f58634ffed1"
BULK_CORE = "ead8d4d9dcee830187bd51a14e50ae66663386224705409d1bdeaf1777e03282"
common = previous.common
P, x, lam, t = previous.P, previous.x, previous.lam, previous.t
h, ell = sp.symbols("h ell")


def source(determinant, spin_class):
    return lam+2*spin_class-58*determinant**2, lam-spin_class-19*determinant**2


def tensor_change(beta=(0,1), gamma=(1,1)):
    before = source(h,ell)
    shifted = source(h-2*t,ell+2*h*t-2*t**2)
    after = [y+2*b*h*t+g*t**2 for y,b,g in zip(shifted,beta,gamma,strict=True)]
    return sp.expand(after[0]*after[1]-before[0]*before[1])


def matter_change(neutrals=8):
    return sp.expand(previous.relative_matter(neutrals).subs({P:ell+h*h/2,x:h/2}))


def cleared_difference(beta=(0,1), gamma=(1,1)):
    return sp.Poly(4*(matter_change()-tensor_change(beta,gamma)),ell,h,lam,t,domain=sp.ZZ)


def nonliftable_probe():
    # X=S²×S², h=A+B. Use V=(line h)_R plus nine trivial real lines.
    # Then p=h², ell=lambda=0, and the Spin-c(11) structure comes from U(1).
    determinant_square = 2
    vector_index = (11*Fraction(3**2,2)+1)*determinant_square
    adjoint_index = 9*determinant_square
    relative_dirac = (2*vector_index-adjoint_index)*Fraction(-1,3) % 1
    before = tensor_change((0,0),(0,0))
    after = tensor_change()
    integral_terms = [Fraction(value.coeff(t,2).subs({ell:0,lam:0}).coeff(h,2))*determinant_square
                      for value in (matter_change(),before,after)]
    matter,old_tensor,new_tensor = [value/3 % 1 for value in integral_terms]
    if (vector_index,adjoint_index,relative_dirac,matter,old_tensor,new_tensor) != (
        101,18,Fraction(2,3),Fraction(2,3),Fraction(1,3),Fraction(2,3)
    ):
        raise ValueError("the nonliftable product test changed")
    return {
        "manifold":"(S² x S²) x L(3;1). On X=S² x S² choose h=A+B and V=h_R ⊕ R⁹. Together they have a Spin-c(11) lift since w2(V)=h mod 2. The canonical map of the oriented line plane supplies it. The primitive h has no square root and V has no Spin(11) lift.",
        "determinant_square_on_X":determinant_square,
        "Dirac_indices_vector_times_det_cubed_and_adjoint":[int(vector_index),adjoint_index],
        "turns_matter_old_tensor_new_tensor":[str(v) for v in (matter,old_tensor,new_tensor)],
        "relative_turns_before_after":[str((matter-old_tensor)%1),str((matter-new_tensor)%1)],
        "method":"Use the four-dimensional spin index on X and the relative round spin eta of -1/3 on the positive-linking lens. Gauge-neutral R fields and neutral retuned hypers have zero index on X. For the tensor calculation the t² terms evaluate with the order-three linking pairing +1/3.",
    }


def continuous_cartan_test():
    # Work on the separately liftable smooth family before reducing modulo
    # three. Total source changes may use arbitrary rational coefficients.
    u1,u2,v1,v2 = sp.symbols("u1 u2 v1 v2")
    y1,y2 = previous.liftable_source(x)
    candidate = sp.expand((y1+u1*x*t+v1*t**2)*(y2+u2*x*t+v2*t**2)-y1*y2)
    odd = candidate.coeff(t,1).coeff(x,1)
    zero_linear = sp.solve([odd.coeff(lam),odd.coeff(P)],(u1,u2))
    target = previous.relative_matter(8)
    quadratic = candidate.subs(zero_linear).coeff(t,2)
    match = sp.solve([quadratic.coeff(v)-target.coeff(t,2).coeff(v) for v in (lam,P)],(v1,v2))
    residual = sp.expand(target-candidate.subs(zero_linear).subs(match))
    if (zero_linear != {u1:0,u2:0} or match != {v1:sp.Rational(5,2),v2:-sp.Rational(9,4)}
            or residual != -148*x*x*t*t+sp.Rational(35,8)*t**4):
        raise ValueError("the continuous-factorization calculation changed")
    return {
        "fixed_weight_continuous_lift_possible_even_rationally":False,
        "required_total_source_coefficients_xt":["0","0"],
        "required_total_source_coefficients_t_squared":["5/2","-9/4"],
        "uncanceled_index_terms":str(residual),
        "scope":"This treats t as an independent continuous Cartan, with the same integer weights used in the finite certificate, fixed lattice and matter, and all possible ordinary degree-four source shifts with zero value at t=0. The linear terms force both xt coefficients to vanish. Matching the lambda*t² and P*t² terms fixes both t² coefficients. The x²*t² and t⁴ terms then disagree even over the rationals. This tests one continuous lift of the compensator. The geometric normal rotation couples to tangent and orbifold data and requires its own calculation.",
        "integral_no_go_for_paired_representatives":"Keep the two charge-six vector weights opposite, set the charge-four vector and charged singlet weights to zero as continuous integers, and permit any spin-R or neutral lifts with the fixed finite residues. The odd terms still vanish. The fermion x²*t² coefficient is divisible by three and the P*t² coefficient is two modulo three. For an integral t² source shift (v1,v2), the tensor x² coefficient minus 74 times its P coefficient equals -384*v2, divisible by three. The fermions violate that congruence. This excludes every integral lift in this paired class, even allowing arbitrary neutral weights.",
    }


def smooth_baseline_bordism(calibration):
    # Cohomological matrices, dual to the two spin AHSS differentials.
    # Bases H4=(u²,w4), H6=(u³,u*w4,w6), H8 as listed in the report.
    u,w4,w6,w8 = sp.symbols("u w4 w6 w8")
    h4 = [u*u,w4]
    h6 = [u**3,u*w4,w6]
    h8 = [u**4,u*u*w4,u*w6,w4*w4,w8]
    sq2_on_generators = {u:u*u,w4:u*w4+w6,w6:u*w6}

    def matrix(domain,codomain):
        columns = []
        for monomial in domain:
            # Sq1 vanishes on degree-two and degree-four factors, and
            # the w6 monomial is a single generator in the input degrees.
            square = sp.Poly(sum(sp.diff(monomial,g)*v for g,v in sq2_on_generators.items()),
                             u,w4,w6,w8,modulus=2)
            columns.append(sp.Matrix([square.coeff_monomial(b) for b in codomain]))
        return sp.Matrix.hstack(*columns)

    sq4,sq6 = matrix(h4,h6),matrix(h6,h8)
    incoming,outgoing = sq6.T,sq4.T
    if ((outgoing*incoming).applyfunc(lambda v:v%2) != sp.zeros(2,5)
            or (incoming.rank(),outgoing.rank()) != (2,1)):
        raise ValueError("an ordinary Spin-c degree-seven bordism class survived")
    lattice = sp.Matrix([[0,1],[1,0]])
    grav = sp.Matrix([2,2])
    if lattice.det() != -1 or any(v%2 for v in lattice*grav):
        raise ValueError("the inherited lattice or characteristic element changed")
    p,p2 = sp.symbols("p p2")
    y1,y2 = source(h,(p-h*h)/2)
    polynomial = sp.Poly(y1*y2,lam,p,h,p2)
    coefficients = [str(polynomial.coeff_monomial(v)) for v in
                    (lam**2,p2,lam*p,p**2,lam*h*h,p*h*h,h**4)]
    if calibration["matching_sign"] != "plus_b" or coefficients != calibration["hyper_minus_vector_index_and_gravity"]:
        raise ValueError("the smooth source no longer matches the one-loop polynomial")
    return {
        "Omega7_Spin_BSpinc11":0,
        "one_loop_coefficients":coefficients,
        "cohomology_bases":[[str(v) for v in row] for row in (h4,h6,h8)],
        "incoming_d2":[list(map(int,row)) for row in incoming.tolist()],
        "outgoing_d2":[list(map(int,row)) for row in outgoing.tolist()],
        "homology_proof":"Use BSpin(11) -> BSpin-c(11) -> BU(1). The low-degree mod-two cohomology of the fibre is generated by w4,w6,w7,w8 in these degrees. These classes lift from the universal real gauge vector, giving the Serre module bases through degree eight. Write u=w2(V)=h mod two. There is no H3 or H5 modulo two. H7(F2) is generated by w7=Sq1 w6, which is the reduction of the integral Bockstein of w6. Thus H8(Z) has no two-torsion. Odd-primary homology agrees with the central covering and is even and free here. Integral H7=0 by universal coefficients and H3 also vanishes. In total degree seven the only remaining spin AHSS term is H6(-;F2) in spin degree one. Integral H8 surjects onto H8(-;F2) since H7(Z)=0. The incoming d2 and outgoing d2, dual to Sq2, have ranks two and one and exhaust that term.",
        "application":"At t=0 V132 fixes the local polynomial to one half of the even hyperbolic lattice square with Y=(lambda+2ell-58h²,lambda-ell-19h²). The lattice is unimodular, a=(2,2) is characteristic, and the two gauge coefficients define integral universal degree-four classes. The smooth shifted Wu–Chern–Simons criterion reduces the remaining anomaly of this ordinary bulk gauge and tangent data to a character of the zero degree-seven bordism group. The V136 vanishing of the normalized relative phase then extends this smooth bulk result to the independent flat order-three compensator in the stated normalization.",
    }


def build_report():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name) != digest:
            raise ValueError("V135 artifact changed: "+name)
    if previous.render_markdown(parent) != previous.OUT_MD.read_text(encoding="utf-8"):
        raise ValueError("V135 document changed")
    bulk = common.load_bound(ROOT/"SUSY_V132_BULK_SIGN_AND_FIBRE_VIABILITY_AUDIT.json",BULK_CORE)
    calibration = bulk["bulk_and_fibre"]["perturbative_calibration"]
    if parent["tensor_patch"]["beta_x_t"] != [0,1] or parent["tensor_patch"]["gamma_t_squared"] != [1,1]:
        raise ValueError("the V135 patch changed")
    difference = cleared_difference()
    if any(coefficient%3 or powers[3] == 0 for powers,coefficient in difference.terms()):
        raise ValueError("the flat Spin-c patch leaves a relative term")
    solutions = []
    for a,b,c,d in product(range(3),repeat=4):
        if all(coefficient%3 == 0 for coefficient in cleared_difference((a,b),(c,d)).coeffs()):
            solutions.append({"beta":[a,b],"gamma":[c,d]})
    if solutions != [{"beta":[0,1],"gamma":[1,1]},{"beta":[1,0],"gamma":[1,1]}]:
        raise ValueError("the reduced Spin-c coefficient census changed")
    files = [Path(__file__),ROOT/("test_"+Path(__file__).name)]
    report = {
        "version":"V136","schema":"susy_v136_spinc_compensator_descent_v1",
        "parent_core_sha256":PARENT_CORE,
        "bulk_factorization_core_sha256":BULK_CORE,
        "integral_differential_patch":{
            "source_correction":"(0,1) 2*h*t + (1,1)t², with h the unshifted charge-two determinant and t the flat order-three compensator.",
            "construction":"V is the oriented gauge vector and h is the differential first Chern class of the determinant. Define ell as lambda(V ⊕ h_R) - h² using the canonical induced Spin structure. Then 2ell=p1(V)-h². Twisting by the central line -t sends h to h-2t and ell to ell+2ht-2t². Degree four is torsion-free on the universal space after adding the continuous character used to define this twist, so the half relation determines the topological transformation. The natural differential identity follows from the Chern–Weil formula and the vanishing of H³ with R/Z coefficients on that space. With t flat and 3t=0 the correction is integral even when the determinant has no square root. On a lift h=2x the term 2ht equals 4xt=xt.",
            "four_times_matter_minus_tensor":str(difference.as_expr()),
            "coefficient_solutions_mod3":solutions,
            "marked_normal":"For a separate flat order-three normal reference N use (0,1) 2h(t-N)+(1,1)(t²-N²). This vanishes on the locked marked family as a differential class, including nonliftable determinant backgrounds. The proof uses the specified flat reference and the ordinary even hyperbolic cup.",
        },
        "bordism_proof":"The central double covering Spin(11) x U(1) -> Spin-c(11) has classifying-space homotopy fiber BC2 and induces an equivalence in homology at the prime three. Smash the associated map with the reduced BC3 space. Relative spin bordism is then three-primary on both sides, by the AHSS or by localization of the suspension spectrum. The covering induces an isomorphism on these relative bordism groups. The normalized relative phase is flat by the unchanged local curvature at flat t and hence factors through this group. Its pullback is V135's zero anomaly, so it vanishes on all smooth spin seven-manifolds with independent Spin-c(11) gauge structure in the stated even hyperbolic normalization. This is a bordism transfer of the phase, with no requirement that each gauge bundle lift.",
        "nonliftable_product":nonliftable_probe(),
        "smooth_baseline_bordism":smooth_baseline_bordism(calibration),
        "continuous_Cartan":continuous_cartan_test(),
        "terminal_decision":{"ordinary_smooth_relative_anomaly_canceled_on_arbitrary_spinc11_gauge_bundles":True,
                             "independent_continuous_cartan_with_frozen_minimal_lift_matches_tensor_index":False,
                             "absolute_orbifold_anomaly_trivial":False,"closed_gates":[]},
        "gate_ledger":parent["gate_ledger"],
        "artifact_hashes":{f.name:common.file_sha(f) for f in files},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    return f"""# V136. The finite repair descends to Spinᶜ(11)

V135 cancels the relative order-three anomaly on smooth spin backgrounds with a separately lifted Spin(11) gauge bundle and a charge-one line. V136 extends that result to arbitrary Spinᶜ(11) gauge bundles on smooth spin seven-manifolds, in the same ordinary even hyperbolic tensor normalization. [V135 finite repair](SUSY_V135_HEXAGONAL_FINITE_COMPENSATOR_AUDIT.md) · [Green–Schwarz anomaly theory](https://arxiv.org/abs/1808.01334)

## Integral descent and a nonliftable test

Write h for the determinant of external charge two and t for the flat order-three compensator. Replace the charge-one term xt in the repair by 2ht. This is an integral differential cup. For a lifted determinant h=2x it gives 4xt=xt because t has order three. The Spinᶜ gauge class ℓ is integral using the induced Spin structure on the gauge vector plus the real determinant plane. Its shift under the central twist is 2ht−2t². The full relative polynomial in h, ℓ, λ and t still has the property that four times every term is divisible by 3t.

The covering Spin(11) × U(1) → Spinᶜ(11) has kernel of order two. It therefore induces an isomorphism on spin bordism relative to trivial order-three background. The relative fermion and tensor phase is flat, so V135's cancellation on the cover determines it on Spinᶜ(11) bundles. For the marked locked family the correction still vanishes when the differential normal and compensator lines agree.

An explicit test uses S² × S² × L(3;1), with the determinant class equal to the sum of the two sphere classes. The gauge vector includes the same oriented real plane. Its second Stiefel–Whitney class is nonzero and the determinant has no square root. The relative fermion phase is 2/3 turn. The old tensor phase was 1/3 turn and the repaired value is 2/3 turn. The direct product calculation uses four-dimensional Dirac indices 101 and 18. [Dai–Freed determinant](https://arxiv.org/abs/hep-th/9405012)

## The independent continuous Cartan still fails

Treating the compensator as an independent continuous circle probes a different background. With the same smallest absolute integer weights, the mixed λ and Spin(11) terms fix the two new tensor coefficients uniquely over the rationals. The remaining one-loop minus tensor terms are −148 x²t² + (35/8)t⁴. The frozen matter and tensor lattice therefore fail this continuous promotion. A congruence also excludes integral coefficients for lifts that keep the two charged vector weights opposite and only retune neutral weights, with the other charged weights held fixed.

## The smooth bulk theory at trivial compensator

The ordinary group Ω₇ˢᵖⁱⁿ(BSpinᶜ(11)) vanishes. In the spin Atiyah–Hirzebruch spectral sequence the only potentially nonzero term in degree seven is a three-dimensional mod-two group in filtration six. The incoming and outgoing differentials have ranks two and one. Together with V132's integral factorization and characteristic lattice vector, this removes the residual smooth bulk anomaly at trivial compensator. The V136 relative argument then includes independent flat order-three backgrounds. [V132 factorization](SUSY_V132_BULK_SIGN_AND_FIBRE_VIABILITY_AUDIT.md) · [Low-degree Spin bordism calculation and differential conventions](https://academic.oup.com/ptep/article/2021/8/08B103/6132355) · [Green–Schwarz anomaly theory](https://arxiv.org/abs/1808.01334)

**G1–G8 remain open.** These smooth bulk results leave the absolute fixed-point determinant and the anomaly of the geometric normal connection to be checked.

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
