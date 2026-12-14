"""Test the V140 charge-b string, bulk supertrace and a rigid wall redesign."""

import argparse
import json
from pathlib import Path

import susy_v140_dynamical_tensor_quantization_audit as previous
import v141_fibre_trial as fibre
import v141_instanton_worldsheet as sheet
import v141_vacuum as vacuum


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V141_DYNAMICAL_STRING_AND_VACUUM_AUDIT"
OUT_JSON = ROOT / (STEM+".json")
OUT_MD = ROOT / (STEM+".md")
PARENT_CORE = "8d435b605a183edc39fa7aa1b072d13c712a6936aee9bd9d66af7673abc1e760"
FIBRE_CORE = "ead8d4d9dcee830187bd51a14e50ae66663386224705409d1bdeaf1777e03282"
common = previous.common


def load_inputs():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    branch = common.load_bound(previous.previous.OUT_JSON,parent["parent_core_sha256"])
    walls = previous.previous.load_parent()
    v134 = common.load_bound(ROOT/"SUSY_V134_UNTWISTED_GAUGE_HEXAGONAL_VACUUM_AUDIT.json",
                             walls["bound_ancestor_cores"]["V134"])
    cone = common.load_bound(ROOT/"SUSY_V91_SPINC_QUANTIZATION_TENSOR_CONE_FINITE_TORSION_AUDIT.json",
                            parent["tensor_cone_core_sha256"])
    for module,data in ((previous,parent),(previous.previous,branch)):
        for name,digest in data["artifact_hashes"].items():
            if common.file_sha(ROOT/name) != digest:
                raise ValueError("an inherited artifact changed: "+name)
        if module.render_markdown(data) != module.OUT_MD.read_text(encoding="utf-8"):
            raise ValueError("an inherited document changed")
    if (walls["core_sha256"] != branch["parent_core_sha256"]
            or not parent["terminal_decision"]["free_tensor_pair_quantized_on_marked_product"]
            or parent["terminal_decision"]["rigid_flat_directions"] != 3
            or walls["wall_sector"]["wall_masses"]["extra_rigid_flat_chiral_directions_on_three_sites"] != 3
            or v134["wall_higgs"]["wall_bilinear_rank_out_of_11"] != 9):
        raise ValueError("the compact vacuum hypotheses changed")
    return parent,branch,walls,v134,cone


