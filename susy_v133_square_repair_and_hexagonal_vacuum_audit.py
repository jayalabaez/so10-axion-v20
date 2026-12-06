"""Compare magnetic repairs of the inherited square vacuum with a hexagonal compactification."""

import argparse
import json
from pathlib import Path

import susy_v132_bulk_sign_and_fibre_viability_audit as previous
import v133_central_source as central
import v133_c3_local_anomaly as local
import v133_chiral_family as family
import v133_finite_lift as lift
import v133_vacuum_alternative as alternative
import v133_vacuum_equations as vacuum


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V133_SQUARE_REPAIR_AND_HEXAGONAL_VACUUM_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
common = previous.common
PARENTS = {
    83: ("CYCLIC_PARENT_WCS_INSTANTON_STRING", "a2133df04b79a28d87dc9248aa5fac52c9392137e21ce1099034a6cba2048456"),
    90: ("EXTERNAL_C8_QUOTIENT_DAIFREED_REES_EQUIVARIANCE", "ec095daa641345934d285a56a1916bf701352ee5cb113018296487ade36b966f"),
    112: ("DIAGONAL_WALL_MASS_COVARIANCE", "95f57c1874913de5b82e144f1211ff827ec8e4d3ca867e523f876c2e7d174ff6"),
    113: ("COMPACT_WALL_MONODROMY", "b3763f3e8430243d707649a3d34e97b700f7111fac1dc6095c7a812de80023d7"),
    116: ("STRATUM_PUSHFORWARD_AND_VORTEX", "ccd590e0072b2cd9822306f14803bed6bfd047e4ecabdcab3d458fa0fed05a68"),
    130: ("LENS_TENSOR_AND_ATLAS", "6955b3c2e54d9123b4fb6ba56c02f44362fbe838d6ad2ee2435378e82c738add"),
    132: ("BULK_SIGN_AND_FIBRE_VIABILITY", "ead8d4d9dcee830187bd51a14e50ae66663386224705409d1bdeaf1777e03282"),
}


