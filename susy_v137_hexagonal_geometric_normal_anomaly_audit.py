"""Evaluate the charged fixed-point anomaly with a curved geometric normal plane."""

import argparse
import json
from fractions import Fraction
from pathlib import Path

import sympy as sp

import susy_v136_spinc_compensator_descent_audit as previous
from v133_c3_local_anomaly import fixed_point_index


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V137_HEXAGONAL_GEOMETRIC_NORMAL_ANOMALY_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
PARENT_CORE = "5410f25c9c2f5775db6984474723ab93ed8520d345b73ab354bd300c9420e95a"
SPECTRUM_CORE = "61dca0d16d13a60ef99af24becf0ca9de96e96eada20667a88170dd6c85b24fa"
common = previous.common
s,h,ell = sp.symbols("s h ell")


def normal_kernel():
    """Taylor coefficients through s² of the two Dirac fixed terms."""
    z,d = sp.symbols("z d")
    cyclotomic = z*z+z+1
    zero_polynomial = sp.Poly(0,z,domain=sp.QQ)
    rows = []
    for alpha in range(3):
        values = [zero_polynomial]*3
        for k in (1,2):
            a,b = z**((-k)%3),z**k
            # K starts as 1/(a exp(s)-b exp(-s)).
            inv = sp.invert(a-b,cyclotomic,z)
            coefficients = (inv,-(a+b)*inv**2,(a+b)**2*inv**3-inv/2)
            for degree,coefficient in enumerate(coefficients):
                numerator = sp.Poly(z**(k*alpha)*coefficient/3,z,domain=sp.QQ)
                values[degree] += numerator.rem(sp.Poly(cyclotomic,z,domain=sp.QQ))
        if any(value.degree() > 0 for value in values):
            raise ValueError("the two geometric twists do not sum to a rational coefficient")
        rows.append(tuple(value.nth(0) for value in values))
    if any(row[0] != fixed_point_index(1+a)-fixed_point_index(1-a)
           for a,row in enumerate(rows)):
        raise ValueError("the geometric kernel disagrees with the flat chiral projector")
    return rows


def charged_local_index(spectrum, flavor_weights=(0,0,0), r_weight=-1):
    kernel = normal_kernel()
    charges = spectrum["vector_hyper_charge_magnitudes"]
    phases = [row[0] for row in spectrum["total_chiral_rotation_phases_of_vector_hypers"]]
    singlets = spectrum["singlet_hyper_counts"]
    gauge_p = 2*ell+h*h
    r_first = (kernel[1][1]+r_weight*kernel[1][0]+kernel[2][1]-r_weight*kernel[2][0])/2
    result = -9*gauge_p*s*r_first
    for q,phase,weight in zip(charges,phases,flavor_weights,strict=True):
        q = sp.Rational(q,2)
        k0,k1,k2 = kernel[(phase-1)%3]
        result += (k1+weight*k0)*(gauge_p+11*q*q*h*h/2)*s
        result += (k2+weight*k1+weight*weight*k0/2)*11*q*h*s*s
    for q,count in enumerate(singlets):
        # The phase-one charged singlets have net internal character zero.
        # Retuning eight neutral hypers changes no charge-dependent term.
        result += count*kernel[0][1]*q*q*h*h*s/2
    return sp.expand(result)


def inherited_inflow(gauge_index):
    y = previous.source(h,ell)
    gauge_four_forms = sp.Matrix([v.subs(previous.lam,0) for v in y])
    matrix = sp.Matrix([[form.coeff(ell) for form in reversed(gauge_four_forms)],
                        [form.coeff(h,2) for form in reversed(gauge_four_forms)]])
    requested = sp.Matrix([gauge_index.coeff(s).coeff(ell),gauge_index.coeff(s).coeff(h,2)])
    if matrix != sp.Matrix([[-1,2],[-19,-58]]) or requested != sp.Matrix([-8,-sp.Rational(533,3)]):
        raise ValueError("the geometric residue or inherited gauge source changed")
    projection = sp.Matrix([[1,-1]])
    candidate = matrix.inv()*requested
    if ((projection*matrix).tolist() != [[18,60]]
            or (projection*requested)[0] % 1 != sp.Rational(2,3)
            or candidate != sp.Matrix([sp.Rational(1229,144),sp.Rational(77,288)])):
        raise ValueError("the quantized inflow obstruction changed")
    return {
        "coefficient_order":["s*ell","s*h²"],
        "raw_coefficients":[str(v) for v in requested],
        "inherited_inflow_matrix":[list(map(int,row)) for row in matrix.tolist()],
        "coefficient_difference_on_tensor_generators":[18,60],
        "fractional_difference_turns":"2/3",
        "unique_tensor_only_coefficients_matching_raw_index":[str(v) for v in candidate],
        "quantization":"A localized degree-two source times the inherited degree-four bulk forms gives this matrix. The difference between its two entries is 18 q1+60 q2. Allow each q up to a single factor of three in the denominator, including the 1/3 weight of a C3 fixed stack and arbitrary denominators prime to three. The difference still has no three in its denominator. A smooth cone contribution proportional to the inherited tensor forms obeys the same test if it has that normalization. Honest localized Weyl matter gives a sum of integer normal weights times ch2 of honest Spin-c(11) representations. These have coefficients with denominators at most two in the integral ell,h² basis. Ordinary compact axions with integer normal shifts and quantized degree-four couplings have the same absence of a factor of three. The raw difference 509/3 cannot be canceled by these terms.",
        "three_primary_bound":"The two-tensor coefficients can be added to any inherited quantized inflow already present. With or without honest wall fields the second total tensor coefficient must have a factor of nine in its denominator at the prime three. This follows from q2=(19*A-B)/96 if the coefficients to cancel are A,B in these conventions. Changing them by numbers with denominators prime to three cannot remove the denominator of three in 19*A-B, and 96 itself contains one factor of three. The ordinary C3 weight supplies at most one factor.",
    }


