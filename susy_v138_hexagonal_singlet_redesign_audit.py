"""Test a flat R twist, retuned singlet projections and an explicit wall spectrum."""

import argparse
import json
from pathlib import Path

import sympy as sp

import susy_v137_hexagonal_geometric_normal_anomaly_audit as previous
import v138_hexagonal_index as index
import v138_hexagonal_wall as wall
from v133_vacuum_alternative import mod_three_degree_four


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V138_HEXAGONAL_SINGLET_REDESIGN_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
PARENT_CORE = "371106d6b74f1d829ea204c0fff5da5fd35e14b921a68ace8c7fc9681e5b3e29"
common = previous.common


def magnetic_source():
    f,n,_ = sp.symbols("f n d")
    # h is the pre-compensation determinant, h' is the physical one.
    # On the marked family t=N=n. The gauge vector has a single plane f.
    determinant = f-2*n
    gauge_class = mod_three_degree_four(2*(f*f-determinant**2))
    bare = [mod_three_degree_four(y.subs(index.lam,2*n*n))
            for y in index.smooth.source(determinant,gauge_class)]
    finite = mod_three_degree_four(4*f*n+n*n)
    # E0+E1+E2 = N+3E2, so multiplication by n kills the extra 3E2.
    defect = mod_three_degree_four(-n*n)
    before = [mod_three_degree_four(y+finite) for y in bare]
    after = [mod_three_degree_four(y+finite+defect) for y in bare]
    if bare != [2*f*n]*2 or before != [n**2]*2 or after != [0,0]:
        raise ValueError("the marked magnetic source is not balanced")
    # An oriented section has normal spin root s0-t. Compare at fixed
    # underlying data with the isotropy character removed, including from
    # the external determinant. The self-intersection is the normal Euler class.
    s0,h,t = sp.symbols("s0 h t")
    base = index.smooth.source(h,index.ell)
    twisted = index.smooth.source(h-2*t,index.ell+2*h*t-2*t**2)
    tangent_change = 2*(s0-t)**2-2*s0**2
    localized = -2*t*(s0-t)
    change = [sp.expand(y-b+tangent_change+4*h*t+t*t+localized)
              for y,b in zip(twisted,base,strict=True)]
    if any(any(coeff % 3 or powers[2] == 0
               for powers,coeff in sp.Poly(expr,s0,h,t,domain=sp.ZZ).terms()) for expr in change):
        raise ValueError("an independent mixed fixed-section class survives")
    return {
        "bare_on_marked_probe":list(map(str,bare)),
        "after_smooth_shift_only":list(map(str,before)),
        "after_localized_shift":list(map(str,after)),
        "additional_ordinary_sheet_multiplicities":[0,0,0],
        "section_change_before_reduction":list(map(str,change)),
        "section_proof":"Let the spin root be s0−t and the actual external determinant be h−2t. Compare to the underlying data s0,h with the isotropy removed. Use compatible split connections at the fixed stratum. Self-intersection restricts the local correction to −2t(s0−t). The normal tangent contribution changes by 2(s0−t)²−2s0². Each monomial in the summed change is divisible by 3t, hence zero as a differential character. This holds for arbitrary s0 and h on the marked stratum. Underlying smooth charges can still be present.",
        "proposal":"Add the same integral class 4ht+t²−sum_i i_!(i* t) to both sources. The line t is the flat compensator and i includes a fixed stratum. The new terms are localized magnetic couplings to an order-three line. They are separate inputs to the effective action. Their curvature vanishes and they have support at the fixed strata in integral cohomology.",
        "calculation":"By the equivariant projection formula i_!(i* t)=t E_i. For the three V133 sections N=E0+E1−2E2. On the marked family t=N, so t sum E_i=t². Thus the net correction is 4ft, which cancels 2ft modulo three for every sphere flux, including zero. The original signed V134 sheet current is removed. On the free complement the divisor line of each section is topologically trivial and its product with flat t vanishes. This construction uses the torus with three individually marked sections. It does not specify the absolute tensor partition function or a worldsheet realization.",
    }


