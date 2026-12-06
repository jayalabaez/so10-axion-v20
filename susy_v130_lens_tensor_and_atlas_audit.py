"""Test the two V129 reference phases against the tensor source and atlas changes."""

import argparse
from fractions import Fraction
import json
from pathlib import Path

import susy_v116_stratum_pushforward_and_vortex_audit as a116
import susy_v119_retune_and_response_compatibility_audit as a119
import susy_v120_global_cover_and_boundary_audit as a120
import susy_v129_lift_projection_and_geometry_audit as previous
import v130_atlas_rebasing as atlas
import v130_compensated_lens_operator as fermions
import v130_fixed_reference_terms as fixed
import v130_lens_tensor_response as tensor


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V130_LENS_TENSOR_AND_ATLAS_AUDIT"
OUT_JSON, OUT_MD = ROOT / (STEM+".json"), ROOT / (STEM+".md")
PARENT_CORE = "cf0b85d5881d753dec91897cb1081647075be10087006da62548cecc17871a11"
common, require = previous.common, previous.require


def load_parents():
    v129 = common.load_bound(previous.OUT_JSON, PARENT_CORE)
    for name, digest in v129["artifact_hashes"].items():
        require(common.file_sha(ROOT/name) == digest, "V129 source mismatch: "+name)
    require(previous.render_markdown(v129) == previous.OUT_MD.read_text(encoding="utf-8"),
            "V129 Markdown differs from the parent certificate")
    pins = v129["bound_ancestor_cores"]
    v126 = common.load_bound(previous.v126_audit.OUT_JSON, pins["V126"])
    v125 = common.load_bound(previous.v125_audit.OUT_JSON, v126["bound_ancestor_cores"]["V125"])
    return {
        114: common.load_bound(previous.v114_audit.OUT_JSON, v125["round_product_benchmark"]["parent_V114_core"]),
        116: common.load_bound(a116.OUT_JSON, "ccd590e0072b2cd9822306f14803bed6bfd047e4ecabdcab3d458fa0fed05a68"),
        119: common.load_bound(a119.OUT_JSON, "d1307df5b8446d88c9aea94da04da575a9304e74a95969d9f5478d1280988cdb"),
        120: common.load_bound(a120.OUT_JSON, "07c02e476e216e8b42bf1f7dbb69a050f4675734b3bf5f6612cb9a5c9c24c427"),
        122: common.load_bound(previous.v122_audit.OUT_JSON, pins["V122"]),
        123: common.load_bound(previous.v123_audit.OUT_JSON, pins["V123"]),
        125: v125, 126: v126, 129: v129,
    }


def source_comparison(smooth, local):
    tadpole = smooth["integral_tadpole"]
    degree = local["pushforward"]["uniformizing_normal_degree_at_z00"]
    target = tadpole["required_pi_push_magnetic_current_lens_Z8"][1]
    require(target == 4 and degree == 4, "the required projection or local normal degree changed")
    # An ordinary coarse integral Thom pushforward with coefficient y restricts
    # to degree*y on the uniformizing torus. This is a charge test in H²(Y;Z).
    residues = [y for y in range(8) if degree*y % 8 == target]
    return {
        "required_charge_in_lens_Z8": target,
        "coarse_z00_correction_levels_in_primitive_lens_units": residues,
        "coarse_levels_from_normal_line_alone_in_primitive_lens_units": [0,2,4,6],
        "coarse_z00_with_M_matches_projection": degree % 8 == target,
        "unit_smooth_origin_with_2N_matches_projection": 2*2 % 8 == target,
        "scope": "At the origin, a coarse supported integral Thom class restricts with normal degree four. A coefficient y made from c1(N) alone is even and gives zero; c1(M) is a possible odd coefficient. This only constructs the required fibre-integrated class. Different choices can have different residual classes in the kernel of the pushforward and different defect actions.",
        "relative_exponent_with_current": "-<flat(M) cup c1(L) cup pi_!J2,[Y]> if char(Y2)+J2=0. Flat(M) has degree one, both integral factors have degree two. A root shift of order two pairs trivially with the multiple of four pi_!J2.",
        "effective_source_response": "At level k, pair k*pi^*(flat(M) cup c1(L)) with the cycle Poincare dual to J2. By the projection formula this cancels k times the raw Q exponent on closed backgrounds satisfying the projected Bianchi identity. Root independence holds for the net balancing current. This constructs an effective coupling for a specified source, with no microscopic string action or boundary extension assumed.",
        "checks": {"primitive_root_and_charge_source_turns": str(-atlas.lens_pairing(8,1,target) % 1),
                   "second_root_same_plane_and_current_turns": str(-atlas.lens_pairing(8,5,target) % 1)},
    }