def cp3_pair(index):
    H = sp.Symbol("H")
    polarized = (index-index.subs(s,-s))/2
    values = [sp.expand(polarized.subs({s:H,ell:l,h:d})).coeff(H,3)
              for l,d in ((H**2,0),(0,H))]
    return {
        "background":"Use CP³ with its spin structure and H the hyperplane class. The complex normal is the square of the line with s=H. The C3 action rotates this line bundle fibrewise. The local anomaly number is read in the six-dimensional fixed stratum of the equivariant disk bundle used as an index probe.",
        "first_bundle":"Take h=0 with the real gauge vector H_R + H_R + R^7. The vector has a Spin lift, p1=2H² and ell=H².",
        "second_bundle":"Take h=H with the gauge vector H_R + R^9. It has a Spin-c gauge lift, no separate Spin gauge lift, and ell=0 since p1=h².",
        "mixed_anomaly_numbers":list(map(str,values)),
        "difference":str(values[0]-values[1]),
        "isolation":"Subtract the two backgrounds at equal tangent and normal data and keep the part odd in s by antisymmetrizing under s -> -s and dividing by two. This isolates the displayed mixed terms. Purely geometric terms cancel in the difference. Any extra factor of two from antisymmetrizing leaves the three-primary denominator unchanged.",
    }


def flavor_attempt(spectrum):
    redesigned = charged_local_index(spectrum,(-1,0,1))
    mixed = redesigned.coeff(s)
    coefficients = [mixed.coeff(ell),mixed.coeff(h,2)]
    if redesigned != -sp.Rational(28,3)*s*ell-sp.Rational(634,3)*s*h*h:
        raise ValueError("the curved-flavor repair calculation changed")
    return {
        "independent_curved_flavor_weights_for_A_B_C":[-1,0,1],
        "raw_gauge_coefficients":[str(c) for c in coefficients],
        "passes_single_factor_of_three_congruence":(coefficients[0]-coefficients[1])%1 == 0,
        "scope":"This is a changed curvature assignment. Keep the same geometric fixed-point eigenvalues by retagging the independent flat flavor action. The difference of the A and C continuous charges is -2, which removes the fractional projection at the site while preserving the flat spectrum and canceling h*s² in the raw index. If this assignment and the locked R connection are promoted to independent smooth normal-Cartan backgrounds of the same bulk action, V136's integral obstruction for opposite charged vector lifts applies. Site-dependent flavor defects or additional responses require a new action and their own smooth and singular anomaly tests.",
    }