def connected_wall_check():
    # Spin AHSS at total degree five. u is h mod 2, v is s mod 2.
    # H4=(u²,uv,v²,w4), H6=(u³,u²v,uv²,v³,u*w4,v*w4,w6).
    outgoing = sp.Matrix([[1,0,0,0],[0,0,1,0]])
    incoming = sp.Matrix([[0,0,0,0,0,0,0],[0,1,1,0,0,0,0],
                          [0,0,0,0,0,0,0],[0,0,0,0,1,0,1]])
    if outgoing*incoming != sp.zeros(2,7) or incoming.rank()+outgoing.rank() != 4:
        raise ValueError("the connected wall bordism calculation changed")
    return {
        "Omega5_spin_BSpinc11_times_BU1":0,
        "outgoing_d2":[list(map(int,row)) for row in outgoing.tolist()],
        "incoming_d2":[list(map(int,row)) for row in incoming.tolist()],
        "proof":"For ordinary spin walls with a separate normal spin line, append its mod-two class v to V136's cohomology with u=h mod two. H4 has basis u²,uv,v²,w4. The two outgoing rows are dual to Sq²u=u² and Sq²v=v². The incoming differential is dual to Sq²(uv)=u²v+uv² and Sq²w4=u*w4+w6. Integral H6 reduces onto mod-two H6 since H5 vanishes. These exhaust the only total-degree-five term. The reduced Higgs-site fermions are either the V134 families with zero normal fermion weight or matched dual pairs. This tests ordinary connected wall data. A possible anomaly depending on the independent C3 marking or the full equivariant neighborhood is outside this bordism calculation.",
    }