def build_report():
    parents = load_parents()
    v129 = parents[129]
    smooth = tensor.build_lens_tensor_response(parents[119], parents[120], v129)
    operator = fermions.build_compensated_lens_operator(*(parents[n] for n in (114,122,123,125,129)))
    local = fixed.build_fixed_reference_terms(v129, parents[116])
    rebase = atlas.build_atlas_rebasing(parents[122], parents[123], v129)
    source = source_comparison(smooth, local)
    require(source["coarse_z00_correction_levels_in_primitive_lens_units"] == [1,3,5,7]
            and len(set(source["checks"].values())) == 1, "source charge comparison failed")
    for i, label in enumerate(local["sector_order"]):
        require(rebase["sectors"][label]["raw_Q_turns"] == local["site_levels_to_sector_turns_on_lens"]["100"][i],
                "the rebasing witness and localized counterterm give different signs")
        row = operator["sectors"][label]
        require(Fraction(row["primitive_minus_zero_turns_real"]) % 1 == 0
                and row["all_64_transports_turns_mod_one"] == "3/8"
                and smooth["ordinary_smooth_turns_by_sector"][label] == "0",
                "unexpected smooth tensor phase or named fermion response")
    require(smooth["fiber_integrated_sources_in_units_of_4m"] == [0, 1],
            "the smooth tensor source changed")
    paths = [Path(m.__file__) for m in (atlas, fermions, fixed, tensor)] + [Path(__file__)]
    paths += [ROOT/("test_"+p.name) for p in paths]
    report = {
        "version": "V130", "schema": "susy_v130_lens_tensor_and_atlas_v1", "parent_core_sha256": PARENT_CORE,
        "bound_ancestor_cores": {"V"+str(n): v["core_sha256"] for n,v in parents.items()},
        "smooth_tensor": smooth, "projected_fermions": operator, "marked_fixed_sections": local,
        "quotient_atlas_comparison": rebase, "source_charge_comparison": source,
        "terminal_decision": {
            "smooth_even_U_factor_on_primitive_lens": "+1", "source_free_primitive_lens": False,
            "two_reference_options_agree_on_the_frozen_source_free_pullback_family": True,
            "raw_extra_Q_descends_with_unit_split_ratio_under_the_specified_shears": False,
            "additional_raw_marked_fixed_section_term_exists": True,
            "absolute_equivariant_tensor_and_source_action_derived": False, "closed_gates": [],
        },
        "gate_ledger": v129["gate_ledger"], "artifact_hashes": {p.name:common.file_sha(p) for p in paths},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    return f"""# V130. What distinguishes the two lens-space reference phases?

The test space is a square torus with a quarter-turn around the generator of L(8,1), fibred over L(8,1) × S². The determinant has unit flux through the sphere. V129's two flat-reference prescriptions differ by a sign in the two sectors with spatial rotation parity α=1. V130 finds that the same torus monodromy and internal Wilson lines produce a nonzero integral tensor source. The lens example therefore probes a background requiring a source if a globally trivialized tensor field is part of the theory.

## The tensor source decides the source-free test

Let π be the smooth torus projection before the vertical C4 quotient, N the flat quarter-turn normal line, and M a flat C8 lift with N=2M. Line classes use additive differential-cohomology notation. Let d be the sign line on both torus translations with trivial value on the deck generator. On the torus mapping three-manifold over the lens generator the torsion translation group is the cokernel of J−1, hence C2. The torsion cycle links itself by 1/2. The fibre integral π!d² is consequently the sign line on the base. On the primitive lens its characteristic is 4u in H²(L(8,1);ℤ)=ℤ/8, where u is a generator.

With the inherited even hyperbolic tensor lattice U, precisely three of the five gauge planes carry the translation sign. The first tensor source Y₁ is pulled back with even integral characteristic. The second has an odd d² coefficient. Purely basic and mixed basic-times-d terms have zero fibre integral. Thus π!Y₁=0 and π!Y₂=2N. The ordinary smooth tensor phase exp(2πi∫Y₁Y₂) is **+1** in every sector. Its unity coexists with a nonzero tensor source on the primitive lens. On the split smooth cover the translation sign is topologically trivial on the torus and its square vanishes. These computations use the inherited smooth action. [Smooth Green–Schwarz construction](https://arxiv.org/abs/1808.01334)

The identity π!Y₂=2N extends to pullbacks of the fixed pointed, flat quarter-turn family because the fibre integral of d² is a flat character of C4 determined by its value on the generator. In this extension the gauge planes retain their frozen translation characters, the other gauge factors are basic up to such signs, and the tangent connection splits. Write c for the differential determinant class. With N=2M, the disputed differential cup obeys

`N² = M·(2N) = M·π!Y₂.`

The product with a flat M depends only on the integral characteristic of its partner. If the integral tensor source vanishes on the cover, then N²=0. Hence **the two V129 prescriptions agree on every source-free background of this class**, for arbitrary determinant flux. This conclusion even allows the covering atlas to be a physical marking. Other components of the source can obstruct the full Bianchi identity even when N² vanishes.

With an integral string current J₂ in the convention char(Y₂)+J₂=0, the relative exponent is instead −⟨M_flat ∪ c₁(L) ∪ π!J₂,[Y]⟩. Here M_flat has degree one with coefficients in ℝ/ℤ, and each integral class has degree two. Changing the root by a sign leaves this evaluation unchanged because π!J₂=−char(2N) is twice an integral class. On the primitive lens a compensating current must push forward to the nonzero class 4u. This gives a necessary source charge and evaluates the disputed term using that charge. Its physical realization and the source's own action require further input. [Differential cup product and fibre integration](https://arxiv.org/abs/math/0211216)

An explicit smooth representative of the required projection is j!(4u) at the origin section j. It is dual to the sphere times a lens loop in class four. For a source defined on the coarse space at this section, the local normal map w=z⁴ multiplies its Thom class by four on pullback. The required coarse coefficient y then solves 4y=4u. In the lens torsion group the four solutions are u, 3u, 5u and 7u. A coefficient built only from c₁(N)=2u gives zero after pullback. The marked root c₁(M)=u supplies one candidate. Both constructions match the projected charge. Components of the full source class in the kernel of π! and the physical string action must still be determined. [Coarse normal degree in V116](SUSY_V116_STRATUM_PUSHFORWARD_AND_VORTEX_AUDIT.md)

There is also an effective coupling for a specified balancing current. On its closed three-dimensional anomaly cycle integrate the pullback of M_flat ∪ c₁(L), with the same integer coefficient as the raw reference cup. The projection formula gives exactly the opposite exponent when the projected Bianchi identity holds. On the origin representative, M has holonomy −1 along the class-four loop, giving half a turn at unit flux. The net coupling is root independent. A microscopic string theory would need to produce that coupling, including its behavior on boundaries.

## Changing the covering presentation

There is a second test on the background geometry, independent of the tensor calculation. Write a group element on the common cover as (v,i,j), with torus translation v, vertical rotation i and lens deck power j. For raw quarter-turn power t its rotation exponent is i+tj. Sending (v,i,j) to (v,i+bj,j) and t to t−b preserves this action, the multiplication with translations, and the fixed strata. On the spin cover use a lift of b modulo eight. The vertical central sign is fixed. In the specified compensated lift the horizontal order-four and parity tags change to (a+b,p+αb). The associated total field actions agree on the common cover. [V122 lift and marked background conventions](SUSY_V122_MARKED_PARITY_ETA_AUDIT.md) · [Quotient-stack presentations](https://arxiv.org/abs/hep-th/0102211)

Take (t,a,p)=(1,−1,α) and b=1. The split presentation has (0,0,0). The extra raw reference gives signs (+,+,−,−) in order (α,τ)=(0,0),(0,1),(1,0),(1,1). Its split value is + in all four. An action ratio depending only on this quotient and the total transported bundles, normalized to unity on all split presentations, must be unity on both sides. Under that choice of background data the extra raw term is excluded. V122 explicitly retained a chosen cover and deck. A theory keeping this extra marking can distinguish the two presentations. The shear by itself does not establish the transformation of a separate tensor or string trivialization.

For an ordinary integral cup linear in the determinant, let R be the independent flat C4 tag. The marked terms cR², cRN, cN² generate C4 × C2 × C2 on the specified family of spin bases with liftable N. Unit-flux products of a sphere with L(4,1) or L(8,1) detect all sixteen coefficients. Invariance leaves a C4 generated by c(R+N)². Its primitive value on a split L(4,1) witness is one quarter turn. Thus this completion of an odd raw coefficient changes the split response. A separate calculation of marked section terms gives an allowed unit coupling ∫cN² at the active z00 site. It reproduces the V129 signs. The spin-bordism relation [RP³, holonomy 4]=4[L(8,1), holonomy 1] in Ω₃ˢᵖⁱⁿ(BC8) excludes a root-independent bordism character whose fourth power equals this coupling. This obstructs the proposed division by the coarse normal degree four. [Marked reference choices in V129](SUSY_V129_LIFT_PROJECTION_AND_GEOMETRY_AUDIT.md)

## Independent fermion check

On the round product, each nonzero vertical mass μ pairs the horizontal eigenvalues into ±√(d²+μ²). Their contributions to the spectral asymmetry cancel at any fibre radius. The surviving spectrum tested here includes H267, the active V123 packets, the six named V114 modes, and the localized partner P_A. Its net sphere index is 28. Across both lens spin structures, four deck powers, four horizontal C4 tags, two horizontal parities and four spatial sectors, the exponent is **3/8 turn** for unit sphere flux. This is a contribution of the listed fermions. It is common to both prescriptions. The flux background is off shell for a nowhere-zero Higgs of charge two. [Spherical spin-Dirac spectrum](https://www.math.uni-potsdam.de/fileadmin/user_upload/Prof-Geometrie/Dokumente/Publikationen/determinante.pdf)

If all three historical z00 families and their stated V90 partners survive each spatial projection with the specified lift, their additional sphere index is −62. The enlarged subtotal has exponent **11/16 turn** in both prescriptions. This value depends on that extra assumption about the localized fields. On round L(8m,1) products with primitive pulled-back C8 holonomy and unit sphere flux, the reference cup is m/2 turns, so the sign distinction recurs for every odd m. [Historical local-field charges](SUSY_V90_EXTERNAL_C8_QUOTIENT_DAIFREED_REES_EQUIVARIANCE_AUDIT.md)

## Status

G1–G8 remain open. The primitive lens distinguishes the two prescriptions only when the integral source-free condition is relaxed. A microscopic comparison on that background requires an allowed string current with the computed charge and a derivation of its phase together with the tensor response at the orbifold fixed points. The result constrains the candidate theory. Its experimental viability remains open.

Certificate SHA-256 core `{report['core_sha256']}`.
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    report = build_report()
    if args.write:
        OUT_JSON.write_text(json.dumps(report, sort_keys=True, indent=2)+"\n", encoding="utf-8", newline="\n")
        OUT_MD.write_text(render_markdown(report), encoding="utf-8", newline="\n")
    print(json.dumps({"version": report["version"], "core_sha256": report["core_sha256"],
                      "closed_gates": report["terminal_decision"]["closed_gates"]}))


if __name__ == "__main__":
    main()
