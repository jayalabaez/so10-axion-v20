"""Calibrate the tensor sign against the actual bulk fields and retest the V131 fibre."""

import argparse
import json
from pathlib import Path

import susy_v131_magnetic_source_and_string_audit as previous
import v132_corrected_lens_current as current
import v132_fibre_phase as phase
import v132_fibre_worldsheet as worldsheet
import v132_height_probe as height


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V132_BULK_SIGN_AND_FIBRE_VIABILITY_AUDIT"
OUT_JSON,OUT_MD = ROOT/(STEM+".json"),ROOT/(STEM+".md")
PARENT_CORE = "286584f12827aecd23522f51324d5188377d76a9ec013a6e84bdbeca3aba807f"
common,require = previous.common,previous.require


def load_parents():
    v131 = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in v131["artifact_hashes"].items():
        require(common.file_sha(ROOT/name) == digest, "V131 source mismatch: "+name)
    require(previous.render_markdown(v131) == previous.OUT_MD.read_text(encoding="utf-8"),
            "V131 document differs from its certificate")
    pins = v131["bound_ancestor_cores"]
    return {
        91:common.load_bound(previous.a91.OUT_JSON,pins["V91"]),
        102:common.load_bound(ROOT/"SUSY_V102_CUBIC_EXCLUSION_COMMON_TENSOR_TARGET_AUDIT.json",
                              "3d3f664328d8e92b069ff75f2f9599287e65703fa37c565e998351e07ea6e79e"),
        117:common.load_bound(ROOT/"SUSY_V117_FINITE_BORDISM_AND_HOLONOMY_AUDIT.json",
                              "c109646743cf80667386d75c5efef7567ae8b46b8498cf5d486511c09dfec074"),
        119:common.load_bound(previous.previous.a119.OUT_JSON,pins["V119"]),
        120:common.load_bound(previous.previous.a120.OUT_JSON,"07c02e476e216e8b42bf1f7dbb69a050f4675734b3bf5f6612cb9a5c9c24c427"),
        130:common.load_bound(previous.previous.OUT_JSON,pins["V130"]),
        131:v131,
    }


