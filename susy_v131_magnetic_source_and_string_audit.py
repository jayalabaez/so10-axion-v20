"""Reconstruct the V130 magnetic current and test its extension to fixed isotropy."""

import argparse
from fractions import Fraction
import json
from pathlib import Path

import susy_v83_cyclic_parent_wcs_instanton_string_audit as a83
import susy_v91_spinc_quantization_tensor_cone_finite_torsion_audit as a91
import susy_v113_compact_wall_monodromy_audit as a113
import susy_v115_b0_defect_inflow_audit as a115
import susy_v130_lens_tensor_and_atlas_audit as previous
import v131_lifted_orbifold_source as orbifold
import v131_origin_thom as thom
import v131_smooth_source as smooth
import v131_string_response as string


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V131_MAGNETIC_SOURCE_AND_STRING_AUDIT"
OUT_JSON, OUT_MD = ROOT/(STEM+".json"), ROOT/(STEM+".md")
PARENT_CORE = "6955b3c2e54d9123b4fb6ba56c02f44362fbe838d6ad2ee2435378e82c738add"
common, require = previous.common, previous.require


def load_parents():
    v130 = common.load_bound(previous.OUT_JSON, PARENT_CORE)
    for name, digest in v130["artifact_hashes"].items():
        require(common.file_sha(ROOT/name) == digest, "V130 source mismatch: "+name)
    require(previous.render_markdown(v130) == previous.OUT_MD.read_text(encoding="utf-8"),
            "V130 report differs from its certificate")
    ancestors = v130["bound_ancestor_cores"]
    return {
        83: common.load_bound(a83.OUT_JSON, "a2133df04b79a28d87dc9248aa5fac52c9392137e21ce1099034a6cba2048456"),
        91: common.load_bound(a91.OUT_JSON, "4a581af0dd4cfc6fd3f66ef1e3ea2801b9770c67822d984a02deb602865c0322"),
        113: common.load_bound(a113.OUT_JSON, "b3763f3e8430243d707649a3d34e97b700f7111fac1dc6095c7a812de80023d7"),
        115: common.load_bound(a115.OUT_JSON, "1a8854e3216455b3b2e399abe4bfe2305a508ad5b638c45631950fd2540f37e1"),
        116: common.load_bound(previous.a116.OUT_JSON, ancestors["V116"]),
        119: common.load_bound(previous.a119.OUT_JSON, ancestors["V119"]),
        130: v130,
    }


def fibre_candidate(v91, lifted):
    cone = v91["tensor_cone"]
    mapping = cone["F4_lattice_map"]
    require(mapping["columns_in_S_F_basis"] == [[0,-1],[-1,-2]]
            and mapping["b_maps_to_S"] == [1,0] and cone["J_dot_F"] == "1/(2*t)"
            and lifted["integral_balancing_coupling"]["additional_lattice_vector"] == [1,0],
            "the V91 curve or the new lattice charge changed")
    return {
        "candidate_charge_in_effective_orientation": [-1,0],
        "effective_orientation_current": "+3wN",
        "curve_in_V91_conditional_geometry": "fibre F of the Hirzebruch surface F4",
        "tension_in_V91_chamber": cone["J_dot_F"], "chamber": cone["gauge_positive_chamber"],
        "criterion": "An effective curve mS+nF has charge m(2,-1)-n(1,0), so chi=-n. At a primitive fixed section a supported unit Thom current multiplies its coefficient by the normal Euler class 2v. Reproducing 2v² mod 8 needs odd total chi-weighted root coefficient, hence an odd fibre coefficient in at least one contributing charge. F has the smallest possible positive fibre coefficient.",
        "physical_curve_and_elliptic_model_established": cone["candidate_spectrum_realized_geometrically"],
    }


