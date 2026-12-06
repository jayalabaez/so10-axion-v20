"""Test microscopic retunes and construct compatible ordinary and split responses."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import sympy as sp

import susy_v118_joint_finite_and_mixed_gauge_audit as previous
import v119_auxiliary_compact_index as auxiliary
import v119_retune_constraints as retunes
import v119_tensor_lattice_constraints as tensor_lattices


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V119_RETUNE_AND_RESPONSE_COMPATIBILITY_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
TEST_PATH = ROOT / "test_susy_v119_retune_and_response_compatibility_audit.py"
PARENT_CORE = "678c48521b029869dd7b9038ae215538fbabf16c84caf8908691041251dc0542"
common, require = previous.common, previous.require


def load_inputs():
    import v118_full_smooth_index as full_index

    parent = common.load_bound(previous.OUT_JSON, PARENT_CORE)
    pins = (
        (Path(previous.__file__), "generator_sha256"), (previous.TEST_PATH, "test_sha256"),
        (Path(previous.joint.__file__), "joint_lens_sha256"),
        (Path(previous.mixed.__file__), "mixed_products_sha256"),
        (Path(full_index.__file__), "smooth_index_sha256"),
    )
    for path, key in pins:
        require(common.file_sha(path) == parent["artifact_hashes"][key],
                "the pinned V118 method changed: " + path.name)
    inputs, compact, lens, retune = previous.load_inputs()
    tagged = previous.joint.build_joint_parity(inputs, compact, retune)
    require(tagged == parent["joint_finite_lens_tests"]
            and previous.mixed.build_mixed_smooth_products(inputs, compact, retune)
            == parent["retuned_smooth_D_R_gauge_products"]
            and full_index.build_full_smooth_index(inputs, compact, retune)
            == parent["all_background_ordinary_smooth_index_response"],
            "a V118 smooth relative phase differs from fresh arithmetic")
    return parent, inputs, compact, retune


def standard_relative_response(parent, inputs):
    """Fix the tensor convention and combine the three prescribed relative phases."""
    tensor = inputs["v103_route"]["locked_parity_quantum_boundary"]["ordinary_even_U_WCS_boundary"]["frozen_data"]
    source = parent["retuned_smooth_D_R_gauge_products"]["ordinary_U_source_comparison"]["inherited"]
    b, tau = tensor["b"], source["h_square_coefficient"]
    require(tensor["a"] == [2, 2] and b == [2, -1] and tau == [-60, -18]
            and tensor["lattice"] == "U with Omega=[[0,1],[1,0]]",
            "the standard relative tensor source changed")
    gram_det_ab = int(sp.Matrix([[8, 2], [2, -4]]).det())
    require(gram_det_ab == -36, "the connected anomaly coefficients no longer span the tensor plane")
    h, beta, ell, lam, s = sp.symbols("h beta ell lambda s")
    base = [lam-bi*ell+ti*h**2 for bi, ti in zip(b, tau, strict=True)]
    shifted = [y.subs({h: h+beta, ell: ell-(s+h)*beta+2*beta**2}, simultaneous=True)
               for y in base]
    delta_source = [sp.expand(new-old) for new, old in zip(shifted, base, strict=True)]
    require(delta_source == [sp.expand(beta*(2*s-118*h)-64*beta**2),
                             sp.expand(beta*(-s-37*h)-16*beta**2)],
            "the actual gauge twist changes the integral source differently")
    delta_cup = sp.expand(shifted[0]*shifted[1]-base[0]*base[1])
    require(delta_cup.subs(beta, 0) == 0
            and delta_cup.subs({ell: 0, lam: 0, s: h}).coeff(beta) == 4368*h**3,
            "the ordinary relative even-U cup product changed")
    on_split = parent["parity_external_and_split_wall"]["retuned_split_joint_wall"]
    require(on_split["total_split_character"] == "(-1)^<a_bar*h_bar*c1(E_c)_bar + p^3*h_bar,[Y]>",
            "the relative split target changed")
    return {
        "inherited_connected_Y": [str(x) for x in base],
        "relative_Y_shift": [str(x) for x in delta_source],
        "standard_relative_tensor_density": str(delta_cup),
        "tensor_monodromy_constraint": "D_R and P preserve the connected gravitational and gauge polynomials. The vectors a,b have Gram determinant -36 and span the real tensor plane, so an action fixing both is the identity at T=1.",
        "ordinary_smooth_total_inverse": "Use the V118 inverse APS density plus the source cup difference Y1'Y2'-Y1Y2 for the fixed ordinary even-U convention. This cancels the fermion-minus-WCS relative phase on the prescribed smooth data.",
        "filling_quantization": "The inverse index changes by an integer on closed spin fillings. Y1'Y2'-Y1Y2 is an integral characteristic product. An independent choice of ordinary torsion source must be included in its differential cup version.",
        "split_basic_tensor_continuation": "For the auxiliary continuation choose the tensor difference on the horizontal base from the untwisted vertical source, with no additional vertical class. Its degree-eight differential character is zero on the five-dimensional base. This is a choice of continuation, not an evaluation of the inherited full equivariant WCS on the orbifold.",
        "split_wall_inverse": on_split["total_split_character"],
        "split_wall_support": "Use the V117 color response on the two order-four strata and the V118 differential cup sigma_hat^2 L2_hat at z00, with the V116 unit Thom classes.",
        "whose_phase_is_reversed": "Relative fermion plus fixed ordinary tensor on the ordinary smooth subgroup; inherited displayed relative fermions on the split compact subgroup.",
        "same_microscopic_action": False,
    }


def source_free_index_crosscheck(parent):
    """Cross-check the Wall-manifold witnesses against the full V118 APS polynomial."""
    density = parent["all_background_ordinary_smooth_index_response"]["all_smooth_mixed_inverse"]["bare_APS_density_I8"]
    polynomial = sp.sympify(density.replace("lambda", "lam"))
    a, b, h, s1, s2, lam = sp.symbols("a b h s1 s2 lam")
    slope = polynomial.coeff(a).subs(b, 0)
    rows = []
    for sign, c2_scale, expected in ((-1, 14, 414), (1, -13, 198)):
        coefficient = sp.expand(slope.subs({s1: h, s2: (1-2*c2_scale)*h**2, lam: 32*h**2}))
        index = 2*coefficient.coeff(h, 3)
        ell_scale = -c2_scale
        tau = (-60, -18) if sign == -1 else (-58, -19)
        baseline = [32+sign*b_i*ell_scale+tau_i for b_i, tau_i in zip((2, -1), tau, strict=True)]
        require(index == expected and index % 4 == 2 and baseline == [0, 0],
                "the source-free witness disagrees with the full smooth index")
        rows.append({"pontryagin_convention": sign, "c2_Ec_multiple_of_h_squared": c2_scale,
                     "source_class_coefficients": baseline, "weighted_Dirac_index": int(index),
                     "fermion_phase": "-1", "ordinary_tensor_ratio": "1"})
    # Wall's cubic parity condition is automatic since the single cubic is even.
    require(all((128*k-8*k**3) % 24 == 0 for k in range(24)), "Wall's spin congruence changed")
    return {
        "manifold_data": "A Wall spin six-manifold with H^2=Z h, integral h^3=2, p1=64 h^2 and b3=4.",
        "two_normal_fields": "b2=1,b3=4 give Euler characteristic zero, so a nonzero tangent field on M combines with the circle tangent to frame a normal plane.",
        "gauge_choice": "E_w=L2+1, c1(L2)=h; E_c is SU3 with the displayed c2, and the canonical Spin^c lift gives s=h.",
        "unit_line_indices_k0_through_4": [int((k**3-16*k)//3) for k in range(5)],
        "crosscheck_against_full_APS": rows,
        "tadpole_scope": "The ordinary integral Bianchi source vanishes before and after the flat circle twist. It leaves no topological obstruction to a source-free tensor trivialization. No tensor-field equations of motion are assumed.",
    }


def fixed_atlas_deformation():
    return {
        "category": "The same smooth finite quotient cover with a path of compatible invariant metrics and connections. The finite lines are pulled back from the base and act trivially in all stabilizer fibers.",
        "relative_eta_phase": "1 for the prescribed full auxiliary response",
        "local_index_proof": "On the cylinder, each equivariant fixed-locus term agrees between the twisted and reference bundles. The summands differ by flat base characters with identical stabilizer action. Averaging gives zero relative local term for the projected APS problem.",
        "SMW_normalization": "In eight spin dimensions the chiral spinors are real. Quaternionic coefficient reality commutes with the finite group and the APS projectors, so the invariant complex index is even before taking the SMW half.",
        "conclusion": "The projected relative exponent is constant modulo integers along the path and equals the product phase. This permits compatible nonproduct metrics on a fixed atlas, with no claim about changes of atlas or nonbasic finite twists.",
    }


def build_report():
    parent, inputs, compact, retune = load_inputs()
    response = auxiliary.build_auxiliary_compact_index(inputs, compact, retune)
    constraints = retunes.build_retune_constraints(inputs, compact, retune)
    tensor_data = tensor_lattices.build_tensor_lattice_constraints(inputs, parent)
    report = {
        "version": "V119",
        "schema": "susy_v119_retune_and_response_compatibility_v1",
        "parent_core_sha256": PARENT_CORE,
        "full_auxiliary_compact_index": response,
        "fixed_atlas_eta_deformation": fixed_atlas_deformation(),
        "prescribed_smooth_and_split_response": standard_relative_response(parent, inputs),
        "same_spectrum_retune_constraints": constraints,
        "tensor_lattice_and_tadpole_constraints": tensor_data,
        "source_free_index_crosscheck": source_free_index_crosscheck(parent),
        "terminal_decision": {
            "full_smooth_auxiliary_inverse_split_trivial": True,
            "source_free_ordinary_smooth_counterexample": True,
            "specified_mass_preserving_retunes_can_match_both_gauge_witnesses": False,
            "fixed_parameter_ordinary_rank_two_tensor_action_repairs_anomalies": False,
            "arbitrary_off_split_orbifold_phase_matched": False,
            "same_action_microscopic_parent_accepted": False,
            "closed_gates": [],
        },
        "gate_ledger": {f"G{i}": "OPEN" for i in range(1, 9)},
        "artifact_hashes": {
            "generator_sha256": common.file_sha(Path(__file__)),
            "test_sha256": common.file_sha(TEST_PATH),
            "auxiliary_compact_index_sha256": common.file_sha(Path(auxiliary.__file__)),
            "retune_constraints_sha256": common.file_sha(Path(retunes.__file__)),
            "tensor_lattice_constraints_sha256": common.file_sha(Path(tensor_lattices.__file__)),
        },
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    paragraphs = [
        "# V119 Compatibility of the ordinary and compact responses",
        "An auxiliary extension of the full V118 inverse preserves both split wall terms. The ordinary rank-two tensor action has a counterexample even with zero integral tensor source. The mass-preserving flavor retunes studied here cannot pass both smooth gauge tests.",
        "## Full smooth inverse with a compact continuation",
        "The V118 fermion inverse uses the opposite signed relative index of the actual H3, H267 and vector multiplets. On the ordinary smooth subgroup take Y_i=λ−b_iℓ+τ_i h², where λ=p₁(T)/2, ℓ=(p₁(V)−h²)/2, h=c₁(L₂), b=(2,−1) and τ=(−60,−18). The projected gauge twist by the charge-one flat line has h′=h+β and ℓ′=ℓ−(s+h)β+2β², with s=c₁(E_w⊕E_c). Hence the shifts are (2s−118h)β−64β² and (−s−37h)β−16β². The terms of order four times β² vanish for the flat finite line. In the fixed ordinary even U convention the relative exponent is fermion minus the variation of the differential cup of the two sources. The inverse is the V118 filling index plus the cup difference Y₁′Y₂′−Y₁Y₂. These closed spin filling periods are integral. [Monnier–Moore, ordinary WCS action](https://arxiv.org/abs/1808.01334)",
        "On the split square cover a translation sign alone, applied to the physical coefficients, leaves charged color zero modes. The H3 B minus mode and adjoint Sigma contribute the relative factor (ρ⁻¹−1)E_c(L₂⁻²−1). Its horizontal index is −2 on S¹×S²×S² with primitive ρ on the circle, h=u and c₁(E_c)=v. The auxiliary phase would be −1 there.",
        "Instead precompose the vertical coefficient action by U→U⁴, V→V⁴, A→A. This corresponds to pulling back the coefficients by z→4z on the marked torus while retaining the original tangent spinor and geometry. It preserves the rotation relations and horizontal G, D_R and P265 data. The frozen translation eigenvalues all have fourth power one. Tensor the resulting coefficient modules by the real sign ε with both translations −1 and A and B_R acting trivially. Its character is invariant under the square quarter-turn, and its real structure preserves the SMW pairing.",
        "Both translation phases are now −1 for every auxiliary coefficient. The vertical kernel is empty in each chirality. Each positive vertical Dirac mass gives opposite eigenvalues on the projected split operator, so the eta phase is one before comparing finite twists to the reference with the same vertical lift. On ordinary smooth backgrounds the auxiliary spatial choices are absent and the SMW half gives exactly the V118 complex-half index. For the separate tensor term on split choose the basic pullback of the degree-eight difference from the five-dimensional base. That differential character vanishes by dimension. The compact continuation supplies exactly the color wall terms and the parity cup at z00, with the previously fixed unit Thom normalization.",
        "On a fixed finite quotient atlas this auxiliary relative phase is also invariant through compatible metrics and connections. In the equivariant APS interpolation each term at an isotropy fixed locus agrees for the twisted and reference summands, since the finite lines pull back from the base and have identical stabilizer action. Averaging gives zero relative local index term. The quaternionic coefficient reality makes the projected complex eight-dimensional APS index even, so its half is integral. This extends the product value along such paths. It leaves the inherited WCS evaluation on arbitrary orbifold atlases open. [Dai–Freed](https://arxiv.org/abs/hep-th/9405012) · [Equivariant APS index formula](https://academic.oup.com/imrn/article/2023/4/3138/6454154)",
        "## Two incompatible tests for flavor retunes",
        "Fix the gauge lift and H3/vector action, preserve the neutral Phi VEVs and the written full-rank S2–S6 and symmetric S4 mass tensors. Let n count odd S2 eigenphases. The S6 eigenphases are their inverses. The S4 eigenvalues ±i occur in pairs, and the commuting retunes of the empty translation orbits have multiplicities divisible by four on each charged four-orbit sector. These statements follow from mass invariance and from the transitive square rotation on the four joint translation characters.",
        "On S¹×(S²)³ with h=s=u+v+w the weighted index changes by 2n modulo four from the V113 unretuned index divisible by four. The S2/S6 powers contribute ±(1³−3³) per odd pair, and the S4 cubes and whole-orbit changes contribute zero. Every integral source refinement in the inherited even U convention is trivial there. Matching requires n even.",
        "On L³₄×S²×S² with h=s=u+v the reference phase exponent is 1/4 on both spin lifts. Each odd S2/S6 pair changes the odd Dirac index by ten. The S4 pairs and four-orbit shifts leave the exponent modulo 1/2 equal to (1−3n)/4, since the charge-two index shifts are even. The entire inherited even U refinement range on this lens product is 0 or 1/2. Matching requires n odd. The S4 quarter-turn on a two-dimensional real subspace together with the verified neutral four-orbit shift is an explicit lift with n=0. It preserves the V117 pure smooth census and has lens exponent 1/4 on both spins.",
        "The joint finite test is independent of the gauge-product tradeoff. To match the pure D_R axis by a quarter-integral even U response the total signed odd count O must be zero modulo eight, from the lens numerator 5O+8E over 32. The fixed even-parity odd count is two. The odd-parity count is then six modulo eight. After subtracting both axes the RP⁷ Klein diagonal detects the resulting mixed phase of exponent ±1/4, beyond the inherited even U values 0 and 1/2.",
        "The same conclusions allow H3 scalar rephasings under the full-rank three-family up Yukawa and the written GM term. The B0 VEV keeps the B phase zero and the GM term requires opposite A and C shifts. If the A shift is t, the determinant of the order-four family action in the up channel requires det(U)²=i^(−3t), hence t is even. The nonzero option exchanges the smooth phases of the equal-charge A and C hypers and leaves the tests unchanged.",
        "## Rank-two lattice and a source-free witness",
        "At T=1 the two integral unimodular lattices of signature (1,1) are U and I₁,₁. The fixed Gram data allow the odd realization a=(3,1), b=(0,−2), c=(−384,88), obtained by (x,y)→(x/2+y,−x/2+y) from the frozen U coordinates. Its a is characteristic and the connected quotient source remains integral. A lattice monodromy preserving the connected gauge and gravity polynomials must fix a and b. Their Gram determinant −36 makes that action the identity. The P-only RP⁷ exponent has denominator sixteen, while any ordinary normalized quadratic linking refinement on the exponent-two torsion group has quarter-integral values. This restriction also applies to the full bare Klein diagonal and excludes a conventional lattice switch as a repair of the locked parity. [Monnier–Moore, quadratic refinements](https://arxiv.org/abs/1808.01334)",
        "The three-sphere product used above carries a nonzero tensor tadpole. A second circle test avoids that qualification. Wall's existence theorem gives a simply connected torsion-free spin six-manifold with H²=Zh, ∫h³=2, p₁=64h² and b₃=4. The cubic is even, and 128k−8k³ is divisible by 24 for every k, as required. Its Euler characteristic is zero, so a tangent field together with the circle tangent frames two normal directions on the seven-manifold. Take E_w=L₂⊕1 with c₁(L₂)=h and an SU3 color bundle with c₂(E_c)=14h². The map c₂:BSU3→K(Z,4) is 6-connected, so this class lifts on the six-complex. Then λ=32h², ℓ=−14h² and both integral source classes vanish. [Wall, six-manifold existence theorem](https://doi.org/10.1007/BF01389738)",
        "Put primitive D_R holonomy on the added circle. Its integral Chern class is zero. The differential source variation is flat, pulled from the circle times the gauge classes. Its product with the reference source is zero since the latter has zero characteristic, and its self-cup vanishes because the circle line has zero integral class. The full V118 relative index gives weighted index 414, hence phase −1. For the alternate Pontryagin convention use c₂(E_c)=−13h² on the same manifold. The source again vanishes and the index is 198, with the same phase. This removes the integral tensor tadpole from the ordinary smooth obstruction. It does not impose or solve the tensor dynamical equations.",
        "The certificate also tests whole-orbit charge changes at fixed H3 and selected phases. The frozen moment congruence permits some additional integral odd-lattice charge choices. For each such choice a Wall-manifold witness with zero integral tensor source still gives −1 under the stated character assumptions. The retained parity and the lattice-independent source-free tests therefore require changing more than the tensor lattice or the spectator charge counts.",
        "The constructed inverse is a formal response on the stated ordinary and compact background classes. A microscopic source of that inverse, an analysis on general orbifold atlases, and the other gate requirements remain open. G1–G8 remain open.",
        f"Certificate SHA-256 core `{report['core_sha256']}`.",
    ]
    return "\n\n".join(paragraphs) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write the JSON certificate and Markdown report")
    args = parser.parse_args()
    report = build_report()
    if args.write:
        OUT_JSON.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8", newline="\n")
        OUT_MD.write_text(render_markdown(report), encoding="utf-8", newline="\n")
    print(json.dumps({"version": report["version"], "core_sha256": report["core_sha256"],
                      "closed_gates": report["terminal_decision"]["closed_gates"]}, indent=2))


if __name__ == "__main__":
    main()