def build_report():
    parents = {
        n: common.load_bound(ROOT / f"SUSY_V{n}_{name}_AUDIT.json", digest)
        for n, (name,digest) in PARENTS.items()
    }
    parent = parents[132]
    for name,digest in parent["artifact_hashes"].items():
        previous.require(common.file_sha(ROOT / name) == digest, "V132 artifact mismatch: " + name)
    previous.require(previous.render_markdown(parent) == previous.OUT_MD.read_text(encoding="utf-8"),
                     "V132 document has changed")
    square = vacuum.build_vacuum_equations(*(parents[n] for n in (90,112,116,130,132)))
    r_coupling = central.build_central_source(*(parents[n] for n in (83,112,113,132)))
    c3 = alternative.build_vacuum_alternative(parent)
    paths = [Path(module.__file__) for module in (central,lift,alternative,vacuum,local,family)] + [Path(__file__)]
    paths += [ROOT / ("test_" + path.name) for path in paths]
    report = {
        "version":"V133","schema":"susy_v133_square_repair_and_hexagonal_vacuum_v1",
        "parent_core_sha256":parent["core_sha256"],
        "bound_ancestor_cores":{f"V{n}":p["core_sha256"] for n,p in parents.items()},
        "square_vacuum":square,"square_R_coupling":r_coupling,
        "square_finite_extension":lift.build_finite_lift(parent),"hexagonal_vacuum":c3,
        "hexagonal_wall_family":family.build_chiral_family(c3),
        "hexagonal_local_anomaly":local.build_local_anomaly(c3),
        "terminal_decision":{
            "square_VEV_only_repair_in_driver_family":False,
            "locked_R_coupling_cancels_tested_integral_charge":True,
            "square_unrestricted_quantum_completion":False,
            "C3_rigid_gauge_Higgs_solution":True,
            "C3_integral_Bianchi_on_marked_probe":True,
            "C3_bulk_local_fermion_anomaly_canceled_by_wall_matter_alone":False,
            "complete_quantum_vacuum":False,"closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],
        "artifact_hashes":{p.name:common.file_sha(p) for p in paths},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    return f"""# V133. Can the square vacuum be repaired? What changes on a hexagonal torus?

The square model's fixed-point magnetic charge survives every mass-preserving vacuum of its written rigid singlet sector. A hexagonal torus with an order-three rotation provides a different classical solution. On that compactification the fixed-point charge vanishes, and an explicit choice of gauge holonomies and wall potential gives a supersymmetric gauge–Higgs vacuum with one light Higgs doublet pair. The new geometry, boundary conditions and wall action are model inputs. [V132 source and sign conventions](SUSY_V132_BULK_SIGN_AND_FIBRE_VIABILITY_AUDIT.md)

## What can be repaired on the square

With nonzero driver parameters, the original F and D equations give one orbit modulo gauge in the eight-chiral singlet truncation. The real scalar Hessian has rank 14 out of 16. Its two null directions are gauge rotations. Of the eight zero/nonzero parameter patterns, only two preserve both required Abelian breakings and the stated mass ranks. At an undeformed quarter-turn site the transverse class is still 6 modulo 8 in both. Ordinary geometric sources pull back from order four and contribute only 0 or 4 in this test. This excludes a repair by adjusting these condensates. The Higgs vacuum does remove one separate electric ambiguity. A nowhere-vanishing charge-two section trivializes its square line, which kills the mixed flat-normal phase on the liftable marked vacuum. [Original driver and spectrum](SUSY_V112_DIAGONAL_WALL_MASS_COVARIANCE_AUDIT.md)

One possible change of action couples the existing R-symmetry connection to the tensor source through the new coefficient (6,0) multiplying its second Chern class. Locking the R twist to the inverse normal half-angle sends that class to −w². It cancels the full integral transverse source on the tested lens family. The corresponding effective combined-spin characteristic exists on the order-four quotient. The ordinary differential period at the primitive lens section changes from 1/8 to 3/8 turn. Promoting the same term to an independent, continuously gauged SU(2) R symmetry fails with the frozen fields and lattice. Spin(11) anomaly matching requires an odd first coefficient, while the fixed-point cancellation requires an even one. A microscopic or quantum derivation of the locked coupling remains open. [Six-dimensional Green–Schwarz terms](https://arxiv.org/abs/1808.01334)

A different construction changes which backgrounds the theory admits. If a generator of the original spin double C8 lifts to order 8k, the class pulls back to 6k² modulo 8k. Even allowing every ordinary geometric class from C4, balance is possible exactly when four divides k. C32 attains the minimum. Keeping a separate central involution projecting to the old half-turn on the spin lift requires at least 64 elements. C32 × C2 attains that bound. The extended lens family then needs only the known mixed string current. The tautological original C8 background has no lift to either construction. A quantum theory for the extra finite group would be additional input. [Symmetry extension method](https://arxiv.org/abs/1905.05391)

## A different vacuum on the hexagonal torus

The possible nonidentity orientation-preserving linear rotations of a flat two-torus have orders 2, 3, 4 and 6. An affine displacement cannot remove their fixed points because 1−R maps the torus onto itself. The order-three rotation alone has zero pure transverse charge among these alternatives. Its quotient has three fixed points. This classification assumes a flat two-torus and the inherited tensor source. [An earlier order-three supersymmetric compactification with different field content](https://arxiv.org/abs/hep-ph/0201086)

Keeping U(2) × U(3) directly as the connected centralizer of commuting gauge holonomies gives 48 allowed weak/color character assignments. Every assignment has unwanted charged adjoint chirals. Every assignment also retains a nonzero pure second tensor source at two or more sites, after varying the external twist. Allowing SO(5) before Higgs breaking gives a solution. Keep the two weak planes untwisted, rotate the three color planes together, and turn on the order-three color translation. With the determinant twist specified in the certificate, the residual gauge algebra from the bulk is so(5) ⊕ u(3) ⊕ u(1), with no massless chiral adjoint from the bulk gauge multiplet.

At zero probe flux both integral tensor sources vanish at all three sites. On the marked unit-flux test, both sources equal 2fN, with f the sphere flux and N the order-three normal class. The known lattice charge b=(2,−1) balances them with signed integer multiplicities (2,2,−4) on the three ordinary sections. This checks the integral Bianchi equations. The test flux is a background probe distinct from the zero-flux vacuum.

Add one neutral wall adjoint H at a site whose local gauge algebra contains an SO(5) factor. Its quartic superpotential admits H=v diag(J,J,0), where J is the generator of rotations of a two-plane. Both F and D vanish. Six generators are broken and the four transverse adjoint chirals acquire mass. The two surviving vector hypers supply a pair of fives of opposite external charge. The wall bilinear involving H−iv has rank three on each five, leaving precisely a conjugate pair of weak Higgs doublets in the rigid zero-mode truncation.

An explicit additional wall block obtains one Standard Model family and one neutral singlet per copy. Its own connected gauge anomalies vanish. The colored bulk projection nevertheless gives fixed-point SU(3)³ indices (−2,+2,0) and mixed charge moments (−16,+16,0) in the doubled-circle normalization in the certificate. Every honest onsite matter representation contributes a multiple of three to that mixed moment. The two enhanced sites therefore require inflow or different bulk gauge holonomies even after adding the anomaly-free wall families. [Six-dimensional fixed-point index](https://arxiv.org/abs/hep-th/0612212)

## Status

The full compact theory still needs a site-by-site anomaly and inflow solution for its complete spectrum, a differential tensor action, and control of the compact equations and massive tower. G1 through G8 remain open. The certificate records separate assumptions for each candidate action.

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