def closed_quotient_check(wall_data, bordism):
    if wall_data["sum_at_each_of_three_sites"] != "0" or bordism["Omega5_spin_BSpinc11_times_BU1"]:
        raise ValueError("the local index or fixed-data bordism precondition failed")
    return {
        "domain":"Closed spin eight-dimensional global C3 quotients with only the marked codimension-two fixed components of this type. Require equivariant extensions of the indicated fermion bundles and chiral decompositions, a flat R doublet split into conjugate characters, and compatible spin normal lines. Use the stable gravitino twist T8_C−3. The opposite tensor signatures cancel in pairs.",
        "argument":"The index of the invariant Dirac virtual representation is integral. Its identity term is one third of the integrated bulk polynomial on the cover. Each nonidentity contribution summed over the two rotations is the fixed six-form integrated on an ordinary closed fixed component. At a component the stable gravitino tangent twist has the same rank-three tangential part as in the local computation. The fixed form is minus the index density of the displayed full-group wall packet there, with integer period. The reduced Higgs block adds zero polynomial. Subtracting these integer periods proves that the bulk identity term has integral period on these closed quotient tests. The V132 polynomial identifies it with the de Rham tensor product in this normalization. Flat torsion terms are invisible to this argument.",
        "seven_cycle_domain":"Take a closed spin seven-manifold with a smooth C3 action, free outside oriented codimension-two fixed components. Require a separate spin normal line on each component. At every fixed component the spin root has character −1 after choosing the rotation orientation, and the gauge isotropy is the fixed central lift. Use only the finite compensator associated to this group action. This domain excludes an extra independent flat C3 bundle on a fixed component. The added wall packet has trivial total stabilizer action. The reduced Higgs block can be factored out of the anomaly comparison by the dual-pair cancellation and the V133 ordinary family result.",
        "excision":"Each spin fixed five-manifold with its underlying gauge bundle and normal spin line bounds a spin six-manifold with these data by the degree-five calculation. Over that filling take the disk of the squared normal line with the fibrewise C3 rotation and the odd-order spin lift. Extend the underlying gauge bundle by pullback and restore the prescribed central isotropy. Glue this cap onto the fixed tubular part of a cylinder, smoothing the corners and using compatible connections. The new boundary replaces each fixed tube by a free circle bundle over its cap. This constructs an equivariant eight-dimensional cobordism W with boundary Y minus Y_free. It does not require Y_free to bound.",
        "closed_cycle_response":"Assign the smooth even-U response on Y_free/C3 times exp(2 pi i times the integral of I8 over W divided by three). Here I8 is the cover bulk index polynomial and the sign uses the convention of matching the positive matter phase. For two choices of W, gluing at Y gives a bordism of free ends with only closed fixed components. Equivariant APS on the cover has identity term integral I8/3 and fixed terms with integer periods as above. At free ends the invariant eta is the quotient eta, matched by the smooth V136 result with the V138 finite patch. Thus this exponent is independent of the cap. Applying the same APS formula on W and ordinary APS on the fixed caps cancels their local forms and matches the invariant fermion plus wall phase, modulo integers. This defines a candidate compensating response on these closed cycles, with its inverse used in the path integral.",
        "choice_of_cover":"Use the principal C3 orbibundle of t itself as the smooth cover. In a local chart its total space is (U x C3)/C3 with the stabilizer acting by the primitive t character on the second factor. This action is free, so the total space is a manifold even above a fixed section. Thus horizontal holonomy carried by the same t is included. For the V134 product of deck and geometric rotations, t(a,b)=a+b. Its kernel is the diagonal (a,−a), which acts freely through the deck whenever a is nonzero. At the wall, the rotation-neutralized spin root is s+t and the determinant is h'+2t. The fermion of normal weight r and external weight p uses intrinsic finite weight r+p, so these are exactly its underlying lines. Additional backgrounds depending separately on the old deck label require extra data.",
        "cover_normalization":"Cubing the candidate gives the ordinary smooth response on the total t-cover. At the free end this follows by degree-three integration of the pulled-back differential cup. The finite character pulls back to a trivial flat line. Cubing the intervening exponential removes its denominator, and the smooth cobordism formula then gives the cover response. The localized t E_i terms also pull back to zero. This normalization check alone is insensitive to a possible third root of unity.",
        "limitation":"The construction compares closed phases using the smooth response and bordism. An independent derivation of the local equivariant quadratic refinement from the torsion sources, cutting and gluing on manifolds with corners, and the actual tensor measure require additional work.",
    }


