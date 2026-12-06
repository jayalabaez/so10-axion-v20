"""Replace colored orbifold holonomies by a supersymmetric wall reduction."""

import argparse
import json
from fractions import Fraction
from itertools import combinations
from math import gcd
from pathlib import Path

import sympy as sp

import susy_v133_square_repair_and_hexagonal_vacuum_audit as previous
from v133_c3_local_anomaly import fixed_point_index
from v133_vacuum_alternative import mod_three_degree_four


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V134_UNTWISTED_GAUGE_HEXAGONAL_VACUUM_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
PARENT_CORE = "f875fcff2192dd232601503e59d54f7c08896bcc539f31315ee05adbb31ac17c"
common = previous.common


def magnetic_balance():
    f,n,_ = sp.symbols("f n d")
    h = f+n
    # Work modulo three only after accounting for f²=0. The gauge plane f
    # is the optional probe. In the flat physical vacuum it is trivial.
    lam = 2*n*n
    ell = mod_three_degree_four(2*(-h*h))
    sources = [mod_three_degree_four(lam+2*ell-58*h*h),
               mod_three_degree_four(lam-ell-19*h*h)]
    current = 2*f*n
    if [mod_three_degree_four(v+b*current) for v,b in zip(sources,(2,-1),strict=True)] != [0,0]:
        raise ValueError("the two integral tensor equations do not close")
    return {
        "sources":[str(source) for source in sources],"current":str(current),
        "pure_site_sources_at_zero_flux":[[0,0]]*3,
        "proof":"Take Spin(11) holonomies trivial, with determinant h'=N, N the flat order-three normal. On the unit-flux sphere probe turn on f in one weak gauge plane, and take h'=f+N. Since f²=0, p1(V)=0, lambda=2N² and ell=(p1(V)-h'^2)/2=2fN+N² on the three-primary part. The two tensor sources are 2fN. Use b=(2,-1) and W_b=2fN=2f(E0+E1-2E2) by the V133 geometry. Zero flux needs no integral source in this family.",
    }


def bulk_local_index(charged_vectors,singlet_counts):
    # Total characters include the determinant contribution, so intrinsic
    # flavor phases can be chosen in the diagonal hyper flavor circles.
    m = (0,1,2)
    x = sp.symbols("x0:5")
    p = sp.Symbol("p")
    vector = [0,*x,*[-r for r in x]]
    adjoint = [a+b for a,b in combinations(vector,2)]
    bulk = [(adjoint,0),(adjoint,1)]
    for charge,phase in zip(charged_vectors,m,strict=True):
        bulk += [([r+charge*p for r in vector],phase),
                 ([r-charge*p for r in vector],(-1-phase)%3)]
    for charge,count in zip(range(0,10,2),singlet_counts,strict=True):
        bulk += [([charge*p,-charge*p],1)]*count
    cartan_moments = [sp.expand(sum(fixed_point_index(phase)*sum(w**power for w in rep)
                                    for rep,phase in bulk)) for power in (1,3)]
    if cartan_moments != [0,0]:
        raise ValueError("an ordinary connected bulk gauge anomaly remains at an orbifold site")
    return {
        "vector_hyper_charge_magnitudes":charged_vectors,"singlet_hyper_counts":singlet_counts,
        "total_chiral_rotation_phases_of_vector_hypers":[[phase,(-1-phase)%3] for phase in m],
        "singlet_hyper_phase_pair":[1,1],"same_at_all_fixed_points":True,
        "raw_first_and_third_Cartan_moments_at_each_site":[[0,0]]*3,
        "massless_charged_and_adjoint_fields":"Spin-c(11) vector multiplet, with no chiral adjoint from the gauge multiplet. The vector hypersector gives exactly 11_+6 and 11_-6. The B hyper and charged and neutral singlet hypermultiplets have no constant chiral modes. For each hyper set the phase of its opposite-charge partner to -1-m, so the coupling to the adjoint chiral of intrinsic phase 1 is invariant. Translations including Abelian and flavor translations are trivial. This is a replacement of the original square and colored hexagonal flavor assignments.",
        "proof":"All three sites see the same gauge and external phase. The nonidentity projector weights any left chiral component by (3 delta_(m=0)-1)/9. On the five Spin(11) Cartans and the external circle, the two 11 pairs of equal charge magnitude and opposite zero-mode chirality cancel the odd traces. The phase-one B and singlet pairs cancel within each pair, and each adjoint term is real. The first and third traces determine the ordinary six-form spin Dirac polynomial involving the connected internal gauge fields and four-dimensional tangent curvature. Curvature for normal rotations, the full equivariant eta invariant and differential inflow require separate tests.",
    }