def build_report():
    p = load_parents()
    fibre = worldsheet.build_fibre_worldsheet(p[91],p[119],p[131])
    lens = current.build_corrected_lens_current(p[119],p[130],p[131])
    finite = current.ordinary_finite_shift(p[117],p[120])
    effective = phase.build_fibre_phase(p[131])
    geometry = height.build_height_probe(p[91],p[102],p[119],p[131])
    require(fibre["perturbative_calibration"]["matching_sign"] == "plus_b"
            and fibre["fibre"]["geometric_SO11_U1_levels"] == [1,148], "bulk calibration changed")
    # Verify the other computation of the source, by forgetting vertical
    # isotropy in the combined-spin expression on the effective quotient.
    monomials = effective["degree_four_monomials"]
    for row in effective["effective_source_by_horizontal_tag"].values():
        values = dict(zip(monomials,row["aligned_plus_b_Y2"],strict=True))
        require(values["f*u"] == 6 and values["d*f"] == 1 and values["d**2"] == 0,
                "the effective formula differs from the calibrated smooth current")
    paths = [Path(m.__file__) for m in (current,phase,worldsheet,height)] + [Path(__file__)]
    paths += [ROOT/("test_"+f.name) for f in paths]
    report = {
        "version":"V132","schema":"susy_v132_bulk_sign_and_fibre_viability_v1",
        "parent_core_sha256":PARENT_CORE,"bound_ancestor_cores":{"V"+str(n):v["core_sha256"] for n,v in p.items()},
        "bulk_and_fibre":fibre, "corrected_lens":lens, "ordinary_finite_branch_comparison":finite,
        "effective_string_phase":effective, "height_and_geometry":geometry,
        "terminal_decision":{
            "bulk_polynomial_selects_plus_b_for_stated_cartan_convention":True,
            "V131_regular_point_bulk_current_required_on_matching_branch":False,
            "known_string_current_localized_on_matching_benchmark":True,
            "normal_reference_ambiguity_disappears_on_all_integral_source_free_backgrounds":False,
            "ordinary_geometric_string_current_supplies_required_central_residue":False,
            "complete_compact_theory_or_physical_spectrum_established":False,"closed_gates":[],
        },
        "gate_ledger":p[131]["gate_ledger"],"artifact_hashes":{f.name:common.file_sha(f) for f in paths},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    return f"""# V132. Which tensor sign matches the matter, and can the fibre string work?

V131 found a possible extra string after adopting the inherited minus sign for the Spin(11) tensor source. Recomputing the six-dimensional anomaly directly from the fields selects the **plus sign** in the project's stated Pontryagin and Dirac conventions. This corrects the physical interpretation of V130 and V131. The corrected model passes the basic fibre current-algebra test and no longer requires a bulk magnetic current away from the fixed points on the benchmark. A fixed-point charge still lacks a microscopic source.

## A sign determined by the fields

Write p=p₁(V)=Σxᵢ² for the five real vector planes, λ=p₁(T)/2, h=c₁(L₂) for the charge-two determinant, and ℓ=(p−h²)/2. The frozen vectors are a=(2,2), b=(2,−1), c=(−472,−148) in the even hyperbolic lattice. V119 recorded two integral possibilities Y±=(a/2)λ ± (b/2)p + (c/8)h². Holding these definitions fixed, they give different local anomalies. [V119 sign conventions](SUSY_V119_RETUNE_AND_RESPONSE_COMPATIBILITY_AUDIT.md)

The three vector hypermultiplets have external charges 6, 4 and 6. The Spin(11) vector and adjoint have squared-weight traces 2p and 18p. The net second Chern character is −6p, so multiplication by the Dirac genus gives +λp/2. The charge-squared sum of the three vectors gives +11h²p. The quartic gauge term is −p²/2 and fixes the relative overall orientation of the comparison. Including the charged singlets and gravitational fields, the independent coefficients of (λ², p₂(T), λp, p², λh², ph², h⁴) are

`(1, 0, 1/2, −1/2, −155/2, 11, 2183/2).`

This polynomial equals ½Y₊·Y₊. The difference from ½Y₋·Y₋ is p(λ+22h²). Two integral tests distinguish the signs independently. On (S²)⁴ the Spin-dependent characteristic number is +704 for the matter and the plus branch, and −704 for the minus branch. On K3 × S² × S² the corresponding values are −96 and +96. These are tests of the local anomaly polynomial. Exponentiating an integral number on a closed eight-manifold would erase their difference. [Green–Schwarz construction](https://arxiv.org/abs/1808.01334)

## Recomputed magnetic current and phase

The change of source is Y₊−Y₋=b p. On the primitive smooth lens-torus cover with unit sphere flux f, lens generator u and translation sign d, the corrected integral sources are Y₁=4fu and Y₂=6fu+fd. The d² term in V131 has canceled. Since E₁₁−E₀₀=d−2u, the single signed current **W_b=f(E₁₁−E₀₀)** balances both equations at all four horizontal order-four tags. The smooth tensor cross phase remains +1. On this complete current the external determinant now gives the required minus sign in the two odd-level sectors. The weak determinant gives +1 in every sector. This reverses V131's determinant comparison for the old source. [V131 section and line conventions](SUSY_V131_MAGNETIC_SOURCE_AND_STRING_AUDIT.md)

The corrected fixed-section current extends to the vertical spin double. For independent horizontal tag j, let w=u+v, where v is the vertical generator, and N=2w. The known charge b can use W_b=f(E₁₁−E₀₀)+2(1+j)u N. In particular its regular-point restriction vanishes, including at j=0. The supplemental charge e=(1,0) still has the formal current W_e=−3wN. On the effective vertical C4 family, the combined spin lift of T⊕V⊕L₂, with L₂ taken as a real plane, provides an integral class for Y₂. For the physical orientation Q=−e the finite relative string phases at z00, z11 and the order-two orbit are **(−1,+1,−1)**. Independent round Dirac spectra give the same values. [String anomaly inflow](https://arxiv.org/abs/1608.05894)

**The magnetic obstruction survives.** The transverse combination χ(Y)=Y₁+2Y₂ is unchanged by b p. At a quarter-turn fixed point it restricts to 6v² on the spin double. Cancellation requires 2v² in ℤ/8. Under BC8→BC4 the pullback of an ordinary degree-four class is 0 or 4v². Ordinary invariant geometric strings, even with an extra lattice charge, have Thom classes in this image when the central kernel acts trivially on coordinates and normals. The formal current with the odd normal root therefore needs a mechanism that couples to that central sign, or an independently justified change to the allowed backgrounds. Computing the electric string phase does not construct its magnetic source.

**The original source-free sign test also changes.** Keep the same primitive monodromy and Wilson signs, move the unit sphere flux into one color plane, and choose the independent basic vacuum line M⁻¹ to cancel the deck charge. The weak bundle is trivial and the color bundle is (F⊕1⊕1) twisted by the translation sign. Thus ℓ=−d², h′²=d² and λ=0 integrally. Both corrected integral sources vanish while the relative reference cup c N² still gives half a turn. This varies the connected gauge background from the numerical V129 benchmark. It rules out an argument that *every* source-free marked background makes the two reference choices equal. [V130 reference comparison](SUSY_V130_LENS_TENSOR_AND_ATLAS_AUDIT.md)

On the round L(8,1) origin section the differential class χ(Y) has period 1/8 turn even when the integral source vanishes. The tangent contribution follows from λ(TL)=−12ξ(D) modulo one and the normal term from the linking of M with itself. The difference from the same metric with split normal transport is 3/4 turn. This fixes a period to be accounted for by a differential trivialization or its three-form on the stated background. [Dai–Freed index conventions](https://arxiv.org/abs/hep-th/9405012)

For the normalized ordinary finite comparison in V120, the change in p(λ+22h²) under the compensated C4 twist reduces to ρ²λ+2ρ⁴, with ρ the order-four differential line. Terms carrying a factor of four after extracting ρ vanish. The remaining reduction uses p=h²+2ℓ and the vanishing of w₄ on a closed spin seven-manifold. Both primitive V117 seven-dimensional lens spin generators have λ=2c₁(ρ)², so this remaining character vanishes on both and hence on their entire bordism group. The V120 ordinary relative cancellation on its reconstructed spectrum survives the sign correction in that domain. [V117 bordism generators](SUSY_V117_FINITE_BORDISM_AND_HOLONOMY_AUDIT.md) · [V120 spectrum and scope](SUSY_V120_GLOBAL_COVER_AND_BOUNDARY_AUDIT.md)

## Fibre-string and geometric tests

In the conditional F₄ geometry the primitive fibre has interacting central charges (c_L,c_R)=(20,6). On the corrected branch both gauge factors have positive left levels, 1 for Spin(11) and 148 for the external U(1). Their current algebras use 13/2 units of the left central charge. An explicit vector of the even D₁₆⁺ lattice realizes both levels and the required diagonal central identification. On the old branch the Spin(11) anomaly would require at least 11/2 units on the right, where the commuting supersymmetry SU(2) also needs one unit. The sum exceeds six. These are tests of a conventional compact unitary fibre string with a neutral center of mass. Realizing the current algebra is only one part of building its worldsheet. [Branes and the Swampland](https://arxiv.org/abs/1905.08261)

Two conventional perturbative heterotic K3 constructions fail when all the frozen charged matter comes from the ten-dimensional adjoint in a smooth bundle background. With vector structure in Spin(32)/ℤ₂, Riemann–Roch forces at least 12 charge-six singlet hypermultiplets, while the specified spectrum contains 11. In E₈ × E₈ the level-one Spin(11) lies in one E₈. Its vector representation occurs with a real multiplicity space of dimension five. The required charge magnitudes four and six occupy two distinct charged real planes, leaving a real neutral line. Smooth holonomy preserving the gauge group fixes that line on simply connected K3 and leaves extra massless gauge generators. These exclusions assume the specified perturbative origin of the fields. They leave singular or nonperturbative realizations undecided. [Smooth heterotic bundles on K3](https://arxiv.org/abs/hep-th/0612030)

The geometric height is achievable on separate complex elliptic K3 surfaces. Primitive sections of heights 37 and 148 each admit an explicit lattice construction with the required D₆ fibre. Neither marked section fits the ordinary minimal, holomorphic Morrison–Park form on the ruling. For a primitive global realization by a nonminimal transformation on F₄, the scaling divisor must be at least 5S+26F or 23S+122F in the two respective height conventions. These are necessary conditions on the frozen model. The constructed K3s have their own periods and equations. [Tall sections from non-minimal transformations](https://arxiv.org/abs/1606.07444) · [Elliptic surfaces and heights](https://arxiv.org/abs/0907.0298)

**G1–G8 remain open.** The bulk sign, the corrected benchmark current, and the fibre's relative fixed-point phases are determined. A complete theory still needs a physical magnetic source sensitive to the central sign and a compact realization with the required spectrum. The calculation establishes consistency conditions and exclusions, without an experimental prediction confirming new physics.

Certificate SHA-256 core `{report['core_sha256']}`.
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    opts = parser.parse_args()
    result = build_report()
    if opts.write:
        OUT_JSON.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n",encoding="utf-8",newline="\n")
        OUT_MD.write_text(render_markdown(result),encoding="utf-8",newline="\n")
    print(json.dumps({"version":result["version"],"core_sha256":result["core_sha256"],
                      "closed_gates":result["terminal_decision"]["closed_gates"]}))


if __name__ == "__main__":
    main()