def complete_string_phase(v130, smooth_source):
    require(smooth_source["raw_primitive_unit_flux"]["Y"][1] == [6,1,0,1],
            "the signed source cycle changed")
    # W has an origin class-four loop times the flux sphere, plus one
    # positive L8 at z11 and one negative L8 at z00 at points of the sphere.
    def evaluate(degree, basic_weight, translation_bit, level):
        z00 = basic_weight % 8
        z11 = (basic_weight+4*translation_bit) % 8
        terms = [Fraction(level*degree,2), Fraction(level*z11,8), -Fraction(level*z00,8)]
        return {"signed_sheet_turns_mod_one": [str(x % 1) for x in terms],
                "total_turns_mod_one":str(sum(terms) % 1)}
    # On this probe det Ew=f and h'=f+2u+d. det Ec=3d=d.
    lines = {"weak_determinant":(1,0,0), "external_determinant":(1,2,1),
             "external_minus_color_determinant":(1,2,0)}
    sector_results = {}
    for label,row in v130["quotient_atlas_comparison"]["sectors"].items():
        level = -row["sum_Q_levels"]
        sector_results[label] = {name:evaluate(*pars,level)["total_turns_mod_one"] for name,pars in lines.items()}
    return {
        "signed_sheet_order": ["origin class-four loop times sphere", "positive z11 lens", "negative z00 lens"],
        "unit_level": {name:evaluate(*pars,1) for name,pars in lines.items()},
        "ambient_character_test": "Spin(11) is connected semisimple and has no nontrivial one-dimensional character. A character of Spin^c(11) is thus a character of its external circle, with even weight to descend through (-1,-1). All are powers of h'. Their mixed exponents on W vanish by linearity. This excludes every packet built only from M times first Chern classes of complete ambient representations with commuting root charge. det Ew uses the Wilson-line reduction.",
        "sectors": sector_results,
        "derivation": "For c1(L)=r f+s u+t d on the primitive smooth family, M on the class-four loop has holonomy 1/2. On the lens sheets its linking with the determinant gives (s+4t)/8 and -s/8. The total is (r+t)/2 turns at unit level. The gauge data give det Ew=f, det Ec=d, h'=f+2u+d. The weak plane is selected by the common +1 eigenspace of the two frozen vector Wilson lines in the positive complex planes.",
        "ordinary_inflow": "On the two lens sheets evaluated as a signed current the tangent terms agree, and the gauge bundles differ only by flat signs. The factors 4 and 24 in b.Y kill the resulting order-two differences of integral differential cup terms. The normal on each sheet contains a trivial sphere two-plane with product connection, so the Euler terms vanish there. The origin contribution was computed separately. This is the ordinary local polarization on the indicated product representatives.",
        "domain": "This computes a mixed marked determinant response on the complete smooth balancing current. It does not identify the intrinsic string coupling or extend the normal root to unmarked orbifold data.",
    }