def wall_higgs():
    j = sp.Matrix([[0,-1],[1,0]])
    h = sp.diag(j,j,2*j,2*j,2*j,0)
    entries = list(combinations(range(11),2))
    columns = []
    for i,k in entries:
        variation = sp.zeros(11)
        variation[i,k],variation[k,i] = 1,-1
        derivative = variation*h-h*variation
        columns.append(sp.Matrix([derivative[r,s] for r,s in entries]))
    orbit = sp.Matrix.hstack(*columns)
    doublet = h-sp.I*sp.eye(11)
    vevs = sp.Matrix([[-1,3,3],[0,0,6]])
    driver_hessian = sp.Matrix([[0,0,1],[0,0,1],[1,1,0]])
    ranks = (orbit.rank(), doublet.rank(), vevs.rank(), driver_hessian.rank())
    if ranks != (42,9,2,2) or h*h.H != h.H*h or vevs*sp.Matrix([3,1,0]) != sp.zeros(2,1):
        raise ValueError("wall Higgs compatibility or rank changed")
    return {
        "orbit_dimension":ranks[0],"wall_bilinear_rank_out_of_11":ranks[1],
        "connected_broken_generators":ranks[0]+ranks[2],
        "remaining_connected_gauge_algebra":"su(3)+su(2)+u(1)_Y",
        "six_Y_on_W_k_p":[3,1,0],"driver_block_rank_out_of_6":2*ranks[3],
        "action":"At one fixed point introduce a four-dimensional N=1 chiral sigma field on the complex adjoint orbit of H0=v diag(J,J,2J,2J,2J,0) in so(11,C), with v real and nonzero. Its stabilizer H is the preimage of U(2)xU(3) in Spin-c(11), including the external circle modulo the common center. The complex orbit is the closed semisimple orbit G_C/H_C. Use the canonical ambient norm Tr(H†H) restricted to the orbit. Use the holomorphic coupling Phi_+^T(H-iv I)Phi_- for the 11s of opposite external charge. Add line pairs s± and a± with charges (W,k,p)=±(-1,3,3) and ±(0,0,6), and drivers S(s_+ s_- - u²)+D(a_+ a_- - b²).",
        "equations":"Choose H=H0, equal positive magnitudes within each opposite-charge line pair, nonzero pair products u²,b², and all drivers, 11s and family scalars at zero. The complex orbit has no radial mode by definition. Its moment map [H,H†] vanishes, opposite charged pairs cancel the other moments, and each derivative of the superpotential vanishes. The two product blocks have separate rank two holomorphic Hessians after normalizing the VEVs to one. Their null directions and all 42 adjoint orbit directions lie on broken complex gauge orbits. The residual Abelian generator is 6Y=3W+k and the rank-nine bilinear leaves opposite (2,Y=+/-1/2) doublets. This is the rigid zero-mode calculation.",
        "stabilizer_representations":"The torus conventions are those of V133 Spin(5) x U(3), with H a subgroup after the weak breaking. The V133 s± are the W=∓1 lines of the former spinor pairs and are honest H characters. The same mirror mass terms become H invariants when restricted to these lines. Higher-dimensional Yukawa terms involving the external a lines also restrict and retain the nonzero Clifford element.",
    }


