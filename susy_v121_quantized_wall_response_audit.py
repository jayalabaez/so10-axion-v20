"""Build quantized split wall responses for the V120 spectator reconstruction."""

from __future__ import annotations

import argparse
from itertools import product
import json
from pathlib import Path

import sympy as sp

import susy_v116_stratum_pushforward_and_vortex_audit as strata
import susy_v120_global_cover_and_boundary_audit as previous
import v92_singlet_projector_certificate as projectors
import v121_diagonal_normal_quantization as diagonal
import v121_wall_fermion_packet as fermions
import v121_wall_topological_lifts as lifts


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V121_QUANTIZED_WALL_RESPONSE_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
TEST_PATH = ROOT / "test_susy_v121_quantized_wall_response_audit.py"
PARENT_CORE = "07c02e476e216e8b42bf1f7dbb69a050f4675734b3bf5f6612cb9a5c9c24c427"
common, require = previous.common, previous.require


def load_inputs():
    v120 = common.load_bound(previous.OUT_JSON, PARENT_CORE)
    pins = {
        "generator": Path(previous.__file__),
        "test": previous.TEST_PATH,
        "determinant_reduction": Path(previous.determinant.__file__),
        "empty_orbit_reconstruction": Path(previous.reconstruction.__file__),
        "minimal_product_cover": Path(previous.cover.__file__),
        "higher_extension_tests": Path(previous.higher.__file__),
        "localized_kernel": Path(previous.localized.__file__),
    }
    for name, path in pins.items():
        require(common.file_sha(path) == v120["artifact_hashes"][name + "_sha256"],
                "a pinned V120 method changed: " + path.name)
    _, v118, _, inputs, _, _ = previous.load_inputs()
    wall = previous.reconstruction_wall_checks(v120["empty_orbit_reconstruction"], v118)
    require(wall == v120["reconstructed_wall_checks"]
            and v120["empty_orbit_reconstruction"]["relative_ordinary_smooth_anomaly_phase"] == "1",
            "the V120 relative wall or smooth result changed")
    descent = strata.stratum_descent(inputs)
    require([row["L2_isotropy_exponent_mod8"] for row in descent["strata"].values()] == [0, 4],
            "the V116 two-corner line descent changed")
    return v120, descent