def build_report():
    p = load_parents()
    src = smooth.build_smooth_source(*(p[n] for n in (113,115,116,119,130)))
    div = thom.build_origin_thom(p[130])
    ws = string.build_string_response(p[83],p[119],p[130])
    lifted = orbifold.build_lifted_orbifold_source(p[116],p[119],p[130])
    fibre = fibre_candidate(p[91], lifted)
    phase = complete_string_phase(p[130],src)
    for label,row in phase["sectors"].items():
        require(row["external_determinant"] == "0" and row["weak_determinant"] ==
                p[130]["quotient_atlas_comparison"]["sectors"][label]["raw_Q_turns"],
                "full source phase comparison failed")
    require(div["smooth_degree_four_PD_d_square"] == [4,0]
            and src["raw_primitive_unit_flux"]["Y"] == [[4,0,0,0],[6,1,0,1]]
            and ws["inherited_charge"] == [2,-1], "smooth source calculations disagree")
    for idx,key in enumerate(("Y1","Y2")):
        # Smooth restriction sets v=0 and leaves Fu,Fd,ud,d².
        require([lifted[key][j] for j in (0,4,5,7)] == src["raw_primitive_unit_flux"]["Y"][idx],
                "the orbifold extension fails to restrict to the ordinary source")
    paths = [Path(m.__file__) for m in (smooth, thom, string, orbifold)] + [Path(__file__)]
    paths += [ROOT/("test_"+f.name) for f in paths]
    report = {
        "version": "V131", "schema": "susy_v131_magnetic_source_and_string_v1",
        "parent_core_sha256": PARENT_CORE, "bound_ancestor_cores": {"V"+str(n):r["core_sha256"] for n,r in p.items()},
        "smooth_magnetic_class": src, "fixed_orbit_divisors": div, "instanton_string_and_phase": ws,
        "lifted_orbifold": lifted, "conditional_fibre_candidate": fibre, "complete_smooth_string_phase":phase,
        "terminal_decision": {
            "full_integral_smooth_source_balanced_by_known_charge": True,
            "inherited_charge_alone_balances_standard_spin_cover_equivariant_source": False,
            "only_fixed_stratum_currents_suffice_at_frozen_horizontal_tag": False,
            "lifted_integral_balance_with_extra_charge_and_bulk_class": True,
            "physical_equivariant_string_and_absolute_anomaly_action_derived": False, "closed_gates": [],
        },
        "gate_ledger": p[130]["gate_ledger"], "artifact_hashes": {f.name:common.file_sha(f) for f in paths},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    return f"""# V131. Which strings can cancel the full lens-space tensor charge?

The V130 current at the origin cancels the torsion charge seen by integration over the torus. It leaves a second contribution tied to the determinant flux through the sphere. On the smooth cover, a signed combination at two fixed sections cancels the entire integral source with the known SO(11) instanton-string charge. At the orbifold fixed points the inherited tensor class has a component that no stack of those strings can cancel. A formal solution on a spin double cover requires extra charge. [V130 calculation and hypotheses](SUSY_V130_LENS_TENSOR_AND_ATLAS_AUDIT.md)

## Full source on the smooth seven-manifold

Use the primitive compensated deck, zero independent horizontal tag and unit sphere flux. Write f for the sphere class, u for the generator of H²(L(8,1);ℤ) of order eight, and d for the order-two Wilson line on both torus translations. The product gauge background has one weak sphere line and three color planes carrying d. The combined deck acts trivially on the five positive vector planes and by the primitive eighth root on the charge-one vacuum line. Thus the latter has class u up to d, and the external determinant has class f+2u+d. Keeping the deck action matters even though it disappears from the fibre integral. [Compensated deck](SUSY_V113_COMPACT_WALL_MONODROMY_AUDIT.md) · [Fixed-point vacuum characters](SUSY_V116_STRATUM_PUSHFORWARD_AND_VORTEX_AUDIT.md)

For the inherited even hyperbolic lattice U, the two integral degree-four source classes are

`Y₁=4fu,     Y₂=6fu+fd+d².`

These follow by substituting the five roots (f,0,d,d,d) and vacuum class k into ℓ=−c₂(E)−2c₁(E)k−2k², then Yᵢ=λ−bᵢℓ+τᵢh′² with b=(2,−1), τ=(−60,−18). Here λ=0 because the spin normal contributes 2u² pulled back from a three-manifold. The tensor source uses the integral half-class before evaluating torsion. [Frozen tensor factorization](SUSY_V119_RETUNE_AND_RESPONSE_COMPATIBILITY_AUDIT.md)

Let E₀ and E₁ be the Thom classes of the origin and opposite quarter-turn fixed sections. E₂ denotes the single orbit consisting of the two order-two points, with degree two on the torus. The quarter-turn normal has class N. Fibre degrees and restrictions at the two sections give N=E₀+E₁−E₂ and d=2E₁−E₂. The sections are disjoint and Eᵢ²=N Eᵢ. On the lifted family N=2u these formulas imply d²=4u E₀. Independently, on the five-dimensional lens-torus factor, the Poincaré dual of d² has deck component four and translation component zero. The latter follows from the spin Wu formula applied to the fifth power of the mod-two translation character.

In the convention Y+bW=0, one complete signed current is

`W=4u E₀+f(E₁−E₀).`

Indeed W=Y₂ and 2W=−Y₁. Both tensor equations hold before fibre integration. The result uses only the charge b=(2,−1), realized in the local SO(11) three-vector instanton-string subsector. At odd sphere flux the fd term cannot come from any ordinary integral current on the coarse quotient. The coarse sphere's point class pulls back to 4E₀, whereas d is an independent order-two class. [V83 instanton-string construction](SUSY_V83_CYCLIC_PARENT_WCS_INSTANTON_STRING_AUDIT.md) · [Del Zotto and Lockhart](https://arxiv.org/abs/1804.09694)

## What changes at the orbifold stabilizers

To test an equivariant extension, pull the vertical C4 rotation back to C8, where the geometric spin and gauge lifts exist. Keep the frozen ordinary Green–Schwarz characteristic on this pullback. Write v for the vertical generator, w=u+v for the half-normal root and N=2w. The five plane classes acquire 2v, and the vacuum line acquires 3v. The same integral polynomial now gives

`Y₁ = 4fu+4fv+4uv+6v²,     Y₂ = 6fu+2fv+4uv+4v²+fd+d².`

Two restrictions test different requirements.

1. **At a fixed point**, χ(p,q)=p+2q kills the entire instanton-string charge direction. Yet χ(Y)=3λ−96h′²=6w². At a quarter-turn fixed point with the horizontal background restricted to a point, this is 6v² in H⁴(BC8;ℤ)=ℤ/8. At an order-two point it is 2v² in ℤ/4. Both are nonzero. Moreover H⁴(BC4) pulls back to multiples of 4v² on BC8. An ordinary unlifted stabilizer counterterm cannot supply the required 2v². A change to the equivariant tensor prescription would itself require a derivation.
2. **Away from the fixed points**, choose any regular point of the torus and a horizontal deck accompanied by the inverse vertical rotation. The point is fixed by this combined action, so it defines a test copy of S² × L(8,1) disjoint from all the fixed strata. There v=−u, d=0 and the integral source restricts to (0,4fu). The Künneth formula gives fu order eight. Every current supported only on fixed strata vanishes on this copy. For an additional horizontal tag of weight a the second component is 4(1+a)fu. This particular bulk obstruction disappears for odd a, including the countertwisted V130 test.

These obstructions apply to the stated inherited characteristic and spin-cover pullback. A genuine microscopic orbifold theory also needs its regulator, source couplings and a prescription for descent. [Green–Schwarz terms on topologically nontrivial backgrounds](https://arxiv.org/abs/1808.01334)

## An integral solution on the spin cover

For the frozen horizontal tag, take b=(2,−1) and e=(1,0) in U. The currents below give Y+bW_b+eW_e=0 in integral cohomology.

```text
W_b = 4fu + f(E₁−E₀) + (2f+2v)N + 4w E₀
W_e = −3w N
```

The divisor formula for N puts the terms involving N on fixed strata. The bulk term 4fu supplies the regular-point restriction. The equality follows by substituting W_b=Y₂ and 3wN=χ(Y). For horizontal tag a, replace 4fu by 4(1+a)fu and add 2auN to W_b. The same W_e works in all four tag choices.

The extra charge has a candidate interpretation in the conditional V91 geometry. With reversed orientation, −e is the fibre of the Hirzebruch surface F₄ and has positive tension 1/(2t) in its chamber t>1. A curve mS+nF has χ=−n. At a quarter-turn point a supported unit Thom current has Euler factor 2v, so supplying 2v² requires an odd fibre coefficient in at least one contributing charge. The fibre is the simplest such candidate. Its realization as a string of this compact model and its equivariant worldsheet action are open. [V91 lattice and cone assumptions](SUSY_V91_SPINC_QUANTIZATION_TENSOR_CONE_FINITE_TORSION_AUDIT.md)

## String phase and remaining physics

On the V130 origin representative, the sphere times a class-four lens loop, the ordinary tensor inflow polarized along b has linear class −Y₁+2Y₂=λ+4ℓ+24h′². Its phase and the normal Euler self-term both equal +1 for the product connections. The extra reference sign in the two α=1 sectors therefore requires another contribution on this representative. A marked worldsheet model realizes it with two complex fermions of each chirality. Their virtual bundle (Mˡ−1)(L−1) isolates the mixed index l c₁(M)c₁(L), where M is the chosen normal root and L the determinant. Its determinant line supplies gluing on marked spin boundaries. This construction proposes additional worldsheet matter. Its identification with an inherited string, and its descent at unmarked boundaries and junctions, remain open. [String anomaly inflow](https://arxiv.org/abs/1608.05894) · [Dai–Freed determinant lines](https://arxiv.org/abs/hep-th/9405012)

The complete smooth current distinguishes two existing gauge determinants that give the same sign on the origin cycle alone. The additional signed sheets are copies of L(8,1) at z11 and z00. On them d restricts to 4u and 0 respectively. For a determinant class r f+s u+t d, the unit-level mixed exponent on the three sheets sums to r/2+(s+4t)/8−s/8, or (r+t)/2 turns. Coupling to the physical external determinant h′=f+2u+d gives **+1** on the complete current. Coupling to the weak determinant det(Ew)=f gives **−1** at odd level and reproduces the two V130 reference signs. The frozen Wilson lines distinguish the weak plane on this marked family. The ordinary polarized bulk inflow agrees on the two lens sheets and cancels in their signed sum. Possible quadratic interactions between sheets and junction phases remain undetermined.

In fact every one-dimensional character of the connected Spinᶜ(11) gauge group is a power of h′. Spin(11) has no nontrivial character, and the diagonal central quotient requires even external weight. Hence every mixed coupling built only from the root and first Chern classes of complete ambient gauge representations with commuting root charge gives +1 on this cycle. The successful weak-determinant coupling uses the Wilson-line reduction of the gauge group.

G1–G8 remain open. V131 solves the smooth integral magnetic-charge problem on the lens test and rules out a completion using only the known instanton charge for the tested equivariant extension. The remaining physical question is whether the candidate fibre string and its fixed-point couplings can arise from the same six-dimensional action.

Certificate SHA-256 core `{report['core_sha256']}`.
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    report = build_report()
    if args.write:
        OUT_JSON.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n",encoding="utf-8",newline="\n")
        OUT_MD.write_text(render_markdown(report),encoding="utf-8",newline="\n")
    print(json.dumps({"version":report["version"],"core_sha256":report["core_sha256"],
                      "closed_gates":report["terminal_decision"]["closed_gates"]}))


if __name__ == "__main__":
    main()