def build_report():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name) != digest:
            raise ValueError("V136 artifact changed: "+name)
    if previous.render_markdown(parent) != previous.OUT_MD.read_text(encoding="utf-8"):
        raise ValueError("V136 document changed")
    v134 = common.load_bound(ROOT/"SUSY_V134_UNTWISTED_GAUGE_HEXAGONAL_VACUUM_AUDIT.json",SPECTRUM_CORE)
    spectrum = v134["bulk_local_index"]
    index = charged_local_index(spectrum)
    if index != -8*s*ell-sp.Rational(533,3)*s*h*h:
        raise ValueError("the gauge-dependent fixed-point polynomial changed")
    files = [Path(__file__),ROOT/("test_"+Path(__file__).name)]
    report = {
        "version":"V137","schema":"susy_v137_hexagonal_geometric_normal_anomaly_v1",
        "parent_core_sha256":PARENT_CORE,"bulk_projection_core_sha256":SPECTRUM_CORE,
        "geometric_background":"At a color-untwisted C3 site the geometric normal Euler class is 2s and the lifted normal spin line has C3 phase zeta^-1. The continuous R connection is locked to the inverse spin line. The continuous flavor curvatures are zero, with their frozen flat twists. The charge-two external determinant curvature h varies independently, while its C3 holonomy is included in the net internal characters. The two sites without wall Higgs fields allow the full Spin-c(11) group here. V136's correction using separately marked flat references adds no new local curvature term on this test.",
        "normal_kernel_rows_by_alpha":[list(map(str,row)) for row in normal_kernel()],
        "kernel_conventions":"For positive six-dimensional chirality the nonidentity summand is zeta^(k alpha)/(zeta^(-k) exp(s)-zeta^k exp(-s)), averaged over k=1,2 with weight 1/3. This is the spin Dirac normal denominator. The constant term reproduces the difference of the V134 left chiral and conjugate projectors. The R gaugino uses the opposite six-dimensional chirality and half the doublet trace (zeta^k exp(-s)+zeta^(-k) exp(s))/2. Its ch2 is nine times p1(V). The gravity and tensor fields and the eight retuned hypers are gauge neutral and contribute no term in this projection.",
        "gauge_dependent_local_index":str(index),
        "at_each_site":True,
        "inherited_inflow":inherited_inflow(index),
        "geometric_cp3_probes":cp3_pair(index),
        "changed_flavor_assignment":flavor_attempt(spectrum),
        "terminal_decision":{"frozen_geometric_curvature_passes_with_inherited_ordinary_inflow":False,
                             "all_inflow_completions_ruled_out":False,"closed_gates":[]},
        "gate_ledger":parent["gate_ledger"],
        "artifact_hashes":{f.name:common.file_sha(f) for f in files},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    return f"""# V137. A geometric normal anomaly at the hexagonal fixed points

The frozen V136 compactification fails a curved fixed-point test with its inherited ordinary inflow. On the two fixed points with unbroken Spinᶜ(11), the normal rotation has a mixed gauge anomaly that ordinary wall matter and the inherited two tensor sources cannot cancel. This leaves the smooth V136 cancellation intact. [V136 smooth calculation](SUSY_V136_SPINC_COMPENSATOR_DESCENT_AUDIT.md)

## The curved fixed-point index

Keep the R connection locked to the inverse normal spin line and the flavor twists flat. Vary the external determinant independently. Write s for the first Chern class of the normal spin line, h for the charge-two determinant, and ℓ for the integral Spinᶜ gauge class. The six-form gauge-dependent contribution per site is

`−8 sℓ − (533/3) s h².`

The two nonidentity rotations enter the equivariant spin Dirac denominator with the geometric normal curvature. Its constant term reproduces the flat gauge projector. The terms proportional to h s² cancel between the two charge-six hypers. The gaugino requires the inverse-spin R weights, while the charged singlets contribute to the determinant term even though they supply no charged constant modes. [Equivariant Dirac index](https://academic.oup.com/imrn/article/2023/4/3138/6454154) · [Normal-bundle anomalies on six-dimensional orbifolds](https://arxiv.org/abs/hep-th/0612212)

## Why the ordinary repair fails

Take the coefficient of sℓ minus that of s h². The inherited tensors contribute 18 q₁ + 60 q₂ to this difference. This has no denominator divisible by three when each q has at most one factor of three in its denominator. The test therefore allows the 1/3 normalization of an ordinary source on the fixed-point stack. Honest wall fermions and ordinary compact axions with integral couplings also have no three in the denominator of this difference. The computed difference is **509/3**. A tensor-only solution in this span would need a coefficient with a factor of nine in the denominator, even after adding ordinary wall matter. [Form of ordinary fixed-point Green–Schwarz inflow](https://arxiv.org/abs/hep-th/0612212)

Two spin CP³ probes realize the two terms independently. Both use the hyperplane class for s. The first uses a Spin gauge vector made from two hyperplane planes with trivial determinant. The second uses one hyperplane plane and the matching determinant and has no separate Spin gauge lift. The difference of their mixed anomaly numbers has fractional part 2/3.

## A test of a changed normal coupling

Giving the two charge-six hypers opposite continuous flavor weights −1 and +1 removes this fractional projection while retaining the flat eigenvalues after a retuning of the finite flavor phases. Extending that assignment to an independent continuous Cartan in the same smooth bulk action fails V136's integral tensor test. A compactification using such a change would need singular flavor data or a new localized response with a quantization law of its own.

**The frozen curved-normal compactification is excluded within the inherited ordinary inflow and wall-matter class. G1–G8 remain open.** The test leaves a new action with independently quantized defect inflow undecided.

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