def build_report():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name) != digest:
            raise ValueError("V137 artifact changed: "+name)
    if previous.render_markdown(parent) != previous.OUT_MD.read_text(encoding="utf-8"):
        raise ValueError("V137 document changed")
    if parent["inherited_inflow"]["fractional_difference_turns"] != "2/3":
        raise ValueError("the previous obstruction changed")
    v134 = common.load_bound(ROOT/"SUSY_V134_UNTWISTED_GAUGE_HEXAGONAL_VACUUM_AUDIT.json",
                            previous.SPECTRUM_CORE)
    v136 = common.load_bound(index.smooth.OUT_JSON,previous.PARENT_CORE)
    if v136["smooth_baseline_bordism"]["Omega7_Spin_BSpinc11"] != 0:
        raise ValueError("the smooth baseline changed")
    bulk = v134["bulk_local_index"]
    wall_data = wall.wall_certificate(bulk,v134)
    bordism = connected_wall_check()
    paths = [Path(module.__file__) for module in (index,wall)] + [Path(__file__)]
    paths += [ROOT / ("test_"+p.name) for p in paths]
    report = {
        "version":"V138","schema":"susy_v138_hexagonal_singlet_redesign_v1",
        "parent_core_sha256":PARENT_CORE,
        "bound_ancestor_cores":{"V134":previous.SPECTRUM_CORE,"V136":previous.PARENT_CORE},
        "action_change":"Keep the order-three torus, trivial Spin(11) holonomies, the V134 gauge breaking sector and the vector hyper projectors. Keep the finite inverse-spin R holonomy but use flat R curvature when the normal curvature is varied. Impose supersymmetry in the flat vacuum. At a curved background this is an anomaly probe with an independent geometric normal, not a claim of a covariantly constant supercharge.",
        "projection":"Four neutral hypers have nontrivial internal hyperino characters. Additionally switch two hypers each of external charge magnitude 2 and 4 to opposite characters +1 and −1 in each pair. In V134 superfield conventions their chiral phase pairs are (2,0) and (0,2), with trivial translations. All remaining singlet pairs use (1,1). The eight switched hypers replace V135's eight neutral choices. The six-dimensional continuous charges, multiplet counts and ordinary bulk anomaly polynomial are unchanged.",
        "fixed_index":index.index_certificate(bulk),
        "smooth_compensator":index.smooth_certificate(),
        "tensor_source":magnetic_source(),
        "wall_sector":wall_data,
        "connected_wall_test":bordism,
        "closed_quotient_period":closed_quotient_check(wall_data,bordism),
        "terminal_decision":{
            "V137_frozen_model_rehabilitated":False,
            "redesign_local_six_form_zero":True,
            "redesign_ordinary_smooth_relative_test_passes":True,
            "redesign_marked_integral_source_zero":True,
            "absolute_orbifold_tensor_and_eta_phase_verified":False,
            "rigid_vacuum_isolated":False,
            "closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],
        "artifact_hashes":{p.name:common.file_sha(p) for p in paths},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    return f"""# V138. A hexagonal vacuum with a different singlet projection

V138 cancels the local anomaly polynomial at all three fixed points in a redesigned effective theory. It keeps the three projected families and one Higgs doublet pair of V134. The cost is a substantially larger wall sector and three new flat directions in the rigid vacuum. The original V137 exclusion still applies to its frozen boundary conditions. [V137 obstruction](SUSY_V137_HEXAGONAL_GEOMETRIC_NORMAL_ANOMALY_AUDIT.md) · [V134 wall action](SUSY_V134_UNTWISTED_GAUGE_HEXAGONAL_VACUUM_AUDIT.md)

## What changes at the fixed points

Keep the discrete R holonomy that preserves a supercharge on the flat torus. Hold its connection flat when varying the geometric normal connection. This changes the gauge coefficients by integers and leaves the V137 fractional obstruction in place. The decisive change is to switch two opposite-character pairs of existing singlet hypermultiplets of charge magnitudes 2 and 4. Pairing gives no new pure gauge anomaly. Their squared determinant charges add 5/3 to the coefficient of s h². Four neutral hypers, together with these four charged hypers, give eight nontrivial singlet characters.

Write s for the normal spin root, h for the determinant curvature at the site, ℓ for the integral Spinᶜ gauge class and λ for half the tangent Pontryagin class. Including the gravitino with its ghost subtraction, the tensorino, gauginos and hyperinos, the bulk fixed-point contribution at each site is

`s [−2ℓ − 173h² + (61/12)λ + (443/6)s²].`

The opposite-chirality tensor pair has the same geometric twist and cancels in this local polynomial. The calculation treats the curved normal as an anomaly probe. Supersymmetry is imposed in the flat vacuum. [Fixed-point anomalies](https://arxiv.org/abs/hep-th/0612212) · [Equivariant index and anomaly inflow](https://arxiv.org/abs/2608.23326)

## An explicit wall spectrum

The left-handed wall fermions contribute the exact negative of this polynomial. At each site add one external-neutral 11 of normal weight 1, three fields X₊, X₋, Z of fermion weights 1, −3, 1, and the singlets listed below. The determinant charge q is half the external charge. A pair has charges +q and −q and a common normal weight.

- One pair at q=1 has weight −9. Seven more pairs at q=1 have weight 3.
- Two pairs at q=4 have weight 5.
- Three neutral singlets have weights −1, 3 and 5.

The original Higgs wall also needs 48 dual components to cancel the normal anomalies of its orbit, breaking fields and drivers. The three family copies have zero fermion normal weight. On the two V137 spin CP³ probes and a trivial-gauge control, adding the new wall index changes the anomaly numbers from 82, −89 and 84 to zero in each case.

The product constraint Z(X₊X₋−v²) admits a flat solution with both X values nonzero. Powers of these fields permit invariant masses for all 34 spectator components at each site, the 48 dual components at the Higgs site, and the eight retuned bulk zero modes. The calculation assumes the displayed couplings are present and nonzero. The old Higgs bilinear retains rank nine. One complex X rescaling per site remains flat in the rigid analysis. The certificate lists the mass powers and the scope of the ordinary wall bordism check.

## Smooth and localized tensor checks

The new charged twist changes the smooth finite comparison. Scanning 81 tensor choices modulo three gives one solution to the coefficientwise divisibility test. In the V136 notation add 4ht+t² to each smooth source, where h here is the determinant before twisting and t the order-three compensator. On the nonliftable product probe the matter and corrected tensor each give 1/3 turn. The inherited correction alone gives 2/3 turn. [V136 Spinᶜ descent](SUSY_V136_SPINC_COMPENSATOR_DESCENT_AUDIT.md) · [Green–Schwarz quantization](https://arxiv.org/abs/1808.01334)

Applying that correction at the fixed points leaves t² in both magnetic sources on the marked torus. Add the localized class −t Eᵢ to both sources at each site, where Eᵢ is the integral class of the fixed section. This is a new torsion coupling. Its curvature is zero, and it restricts to zero off the sections. On the marked family t=N and E₀+E₁−2E₂=N, so the three terms sum to −t². Both integral sources then vanish, including on the unit-flux probe, with no additional signed sheets. [V133 section identity](SUSY_V133_SQUARE_REPAIR_AND_HEXAGONAL_VACUUM_AUDIT.md)

For a general marked section use spin root s₀−t and physical determinant h−2t. Self-intersection restricts the new localized class to −2t(s₀−t). Combining this with the tangent and gauge changes leaves only multiples of 3t in both sources. This cancels the extra differential charge from the marked twist for arbitrary underlying s₀ and h. The underlying smooth sources still obey their own Bianchi equations. [Normal Euler class and inflow](https://arxiv.org/abs/hep-th/9710206)

## A closed-cycle phase check

On closed spin eight-dimensional global quotients with the specified fixed components and bundle extensions, the invariant Dirac index is integral. The nonidentity contribution is the negative of an ordinary wall index on each closed fixed component. Subtracting those integers leaves an integer period for the bulk curvature term divided by three.

There is also a restricted seven-dimensional construction. Require separate spin normal lines, the specified central gauge isotropy and no extra independent finite bundle on the fixed components. The ordinary spin bordism group in degree five for Spinᶜ(11) × U(1) vanishes. Cap each fixed five-manifold with its underlying gauge and normal data. Replacing its tubular neighborhood by the normal circle bundle over that cap produces a free boundary. Transporting the smooth response from the free boundary using the bulk index integral divided by three gives a candidate phase. Equivariant APS and the integer wall periods give independence of the choice of caps on this domain. The certificate records the assumptions and the comparison argument. [Equivariant APS](https://academic.oup.com/imrn/article/2023/4/3138/6454154) · [Spin bordism and global anomalies](https://arxiv.org/abs/1910.11277)

The cover can be taken to be the principal order-three bundle of t itself. The primitive character acts freely on its three sheets over the local uniformizing chart. This includes the V134 horizontal and vertical twists when the action uses their sum. Cubing the candidate phase recovers the ordinary smooth response on this cover. An additional independent finite label would require a separate check.

## Decision

**Keep V138 as a conditional effective-theory candidate. G1–G8 remain open.** A local tensor action must reproduce the candidate closed-cycle phase, including torsion, and extend to the required finite holonomies. Stabilizing the three new directions, solving the compact equations with gravity, and determining the massive spectrum also remain open.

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