def residual_group(family):
    # Coordinates (a,b,c) on the character lattice of H/[H,H].
    # The corresponding (W,k,p) are (b+2a,3b,b+2c).
    vev_characters = sp.Matrix([[-1,1,1],[0,0,3]])
    minors = [int(vev_characters[:,tuple(cols)].det()) for cols in combinations(range(3),2)]
    components = gcd(*minors)
    light = family["light_chiral_matter_color_weak_sixY_per_family"]
    triality = {3:1,-3:-1,1:0}
    if components != 3 or any((3*(weak-1)+2*triality[color]+y)%6 for color,weak,y in light):
        raise ValueError("the remnant or global hypercharge assignments changed")
    return {
        "connected_group":"(SU(3) x SU(2) x U(1)_(6Y))/Z6",
        "component_group":"C3","full_group_is_direct_product":True,
        "light_remnant_action":"The central representative (A,z)=(omega^-1 I3,omega) acts trivially on each family field because p=k. It also acts trivially on the light Higgs pair with k=0 and p=+/-6 and on the light gauge multiplets. Massive bulk and orbit fields and the finite equivariant anomaly of the compact theory require their own calculation.",
        "proof":"Write H as the quotient of SU2 x U1_W x U3 x U1_p by the generators (-I,-1,-I,1) and (-I,-1,I,-1). On the Abelianization, k is divisible by three and W and p have its parity, giving coordinates (W,k,p)=(b+2a,3b,b+2c). The two Higgs characters have coefficient rows (-1,1,1) and (0,0,3). The gcd of their maximal minors is three. The proposed representative has order three, is central and evaluates nontrivially on the order-three residual character p=2, so the extension splits. The identity component is the image of (g3,g2,e^(i theta)) via A=e^(i theta)g3, w=e^(3i theta), z=1. Its kernel is generated by (omega I3,-I2,e^(i pi/3)).",
    }