def build_report():
    parent,branch,walls,v134,cone = load_inputs()
    v132 = common.load_bound(ROOT/"SUSY_V132_BULK_SIGN_AND_FIBRE_VIABILITY_AUDIT.json",FIBRE_CORE)
    bulk = v134["bulk_local_index"]
    charges = [q//2 for q in bulk["vector_hyper_charge_magnitudes"]]
    twists = [m-1 for m,_ in bulk["total_chiral_rotation_phases_of_vector_hypers"]]
    if charges != [3,2,3] or twists != [-1,0,1]:
        raise ValueError("the Spin(11) flavor embedding changed")
    unused = bulk["singlet_hyper_counts"][0]-walls["fixed_index"]["neutral_hypers_with_nontrivial_character"]
    active = 22+walls["wall_sector"]["wall_masses"]["retuned_bulk_zero_mode_components"]
    paths = [Path(module.__file__) for module in (sheet,vacuum,fibre)]+[Path(__file__)]
    paths += [ROOT/("test_"+path.name) for path in paths]
    report = {
        "version":"V141","schema":"susy_v141_dynamical_string_and_vacuum_v1",
        "parent_core_sha256":PARENT_CORE,
        "bound_ancestor_cores":{a["version"]:a["core_sha256"] for a in (branch,walls,v134,v132)},
        "flavor":{"determinant_powers":charges,"net_compensator_weights":twists},
        "ADHM":sheet.one_instanton(),
        "index":sheet.inflow_certificate(branch["branched_descent"]["coarse_sources"],charges,twists,
                                          parent["torsion_gauss"]["allowed_twist_current_pairs"]),
        "relative_lens":sheet.lens_certificate(charges,twists),
        "wrapping":sheet.wrapped_certificate(charges,twists),
        "fibre_trial":fibre.fibre_trial(v132["bulk_and_fibre"],branch["branched_descent"]["coarse_sources"]),
        "bulk_supertrace":vacuum.bulk_supertrace(*cone["quantized_scout"]["H_V_T"],active),
        "angle_rank":vacuum.charge_rank(parent["compact_scalars"]["charge_rows_phi1_phi2"]),
        "proposed_wall_action":vacuum.wall_certificate(walls["wall_sector"]["per_site_representations"],unused),
        "terminal_decision":{
            "smooth_ADHM_candidate_and_free_region_inflow_match":True,
            "physical_string_and_tensor_quantum_theory_complete":False,
            "wrapped_string_superpotential_derived":False,
            "standalone_internal_fibre_orbifold_passes":False,
            "baseline_rigid_rescalings":3,"proposed_rigid_rescalings":0,
            "full_vacuum_stabilized":False,"closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],"artifact_hashes":{p.name:common.file_sha(p) for p in paths},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    wall = report["proposed_wall_action"]
    trial = report["fibre_trial"]
    kernel = wall["kernel"]
    wrapped = report["wrapping"]
    lens = report["relative_lens"]["stack_det_and_relative_turns"][0][-1]
    return f"""# V141. Instanton strings and the vacuum of the hexagonal model

**The charge-b string has a local dynamical candidate. The full vacuum remains unstabilized.** The smooth string passes the anomaly tests below. Wrapping this charge leaves an axion direction untouched. A separate change to the wall superpotential lifts the three V138 rescalings in a regulated rigid model. The change uses previously present fields. None of these calculations establishes a compact quantum gravity vacuum.

## A dynamical string with both tensor couplings

Use the [V140 polarization](SUSY_V140_DYNAMICAL_TENSOR_QUANTIZATION_AUDIT.md) and b=(2,−1) from the [corrected V132 branch](SUSY_V132_BULK_SIGN_AND_FIBRE_VIABILITY_AUDIT.md). The smooth instanton string uses the known (0,4) Sp(k) gauge theory for k Spin(11) instantons with three vector hypers. We specialize it to the current charges, orbifold projection and source sign. [Del Zotto and Lockhart, Fig. 19 and App. D](https://arxiv.org/abs/1804.09694) · [Shimizu and Tachikawa, §2](https://arxiv.org/abs/1608.05894)

| Multiplet | Sp(k) representation | Other action |
| --- | --- | --- |
| Vector | symmetric | left fermions in the normal R and six-dimensional I doublets |
| Hyper | antisymmetric including the singlet | right fermions in the normal L and I doublets |
| Half hyper | fundamental times 11 | right fermions in the I doublet |
| Three complex left Fermi fields | fundamental | determinant powers (3,2,3), net finite weights (−1,0,1) |

{report["ADHM"]["action"]}

For one string take the two Q rows to be (1,i,0,0,…) and (0,0,1,i,…). {report["ADHM"]["witness"]}

{report["index"]["action"]} In particular the two order-three tests give j+2k=0 and j−k=0 modulo three, precisely the permitted stack residues of V140. These are charge tests. The original untwisted product needs no string.

## Comparing the fermions with the tensor response

Insert the Thom class J in the [V139 cup](SUSY_V139_BRANCHED_TENSOR_RESPONSE_AUDIT.md). The change in (Z₁+2kJ)(Z₂−kJ) gives k(2Z₂−Z₁) on the sheet and −2k² times the normal Euler class by self-intersection. Let cL,cR,cI denote second Chern classes, with e(N)=cR−cL. Take λΣ=p₁(TΣ)/2, p=p₁(V), and h the underlying determinant. The required sheet polynomial is

    k(λΣ − 2p + 22h² − 4d²) + (2k²−k)cL − (2k²+k)cR.

The signed complex Weyl rank is −12k. In fundamental units the Sp(k) anomaly is 2(2k+2)−2(2k−2)−11+3=0. The fermions give exactly the displayed polynomial with −4k d² replaced by 9k cI + 2k τ², where τ is the order-three compensator. The mixed hτ term vanishes. In the split free region d=−τ and cI=−τ². The difference −3k τ² vanishes as a differential character. This uses a flat finite R twist.

The independent relative Dirac eta calculation on L(3,1) gives **{", ".join(lens)} turns** for one string at twists 0,1,2. This matches −4j²/3 modulo one for each of the three determinant holonomies. The certificate also checks stacks two and three. The area term, charge projection, index and lens comparisons leave global gluing, small instantons and intersections with the walls unresolved.

## What a wrapped string can do

{wrapped["projection"]}

{wrapped["comparison"]}

Even granting a nonzero amplitude, the topological phase for k wrappings is 2πk(−φ₁+2φ₂). Every harmonic preserves the shift (φ₁,φ₂) → (φ₁+2ε,φ₂+ε). With ungauged angles and no additional shift-breaking operators, a full-rank vacuum Hessian is impossible. In tension units the real action is k A(t−1/t). Dependence on that real combination alone also leaves a real flat direction, though prefactors could depend on both A and t.

## Testing a second charge

The conditional V132 fibre charge (−1,0) would couple to −φ₂. The combined angle matrix has determinant one and the real actions A(t−1/t), A/(2t) have Jacobian −A/t. This identifies a possible independent source.

{trial["trial"]}

{trial["comparison"]} [Heterotic modular constraint, eq. 27](https://arxiv.org/abs/1012.3350)

{trial["projection"]} Of 59,049 assignments, {trial["residue_counts_by_surviving_left"]["1"]} have one surviving left component, {trial["residue_counts_by_surviving_left"]["4"]} have four and {trial["residue_counts_by_surviving_left"]["7"]:,} have seven after both tests. Ten would give an odd signed sum of determinant charges.

{trial["scope"]}

## Vacuum energy of the free bulk

{report["bulk_supertrace"]["scope"]} The count is 1,440 bosonic and 1,440 fermionic polarizations per nonzero orbit, with 178 of each at zero internal momentum. The attractive tensor term alone cannot be used as the potential of the supersymmetric vacuum. [Six-dimensional orbifold Casimir calculations](https://arxiv.org/abs/hep-th/0506164)

## A proposed lift of the three wall rescalings

The original [V138 wall action](SUSY_V138_HEXAGONAL_SINGLET_REDESIGN_AUDIT.md) still has its three complex rescalings. The following modification is an explicit trial at fixed geometry and finite wall width. It keeps the field content and the ordinary charges. [Bulk hypermultiplets in four-dimensional superspace](https://arxiv.org/abs/hep-th/0101233)

{wall["local_terms"]}

The local monomials have normal weight two and invariant total rotation phase. With P of weight two, S of weight zero and ∂ of weight −2, each derivative vertex has weight 4−2=2. Define ω=exp(2πi/3), p=1/(1−ω). The three sites are 0, −pL and −2pL modulo the hexagonal lattice.

{wall["integration"]}

{kernel["proof"]} At cutoff {kernel["cutoff"]} the partial imaginary part before 2/π is {kernel["partial_imag_before_2_over_pi"]}, with absolute tail at most {kernel["tail_upper_before_2_over_pi"]}. A separate Fourier evaluation gives Im[L³K(pL)] ≈ {wall["L3_kernel_at_p_imag_Fourier"]}. [Weierstrass lattice sums](https://dlmf.nist.gov/23.2)

{wall["regulator"]}

The resulting rigid superpotential in each cyclic summand is

    Zᵢ(Pᵢ Mᵢ−vᵢ²) + mᵢ Pᵢ Sᵢ²/2 + Sᵢ Pᵢ(aᵢ+cᵢ Pᵢ Pⱼ²).

{wall["solution"]}

The normalized holomorphic mass matrix has rank **{wall["normalized_holomorphic_rank"]}/12** and determinant **{wall["normalized_holomorphic_determinant"]}**. At a supersymmetric point the scalar mass matrix with canonical kinetic terms is its Hermitian square. For a dimensionless length L relative to the benchmark, Pᵢ=L and Mᵢ=1/L solve the full wall F-equations at every L. The certificate checks the null tangent including motion of the wall fields.

{wall["limits"]}

## Decision

**G1–G8 remain open.** Keep the smooth instanton dynamics and the proposed wall deformation as conditional results. A decisive next test is to construct an independent charged string in the same compact model, or derive another allowed source of the second angle dependence, and calculate the wall interactions that could saturate the wrapped fermion modes. Radius and tensor stabilization require the resulting potential and a coupled gravitational solution.

Certificate SHA-256 core `{report["core_sha256"]}`.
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