def supported_shared_lift(descent):
    """Realize the shared root field along a strip with endpoints on the two walls."""
    external = [row["L2_isotropy_exponent_mod8"] for row in descent["strata"].values()]
    require((external[0], (external[1]-2*2) % 8) == (0, 0),
            "the endpoint external line has residual isotropy")
    require(all(row["corrected_isotropy_exponent_mod8"] == 0
                for row in descent["strata"].values()),
            "the corrected vacuum lines have residual isotropy")
    A, H, p, k00, k11, beta, C = sp.symbols("A H p k00 k11 beta C")
    endpoint_00 = A*k00+p**3
    endpoint_11 = A*(k11-beta)
    unstuck = sp.expand(H*(endpoint_00+endpoint_11).subs(k11, k00+C+beta))
    require(sp.Poly(unstuck-H*(A*C+p**3), A, H, p, k00, k11, beta, C, modulus=2).is_zero,
            "the two endpoint descent terms do not glue to the target")
    # T^4 test. The character from each wall is the fourth holonomy, so its sign
    # cancels in the common sum and independently averages to zero in two sums.
    holonomies = tuple(product((0, 1), repeat=4))
    single = sum((-1)**(2*ell[3]) for ell in holonomies)//2
    independent = (sum((-1)**ell[3] for ell in holonomies)//2)**2
    require((single, independent) == (8, 0), "the two-wall lift comparison changed")
    return {
        "stratum_bundle_representatives": {
            "z00": ["L00=L2' tensor rho^(-1)", "K00=kappa00"],
            "z11": ["L11=L2' tensor N11^(-2) tensor rho^(-1)", "K11=kappa11 tensor rho^(-1)"],
            "normal_isotropy": "N11 rotates by i, so its inverse square cancels the sign of L2' at z11.",
            "split_identification": "On the marked split family L00=L11=L2 and K11 K00^(-1)=det(E_c).",
        },
        "endpoint_sources": {
            "z00": "Lambda00=A cup r2(c1(K00))+p^3",
            "z11": "Lambda11=A cup r2(c1(K11))",
        },
        "construction": (
            "Choose an interval in the coarse normal surface from z00 to z11 whose interior "
            "avoids the other stratum. On the split wall spacetime M, make a degree-one Z2 root "
            "cochain ell dynamical on the strip S=M x I, with delta ell=H pulled back from M. "
            "Use the endpoint sign (-1)^integral(ell00 Lambda00 + ell11 Lambda11). The coboundary "
            "at each wall is H Lambda_j. Taking their product gives the V120 inverse by the "
            "split line identities. The lift groupoid on S is equivalent to the one on M by "
            "interval homotopy and keeps only one copy of the automorphism weight. This is a "
            "relative finite topological sector on the chosen strip and walls, with no local "
            "propagating fields. On split-family bordisms the cochain coboundary law gives the "
            "relative action and the finite gauge measure composes by groupoid summation."
        ),
        "independent_endpoints_T4": {
            "background": (
                "Set p=0, H=0, c1(E_c)=0, A=t1 and c1(K00)=c1(K11)=t2 t3; choose "
                "E_w with determinant K00^-2 and color trivial. The flat D_R line on "
                "the first circle has zero integral Chern class. Then Lambda00=Lambda11=t1 t2 t3."
            ),
            "one_shared_root_weighted_partition": single,
            "two_independent_roots_weighted_partition": independent,
        },
        "nonsplit_dependencies": (
            "For an extension beyond split, a chosen strip family and a determinant line with "
            "endpoint identifications are additional geometric data. The nonsplit anomaly and "
            "independence of the strip family have not been proved."
        ),
    }


def paired_diagonal_transport(ap):
    """Identify the closed-period condition and transgress on a matched pair."""
    u, r, c, p1, n = sp.symbols("u r c p1 n")
    index = lambda t: t**3/6-t*p1/24
    delta = sp.sympify(ap["z00_delta_in_integral_generators"])
    require(sp.expand(index(u+2*r)-index(u)-2*index(r)-r*u**2-2*r*r*u-r**3) == 0,
            "the change of normal root spin index differs")
    require(sp.expand(index(n*u)-n*index(u)-(n**3-n)*u**3/6) == 0,
            "the normal root scaling formula differs")
    mod_two_root_test = index(2*u).subs(p1, 4*u**2).coeff(u, 3)
    normal_clutch_period = delta.subs({c: 0, p1: 0}).coeff(u, 3)*6
    require(mod_two_root_test == 1 and normal_clutch_period == -sp.Rational(33, 2),
            "the relative normal period witnesses changed")
    quarter_turn = sp.Matrix([[0, -1], [1, 0]])
    real, imag = sp.symbols("real imag")
    commuting_form = real*sp.eye(2)+imag*quarter_turn
    require(sp.expand(commuting_form.det()) == real**2+imag**2
            and (quarter_turn-sp.eye(2)).det() == 2,
            "the marked square-torus fixed sections have changed")
    return {
        "paired_closed_period_mod_one": "(J(u00)-J(u11) - integral(c00^3-c11^3))/2 mod 1",
        "quantized_on_actual_common_bundles": True,
        "paired_transgression": (
            "On a spin five-manifold choose identifications of the two normal-root lines and "
            "the two determinant lines, with a common tangent spin connection. Extend the "
            "two common underlying lines over a spin six-filling, with independent connections "
            "for each endpoint. Such a filling exists because Omega5^Spin(BU(1)^2)=0, "
            "by the spin AHSS and Sq2. Integrate minus the difference of the two AP index "
            "densities. Changing the filling gives zero closed period because the two "
            "sets of classes agree. Equivalently the term is the transgression along an "
            "interpolation of the matched connections."
        ),
        "matching_normal_roots_mod2_alone_does_not_suffice": (
            "u11=u00+2r changes the spin index mod two by integral(r u00^2+r^3). "
            "On spin CP3 take u00=0 and r the hyperplane class. Then J(2r)=1 and "
            "the matched mod-two classes still give a half period."
        ),
        "normal_identification_change": {
            "background": "Y=S1 x S2 x S2, u pulled back as the sum of the two sphere classes and c=0.",
            "clutch": (
                "Change one root identification by unit winding on the circle. The closed "
                "six-dimensional clutch has u equal to the sum of the three oriented surface "
                "generators on T2 x S2 x S2, with integral u^3=6 and p1=0."
            ),
            "period": str(normal_clutch_period),
            "phase": "-1",
        },
        "natural_match_in_marked_torus_families": (
            "For a smooth genus-one cover with fiberwise order-four action and an invariant "
            "vertical metric, the holomorphic one-forms form a line on the base. Evaluation "
            "identifies its pullback with the vertical cotangent line since a nonzero holomorphic "
            "one-form on a genus-one fiber has no zeros. The two geometric normal lines "
            "therefore agree. With the first section as origin, fiberwise Abel integration "
            "identifies the torus cover with the torus of its H1 integral local system. When "
            "A is globally defined the monodromy commutes with its order-four action on H1. "
            "In a square basis the determinant-one commuting integral matrices have the "
            "form a+bA with a^2+b^2=1. On the at-most-four-fold cover killing this monodromy, "
            "the two sections are constant fixed points of A in the product torus, hence "
            "homotopic. Restrictions of a common bulk determinant line then differ by "
            "torsion killed by the degree of that cover, by transfer. The same geometry "
            "makes the normal lines torsion and any normal-root period zero. This suffices "
            "for cancellation of the paired closed periods on these families. Defining "
            "the transgression as a differential action still requires actual transport."
        ),
        "separate_root_sufficient_test": {
            "normal_root_c1_divisibility": 4,
            "determinant_c1_divisibility": 2,
            "proof": (
                "The paired remedy needs no such roots. For one corner, J(nu)=nJ(u)+"
                "(n^3-n) integral(u^3)/6 is even for 4|n, and c^3 is even for even c. "
                "The pure determinant CP3 test forces the degree of that root to be even. "
                "The pure normal (S2)^3 test forces n even and the CP3 test for even n "
                "rules out n=2 mod 4. These tests are on independent product bundles."
            ),
        },
    }


def spatial_parity_twists(v120, ap):
    """Check the replacement-sector polynomial for all flat spatial parity tags."""
    matter = v120["empty_orbit_reconstruction"]["replacement_orbits"]
    contract = projectors.source_contract(projectors.load_parents())
    a, u, v = projectors.effective_matrices("four_orbit", None, None, contract)
    keys = previous.localized.MONOMIALS
    f, x, c, p1 = sp.symbols("f x c p1")
    results = {}
    for rotation, translation in product((0, 1), repeat=2):
        a_old = (-1)**rotation*a
        u_old, v_old = (-1)**translation*u, (-1)**translation*v
        require(projectors.constant_projector(a_old, u_old, v_old).rank() == 0
                and projectors.constant_projector(
                    -sp.I*a_old.inv().T, u_old.inv().T, v_old.inv().T).rank() == 0,
                "a removed parity-decorated orbit acquired a constant mode")
        contributions = {point: dict.fromkeys(keys, 0) for point in ("z00", "z11", "z10", "z01")}
        chiral_modes = []
        for row in matter:
            k = row["L2_exponent"]
            for line in row["lines"]:
                m, p = line["m"], line["sigma_exponent"]
                corner_data = (
                    ("z00", 4, m, rotation),
                    ("z11", 4, (m+2) % 4, rotation ^ translation),
                    ("z10", 2, (m+1) % 2, translation),
                    ("z01", 2, (m+1) % 2, translation),
                )
                for point, order, phase, decorated in corner_data:
                    old = previous.localized.phase_polynomial(2*k, order, phase)
                    new = previous.localized.phase_polynomial(
                        2*k, order, (phase+(order//2)*p*decorated) % order
                    )
                    for term in keys:
                        contributions[point][term] += new[term]-old[term]
                if p*translation and (shifted := (m+2*rotation*p) % 4) in (0, 3):
                    chiral_modes.append(k if shifted == 0 else -k)
        zero_normal = sum((row["f3"]*f**3+row["f_p1T4"]*f*p1 for row in contributions.values()), 0)
        gauge_index = sp.expand(zero_normal.subs(f, c/2))
        chiral_index = sp.expand(sum((diagonal.line_index(k*c, p1) for k in chiral_modes), 0))
        require(gauge_index == chiral_index and chiral_modes == (
            [-2, -3, 3] if rotation*translation else []
        ), "the decorated constant modes disagree with the total gauge polynomial")
        results[f"A{rotation}_T{translation}"] = {
            "isotropy_parity_z00_z11_z10_z01": [
                rotation, rotation ^ translation, translation, translation
            ],
            "increment_at_each_stratum": {
                point: {term: str(value) for term, value in row.items()}
                for point, row in contributions.items()
            },
            "total_on_common_determinant_with_zero_normal_class": str(gauge_index),
            "new_constant_chiral_weights_in_det_line_units": chiral_modes,
        }
    require(results["A1_T0"]["increment_at_each_stratum"] == ap["fixed_stratum_increments"],
            "the uniform diagonal parity test disagrees with the marked calculation")
    return {
        "four_flat_tags": results,
        "space_group": (
            "A parity character of the square space group sends U and V to the same "
            "sign because A conjugates U to V and V to U^-1. Its independent tags "
            "are the rotation A and the common translation. At the four points use "
            "A, UA, UA^2, VA^2, so one decorated order-four corner forces both order-two "
            "corners to be decorated as well."
        ),
        "relative_baseline": (
            "The removed blocks have uniform odd parity and an unrefined local cyclic "
            "spectrum invariant under each allowable constant sign shift. Their "
            "decorated translation and rotation projectors still give zero constant "
            "rank. The V120 replacement lines give the displayed changes relative "
            "to these removed blocks. Only the replacement sector is counted here."
        ),
        "total_closed_periods_on_marked_family": (
            "On a globally marked square torus family as above the normal classes "
            "are rationally zero and restrictions of a common determinant have "
            "equal rational first Chern class. The total closed polynomial period "
            "is zero for three parity choices and equals the index of the genuine "
            "line of weight -2 for simultaneous rotation and translation parity. "
            "The latter choice has three replacement-sector constant chiral weights "
            "(-2,-3,3), with the last two canceling in the continuous index."
        ),
        "scope": (
            "This is a space-group-compatible test of local polynomials and constant "
            "kernels of the changed block sector, assuming such parity bundles are "
            "admitted. It leaves the full refined eta and nonsplit anomaly open."
        ),
    }


def build_report():
    v120, descent = load_inputs()
    topological = lifts.build_wall_topological_lifts(v120)
    wall_fermions = fermions.build_wall_fermion_packet(v120)
    ap = diagonal.build_diagonal_normal_quantization(v120)
    report = {
        "version": "V121",
        "schema": "susy_v121_quantized_wall_response_v1",
        "parent_core_sha256": PARENT_CORE,
        "finite_split_wall_theories": topological,
        "two_stratum_shared_lift": supported_shared_lift(descent),
        "localized_wall_fermions": wall_fermions,
        "conditional_diagonal_AP_quantization": ap,
        "paired_diagonal_transport": paired_diagonal_transport(ap),
        "spatial_parity_twists_of_the_square_cover": spatial_parity_twists(v120, ap),
        "terminal_decision": {
            "original_ordinary_relative_smooth_cancellation_preserved": True,
            "relative_finite_split_wall_cancellation_on_original_background_category": True,
            "finite_split_wall_sector_adds_propagating_fields": False,
            "every_original_split_background_can_have_nonzero_relative_partition": False,
            "localized_Weyl_alternative_keeps_light_spectrum": False,
            "independent_absolute_single_corner_AP_repair_in_stated_category": False,
            "matched_pair_AP_transgression_defined_with_chosen_transport": True,
            "arbitrary_nonsplit_orbifold_anomaly_evaluated": False,
            "same_action_microscopic_parent_accepted": False,
            "closed_gates": [],
        },
        "gate_ledger": {f"G{i}": "OPEN" for i in range(1, 9)},
        "artifact_hashes": {
            "generator_sha256": common.file_sha(Path(__file__)),
            "test_sha256": common.file_sha(TEST_PATH),
            "topological_lifts_sha256": common.file_sha(Path(lifts.__file__)),
            "fermion_packet_sha256": common.file_sha(Path(fermions.__file__)),
            "diagonal_normal_quantization_sha256": common.file_sha(Path(diagonal.__file__)),
            "stratum_descent_sha256": common.file_sha(Path(strata.__file__)),
            "space_group_projectors_sha256": common.file_sha(Path(projectors.__file__)),
        },
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    paragraphs = [
        "# V121 Quantized wall responses for the reconstructed theory",
        "A finite wall sector cancels the inherited split anomaly with the original horizontal gauge group and light particle spectrum. Its partition function is allowed to vanish and is forced to do so on some original backgrounds. The bulk reconstruction and its exact ordinary smooth relative cancellation are retained. An eight-Weyl defect spectrum is a separate cancellation with extra light modes.",
        "## Finite wall theory on the split background",
        "Write `H=r₂c₁(L₂)`, `C=r₂c₁(E_c)`, `A=a mod 2` for the order-four line, and `p` for parity. The split spin-five character is `(−1)^∫HΛ` with `Λ=A C+p³`. On the four-dimensional wall, sum over degree-one mod-two cochains `ell` with `δell=H`, weighted by `(−1)^∫ell Λ` and inverse gauge automorphism count. The coboundary `δ(ell Λ)=HΛ` supplies the inverse character. A dual description sums degree-two cochains `B` with `δB=Λ`, weighted by `(−1)^∫HB` and the two-groupoid measure. Both admit all original bundles as background inputs and require lift data for each contribution. [Spin symmetry extension and finite integration](https://arxiv.org/html/1905.05391#S2.SS4)",
        "The closed partition of either description vanishes unless both `[H]` and `[Λ]` are zero. If both vanish, the weights agree by `δ(ell B)=HB+ell Λ`. Their nonzero magnitudes differ by `2^χ`. Some zeros follow directly from the anomaly line. On S²×S², a constant primitive D_R gauge automorphism with `H` and `C` on distinct spheres gives −1 on its mapping torus. On T⁴, a continuous gauge transformation of one weak determinant summand creates a unit time-circle determinant clutch and also gives −1. Any gauge-natural inverse-anomaly partition vector must be zero on each of those two wall backgrounds. [Determinant-line holonomy](https://arxiv.org/abs/hep-th/9405012)",
        "There are exactly four ordinary central C2 extensions of the split symmetry that kill the spin-five character. Their obstruction classes are `H+τp²+σAp`, with `τ,σ∈F₂`. Square-rooting the determinant uses the first of these. The full H² has six generators. Parity, color and order-four lens probes exclude the other sixty extensions. On lifts of the four surviving classes, all residual terms pair to zero by orientability, the C4 lift of A, and the spin Wu relation.",
        "## Sharing the finite field across the two walls",
        "Keep the two color contributions at their geometric strata. At z00 use `L₀₀=L₂′ρ⁻¹` with `K₀₀=κ₀₀`. At z11 use `L₁₁=L₂′N₁₁⁻²ρ⁻¹` with `K₁₁=κ₁₁ρ⁻¹`. The normal square cancels the charge-two external line's residual sign at z11. On the marked split family the determinant lines agree and `K₁₁/K₀₀=det(E_c)`. The local signs use `Λ₀₀=A r₂c₁(K₀₀)+p³` and `Λ₁₁=A r₂c₁(K₁₁)`.",
        "Choose a strip along an interval connecting the two walls in the coarse normal surface. One finite root on the strip restricts to both endpoint cochain actions. Its lift groupoid is equivalent to the base lift groupoid on the split family. If the two walls instead have independent root fields, their partitions can vanish on extra backgrounds. On T⁴ with `H=p=C=0`, `A=t₁`, and `c₁(K₀₀)=c₁(K₁₁)=t₂ t₃`, a shared lift gives 8 and independent lifts give 0 in groupoid normalization. The chosen strip and endpoint identifications are part of the construction.",
        "## An alternative localized fermion spectrum",
        "Let `R=ρ²`, `S=σ`, `L=L₂`, and `K=det(E_c)` on the ordinary common wall. The virtual fermion class `(R−1)(L−1)(K−1)+(S−1)²(L−1)` has the integral six-form APS density `c₁(R)c₁(L)c₁(K)+c₁(S)²c₁(L)` and gives the desired inverse. It can be represented by a six-Weyl color packet plus two parity Weyls in `L²` and `S L⁻²`. On spin five-manifolds the latter pair differs from the displayed parity class by a term proportional to `∫p H²=0` by the Wu relation. The packet has zero local continuous anomaly and zero invariant quadratic mass rank. Six color Weyls are minimal within the tested continuously vectorlike line-pair ansatz. The explicit separate-strata version uses fourteen Weyls and the same honest local lines.",
        "## The diagonal AP quantization obstruction",
        "For diagonal AP rotation with the translations undecorated, V120 shifts the local polynomial at z00 and shifts it by the opposite polynomial at z11. The two order-two strata then have zero increments. With the genuine normal root class `u` and gauge determinant class `c`, the one-corner closed period modulo integers is `(∫J(u)−∫c³)/2`, where `J(u)=u³/6−u p₁/24`. A normal-only test on (S²)³ gives period −33/2 and a gauge-only test on CP³ gives −1/2. No independent ordinary local Weyl packet or absolute quantized spin Chern–Simons term can cancel one corner on the full independent spin product domain. Two copies of the polynomial are quantized. [Local orbifold anomaly formula](https://arxiv.org/abs/hep-th/0612212)",
        "The opposite corners can be coupled when supplied with actual identifications of the underlying normal-root and determinant lines. A paired filling integral of the two densities is then independent of filling and defines a relative transgression between the endpoint connections. In a smooth marked torus family with global quarter-turn action, the normal lines agree by evaluation of the fiber holomorphic one-form. On the at-most-four-fold cover killing the torus monodromy the two marked sections are homotopic. Restrictions of a common bulk determinant thus give equal rational periods. The period result leaves torsion and transport data to be fixed. Agreement of normal roots modulo two alone still permits a half period, and winding one root identification on S¹×S²×S² changes the paired action by −1.",
        "The square space-group relations allow four flat parity decorations if independent spatial parity twists are admitted. Decorating only one order-four corner forces both order-two corners to carry parity as well. The aggregate replacement-sector period on a marked family is zero for three choices. The fourth has the ordinary spin index of a determinant line of weight −2, matching its three newly projected chiral weights `(−2,−3,3)`. The independent-corner half periods therefore do not give an aggregate perturbative period obstruction on this marked domain. The refined finite phases remain to be evaluated.",
        "The finite sector matches the entire displayed split character with no new propagating fields. The paired AP construction requires specified transport, and the simultaneous microscopic supersymmetric gluing law on arbitrary nonsplit backgrounds remains open. G1–G8 remain open.",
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