def build_report():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    for name,digest in parent["artifact_hashes"].items():
        previous.previous.require(common.file_sha(ROOT / name) == digest, "V133 artifact mismatch: "+name)
    previous.previous.require(previous.render_markdown(parent) == previous.OUT_MD.read_text(encoding="utf-8"),
                              "V133 document has changed")
    old = parent["hexagonal_local_anomaly"]["raw_local_moments"]
    if [row[2] for row in old] != [-16,16,0]:
        raise ValueError("the colored twist comparison changed")
    spectrum = previous.previous.load_parents()[91]["quantized_scout"]
    family = parent["hexagonal_wall_family"]
    report = {
        "version":"V134","schema":"susy_v134_untwisted_gauge_hexagonal_v1",
        "parent_core_sha256":PARENT_CORE,
        "old_colored_projection_raw_moments":old,
        "integral_magnetic_balance":magnetic_balance(),
        "bulk_local_index":bulk_local_index(spectrum["bulk_vector_charge_magnitudes"],
                                           spectrum["singlet_counts_by_q0_q2_q4_q6_q8"]),
        "wall_higgs":wall_higgs(),
        "residual_gauge_group":residual_group(family),
        "chiral_wall_sector":{
            "families":3,
            "light_chiral_matter_color_weak_sixY_per_family":family["light_chiral_matter_color_weak_sixY_per_family"],
            "equivariant_definition":"For each honest H representation U from the restriction of the V133 family, put wall chiral fields in the holomorphic associated bundle G_C x_(H_C) U over the semisimple orbit. The G action on its total space is holomorphic; H-invariant interaction tensors extend equivariantly. This makes the chiral action gauge covariant at a site with full Spin-c(11), without adding a linear full Spin(11) representation. Retain the family mirror couplings and Yukawas described in V133 with the restricted vev lines. For wall zero-mode superfields choose the intrinsic C3 phase inverse to the external gauge phase; it is compatible with each wall interaction by external charge conservation. The orbit field is neutral.",
            "connected_anomaly":"The smooth semisimple field gives a complex H_C reduction and hence a compact H reduction up to homotopy. Matter pulls back the anomaly-free V133 family through H -> (Sp(2) x U(3))/<(-1,-I)>. The line pairs are conjugate and the neutral drivers do not contribute. At the orbit basepoint the tangent representation is (g/h)_C, the complexification of a real H representation with an invariant symmetric bilinear. A gauge-invariant Majorana mass exists for its fermion as a regulator of the connected spin anomaly. These checks apply on smooth wall field configurations with the reduction in place.",
        },
        "terminal_decision":{
            "rigid_supersymmetric_zero_mode_vacuum":True,
            "ordinary_connected_bulk_fixed_point_fermion_polynomial_cancels":True,
            "ordinary_integral_Bianchi_test_passes":True,
            "full_compact_quantum_vacuum_established":False,"closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],
        "artifact_hashes":{name:common.file_sha(ROOT / name) for name in
                           (Path(__file__).name,"test_"+Path(__file__).name)},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    return f"""# V134. A hexagonal vacuum with gauge breaking at the wall

V133's colored gauge twist produced opposite local SU(3) anomalies. A mixed anomaly at each enhanced site was also outside the charge lattice of ordinary wall matter. V134 changes the boundary conditions. Spin(11) has trivial rotation and translation holonomies on the hexagonal torus. A separate wall Higgs field breaks the gauge symmetry. This removes the earlier raw connected gauge anomalies at all three sites while retaining the integral tensor balance. [V133 fixed-point calculation](SUSY_V133_SQUARE_REPAIR_AND_HEXAGONAL_VACUUM_AUDIT.md)

## Bulk and local tests

The order-three normal and external determinant twists are retained. All three fixed points now see the same gauge projection. The vector gauge multiplet has no chiral adjoint zero mode, and the charged vector hypers give an opposite-charge pair of elevens. Their odd Cartan traces cancel at every fixed point. The other vector hyper and the bulk singlet hypers can use conjugate phase-one chirals, which provide no chiral constant modes and give zero odd traces at each site. The calculation uses the nonidentity heat-kernel projector and tests the whole ordinary four-dimensional connected gauge and gauge–tangent anomaly polynomial of the bulk fermions at each site. [Fixed-point index](https://arxiv.org/abs/hep-th/0612212)

With no sphere flux, both integral tensor charges vanish. On the unit-flux marked probe both equal 2fN and are canceled by the existing lattice charge via the three signed section currents. The flux probe fixes the same integral Bianchi equations as V133. It leaves differential phases and the source dynamics open.

## Wall dynamics and spectrum

A new rigid supersymmetric sigma field takes values on the complex orbit of an adjoint matrix with two weak rotation blocks of size v and three color rotation blocks of size 2v. This replaces the earlier SO(5) adjoint Higgs model. The commutator with its Hermitian conjugate vanishes at the chosen vacuum. The orbit breaks 42 gauge generators and has no radial fields by construction. A wall mass bilinear for the opposite-charge elevens has rank nine and leaves one Higgs doublet pair. Two additional oppositely charged line pairs, with fixed products and equal magnitudes, give F- and D-flat breaking to the Standard Model gauge algebra. [Supersymmetric complex-orbit sigma models](https://arxiv.org/abs/hep-th/9903174)

The matter fields live in associated holomorphic bundles over that orbit. This gives a gauge-invariant description of the reduced-group wall fields at a site with the full bulk gauge group before Higgs breaking. Three copies reproduce three chiral Standard Model families with a neutral singlet per family in the zero-mode theory. The connected wall gauge anomaly pulls back from the anomaly-free V133 family block. The residual group is the Standard Model group with its Z6 central quotient times an order-three finite group. The finite generator can be chosen to act trivially on all light fields listed here. This uses a new wall effective action and an exact group orbit as its scalar target.

**G1–G8 remain open.** This replaces the obstructed colored twist at the level of the tested effective action. The finite and normal-rotation anomalies, the absolute differential tensor action, the regulated massive tower, and the compact supersymmetric equations with dynamical gravity remain to be checked.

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
