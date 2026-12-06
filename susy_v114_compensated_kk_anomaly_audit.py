"""Compute the compensated holonomy anomaly on the split compact orbifold family."""

from __future__ import annotations

import argparse
import json
from itertools import combinations_with_replacement
from pathlib import Path

import sympy as sp

import susy_v113_compact_wall_monodromy_audit as previous
from susy_v70_spin11_localized_parent_spin_flavor_completion_audit import (
    full_11_zero_modes,
    vector_zero_mode_audit,
)


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V114_COMPENSATED_KK_ANOMALY_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
TEST_PATH = ROOT / "test_susy_v114_compensated_kk_anomaly_audit.py"
PARENT_CORE = "b3763f3e8430243d707649a3d34e97b700f7111fac1dc6095c7a812de80023d7"
common, require = previous.common, previous.require


def load_inputs():
    parent = common.load_bound(previous.OUT_JSON, PARENT_CORE)
    for path, key in ((Path(previous.__file__), "generator_sha256"), (previous.TEST_PATH, "test_sha256")):
        require(common.file_sha(path) == parent["artifact_hashes"][key],
                "the pinned V113 method changed: " + path.name)
    _, inputs, group = previous.load_inputs()
    lift = previous.compact_construction(inputs, group)
    require(lift == parent["compact_classical_wall_lift"], "the V113 lift differs from fresh arithmetic")
    require(lift["R_compensated_variant"]["B_R_theta"] == "1",
            "the inherited holonomy fails to preserve theta")
    return parent, inputs, group


def signed_charge(exponent):
    return (exponent + 1) % 4 - 1


def smooth_kernel(parent, inputs, group):
    """Rebuild the physical left-handed Weyl coefficients from frozen projectors."""
    bound_v70 = inputs["v70"]
    charged_lift = inputs["v88"]["B_neutral_Gammahat_lift"]["projector_reconstruction"]["rows"]
    smooth_r = inputs["v93_route"]["smooth_R_and_wall_mass_extension"]["old_smooth_bulk_R_extension"]
    r_table = {row["field"]: row for row in smooth_r["bound_bulk_field_matches"]}
    registry = inputs["v90"]["charged_neutral_and_compensator_repair"]["operator_charge_registry"]
    magnitudes = inputs["v91"]["quantized_scout"]["bulk_vector_charge_magnitudes"]
    roots = group["H3_positive_roots"]
    connection_weights = group["mass_bundle_action"]["diag_weights"]
    require([row["hyper"] for row in charged_lift] == ["A", "B", "C"]
            and magnitudes == [6, 4, 6] and len(roots) == 3, "the frozen charged-hyper census changed")
    fields = {
        ("A", "plus"): ("H_uA", ["(2,1)"], "E_w"),
        ("A", "minus"): ("A0", ["(1,1)"], "1"),
        ("B", "plus"): ("B0", ["(1,1)"], "1"),
        ("B", "minus"): ("H_uB", ["(2,1)"], "E_w"),
        ("C", "plus"): ("H_dC", ["(2bar,1)"], "E_w^dual"),
    }
    rows = {}
    for lift, root, magnitude in zip(charged_lift, roots, magnitudes, strict=True):
        hyper, m = lift["hyper"], lift["m"]
        require(lift["all_four_strata_match_V70"] and lift["combined_translation_factor"] == 1,
                "the frozen hyper no longer has its original translation projector")
        modes = full_11_zero_modes(m)
        standard = bound_v70["full_11_phase_table"]["rows"]
        require(modes in standard, "the exact constant projector differs from V70")
        for side, sign, key in (("plus", 1, "plus_zero_reps"), ("minus", -1, "minus_physical_zero_reps")):
            reps = modes[key]
            if not reps:
                require((hyper, side) not in fields, "a labeled smooth zero mode vanished")
                continue
            name, expected, gauge = fields[hyper, side]
            r = r_table[name]
            q = sign * magnitude
            exponent = sp.Rational(1 + q) + sign * 2 * sp.Rational(root)
            require(reps == expected and r["N1_side"] == side and r["continuous_charge"] == q
                    and r["derived_scalar_R"] == registry[name]["Z4R"] and registry[name]["U1_8"] == q,
                    "the signed charged-hyper representation changed")
            require(exponent.is_even and (int(exponent) // 2 - connection_weights[name]) % 4 == 0,
                    "the full B matrix disagrees with the inherited scalar weight")
            chi = signed_charge(int(exponent) // 2 - r["derived_scalar_R"])
            rows[name] = {
                "origin": f"H3 {hyper} {side}",
                "multiplicity": modes[f"n_{side}_complex_components"],
                "orbifold_representation": reps[0],
                "gauge_bundle_without_external_line": gauge,
                "external_charge": q,
                "D_R_Weyl_charge_mod4_signed": chi,
            }

    vector = vector_zero_mode_audit()
    require(vector == bound_v70["vector_multiplet_zero_modes"]
            and vector["Sigma_zero_pairs"] == [["singlet", "weak_anti"]] * 2
            and vector["V_zero_complex_dimension"] == 13,
            "the frozen adjoint kernel changed")
    sigma_charge = signed_charge(connection_weights["H_dSigma"] - smooth_r["Sigma_scalar_R"])
    require(sigma_charge == 1 and registry["H_dSigma"]["U1_8"] == 0,
            "Sigma must transform by the inverse Q phase on the adjoint -i eigenspace")
    rows["H_dSigma"] = {
        "origin": "Spin11 Sigma",
        "multiplicity": vector["Sigma_zero_complex_dimension"],
        "orbifold_representation": vector["Sigma_rep"],
        "gauge_bundle_without_external_line": "E_w^dual",
        "external_charge": 0,
        "D_R_Weyl_charge_mod4_signed": sigma_charge,
    }
    selected = parent["compact_classical_wall_lift"]["flavor_checks"]["selected_constant_mode_phases"]
    require(sum(row["multiplicity"] for row in selected.values()) == 11
            and all(row["B_R_scalar_phase"] == "1" for row in selected.values()),
            "a frozen H267 zero mode carries compensated holonomy")
    nontrivial = {name: row["D_R_Weyl_charge_mod4_signed"]
                  for name, row in rows.items() if row["D_R_Weyl_charge_mod4_signed"]}
    require(nontrivial == {"A0": -1, "H_uB": -1, "H_dSigma": 1},
            "the nontrivial smooth zero-mode charges changed")
    return {
        "charged_bulk_fields": rows,
        "nontrivial_smooth_D_R_charges": nontrivial,
        "D_R_neutral_H267_modes": 11,
        "D_R_neutral_Spin11_vector_gaugino_components": vector["V_zero_complex_dimension"],
        "D_R_neutral_external_abelian_gaugino": True,
    }


def spectral_pairing():
    """Check the exact nonzero-mode block in the product Dirac argument."""
    lam, mu = sp.symbols("lambda mu", real=True)
    block = sp.Matrix([[lam, mu], [mu, -lam]])
    require(block.trace() == 0 and block**2 == (lam**2 + mu**2) * sp.eye(2)
            and block.det() == -lam**2 - mu**2, "the massive Dirac block fails spectral symmetry")
    return {
        "scope": "The free frozen smooth spinor operators on split Y5 x (T2/C4) backgrounds, with a product metric, no vertical curvature, base gauge transitions in the common centralizer, and flat D_R holonomy.",
        "projected_operators": "Use the invariant subspace of the smooth torus cover with the frozen lifts. The orientation-preserving rotation and translations preserve the vertical grading and commute with the vertical Dirac operator. D_R is internal and commutes with both.",
        "paired_block": [["lambda", "mu"], ["mu", "-lambda"]],
        "eigenvalues": ["sqrt(lambda^2+mu^2)", "-sqrt(lambda^2+mu^2)"],
        "kernel_from_positive_vertical_modes": 0,
        "positive_mode_eta_contribution": 0,
        "normalization": "Pairing holds in the convergent eta series for the complex operator, with no kernel on a positive vertical mode. In a six-dimensional symplectic Majorana-Weyl sector, conjugate vertical zero modes give two identical horizontal spectra when the chirality sign is included. The Pfaffian half therefore recovers one per physical left Weyl mode.",
        "vertical_kernel": "Flat vertical covariant Laplacian on the compact cover forces the vertical Dirac zero modes to be parallel. The actual rotation and translation projections then give the saved constant-mode kernel.",
    }


def wall_mass_cancellation(inputs, group, kernel):
    """Lift the existing P_A line and check the two possible anomalous pairs."""
    charges = inputs["v90"]["charged_neutral_and_compensator_repair"]["operator_charge_registry"]
    network = {tuple(row["factors"]): row for row in inputs["f102_driver"]["source_bound_operator_network"]
               if row["include_in_constant_tensor_system"]}
    weights = group["mass_bundle_action"]["diag_weights"]
    q_d = kernel["nontrivial_smooth_D_R_charges"]
    p_d = signed_charge(weights["P_A"] - charges["P_A"]["Z4R"])
    require(p_d == 1 and charges["P_A"] == {"U1_8": 6, "U1_X": 0, "Z4R": 0},
            "the inherited P_A boundary line has changed")
    roles = (("A0", "P_A"), ("B0", "H_uB", "H_dSigma"))
    equations = []
    for names in roles:
        op = network[names]
        residue = sum(weights[name] - charges[name]["Z4R"] for name in names) % 4
        require(op["superpotential_allowed"] and residue == 0
                and sum(charges[name]["U1_8"] for name in names) == 0
                and sum(charges[name]["U1_X"] for name in names) == 0
                and sum(charges[name]["Z4R"] for name in names) % 4 == 2,
                "an original mass fails to descend with the new character")
        equations.append({"fields": list(names), "operator_id": op["id"], "D_R_superpotential_charge": residue})
    require(q_d["A0"] + p_d == q_d["H_uB"] + q_d["H_dSigma"] == 0,
            "a descending mass does not pair opposite Weyl holonomies")
    localized_names = ("P_A", "S8", "SB", "SX", "X", "Xbar", "10", "5bar", "1", "D", "Dbar")
    localized = {name: signed_charge(weights[name] - charges[name]["Z4R"]) for name in localized_names}
    require({name: q for name, q in localized.items() if q} == {"P_A": 1},
            "a displayed localized field needs an additional D_R character")
    return {
        "saved_mass_operators": equations,
        "P_A_line": {
            "stratum": "z00",
            "representation": "L_2^3 tensor rho for the scalar and Weyl gauge/D_R factors.",
            "geometric_A_isotropy": 1,
            "scalar_Rtilde_exponent": 0,
            "Weyl_Rtilde_exponent_mod4": 3,
            "Spin11_center_action": 1,
            "external_minus_one_action": (-1)**charges["P_A"]["U1_8"],
            "D_R_charge": p_d,
        },
        "other_displayed_wall_D_R_characters": {name: q for name, q in localized.items() if name != "P_A"},
        "A0_P_A_pair": "The physical Weyl bundles L_2^-3 tensor rho^-1 and L_2^3 tensor rho are dual on the quotient, so the saved M_A mass trivializes their relative anomaly.",
        "doublet_pair": "H_uB is E_w tensor L_2^-2 tensor rho^-1 and H_dSigma is E_w^dual tensor rho. An everywhere-nonzero B0 trivializes L_2^2 and makes these representations dual.",
    }


def quotient_background_examples():
    """Evaluate independent product index and torsion APS witnesses."""
    h, e = sp.symbols("h e")
    # On S2 x S2 the two classes have square zero and their product integrates to 1.
    index = ((e - 2*h)**2 + (-2*h)**2 - e**2) / 2
    index = sp.expand(index).subs({h**2: 0, e**2: 0})
    excess_index = int(index.coeff(h * e))
    mapping_exponent = -excess_index % 4
    require(excess_index == -2 and mapping_exponent == 2, "the spin four-dimensional index witness changed")

    t = sp.symbols("t", nonzero=True)
    # The sphere index is one on F and zero on the trivial line.
    lens_relative = sp.expand((t**-1 - 1) * (t**-2 - 1))
    # Use the equality t^-2 = t^2 of flat lines on L(4,1) before extending.
    lens_relative = lens_relative.subs({t**-3: t, t**-2: t**2})
    first = sp.expand(t * sp.diff(lens_relative, t))
    second = sp.expand(t * sp.diff(first, t))
    require(lens_relative.subs(t, 1) == first.subs(t, 1) == 0,
            "the torsion witness acquired a gravitational or first Chern term")
    disk_eta = (second.subs(t, 1) * sp.Rational(-1, 8)) % 1
    require(disk_eta == sp.Rational(1, 2), "the torsion eta witness changed")
    # With L_2=F and E_c trivial, the sphere index is purely a -4 multiplicity.
    # The spin disk has no degree-two gravitational term that could pair with c1.
    beta_sphere_index = (-1) + (-2) - 1
    beta_lens_relative = beta_sphere_index * (t**-1 - 1)
    beta_disk_eta = (beta_sphere_index * sp.Rational(-1, 8)) % 1
    require(beta_lens_relative.subs(t, 1) == 0 and beta_disk_eta == sp.Rational(1, 2),
            "the isolated Bockstein eta witness changed")
    return {
        "pure_bulk_spin_gravity": {
            "test": "S1 x K3, trivial gauge and primitive D_R holonomy",
            "compensated_bulk_singlet_charge": -1,
            "spin_Dirac_index_K3": 2,
            "bare_smooth_phase": int(sp.I**(-2)),
            "phase_with_P_A": 1,
        },
        "nonliftable_mapping_torus": {
            "test": "S1 x S2 x S2, primitive D_R on S1",
            "h": "first sphere generator u",
            "E_w": "L_v plus 1",
            "E_c": "L_(u-v) plus 1 plus 1",
            "B0_line_c1": "2u (nonzero)",
            "Dirac_index_of_doublet_bundle_difference": excess_index,
            "D_R_exponent_mod4": mapping_exponent,
            "phase_after_P_A": -1,
        },
        "torsion_background": {
            "test": "L(4,1) x S2, primitive D_R on the lens factor",
            "L_2": "T (order four)",
            "E_w": "F plus 1",
            "E_c": "T tensor F^-1 plus 1 plus 1",
            "B0_line_c1": "2 c1(T) (nonzero torsion)",
            "Phi_lines_topologically_trivial": True,
            "lens_virtual_bundle": str(lens_relative),
            "reduced_relative_eta_mod1": str(disk_eta),
            "phase_after_P_A": -1,
        },
        "Bockstein_only_background": {
            "test": "L(4,1) x S2, primitive D_R on the lens factor",
            "L_2": "F of degree one on S2",
            "E_w": "F plus 1",
            "E_c": "trivial rank three",
            "sphere_Dirac_index_difference": beta_sphere_index,
            "lens_virtual_bundle": str(beta_lens_relative),
            "reduced_relative_eta_mod1": str(beta_disk_eta),
            "phase_after_P_A": -1,
        },
    }


def quotient_anomaly(kernel):
    """Reduce the exact flat K-theory difference to its integral degree-four class."""
    bulk_charges = [row["D_R_Weyl_charge_mod4_signed"]
                    for row in kernel["charged_bulk_fields"].values() for _ in range(row["multiplicity"])]
    moments = [sum(q**power for q in bulk_charges) for power in (1, 3)]
    bare = [(sp.Rational(5, 4) * moments[1]) % 1, (sp.Rational(1, 2) * moments[0]) % 1]
    require(moments == [-1, -1] and bare == [sp.Rational(3, 4), sp.Rational(1, 2)],
            "the bare smooth pure C4 anomaly changed")

    # x, y and z are rank-zero K classes, so all triple products vanish on a five-complex.
    x, y, z = sp.symbols("x y z")
    triplets = [sp.prod(monomial) for monomial in combinations_with_replacement((x, y, z), 3)]
    truncated = sp.groebner(triplets, x, y, z, domain=sp.ZZ)
    doublets = sp.expand((2 + z) * (-2*x + 3*x**2))
    doublets = truncated.reduce(doublets)[1]
    annihilator = truncated.reduce(sp.expand(x * sum((1+y)**k for k in range(4))))[1]
    # After multiplication by the flat class u, the second polynomial is zero exactly.
    rank_zero_det_one = doublets + annihilator
    require(rank_zero_det_one == 6*x**2 + 6*x*y - 2*x*z,
            "the integral doublet reduction changed")
    h, e, b = sp.symbols("h e beta")
    degree_four = rank_zero_det_one.subs({x: h, y: -b, z: e})
    terms_mod4 = [(power, int(coef) % 4) for power, coef in sp.Poly(degree_four, h, e, b).terms()]
    require(degree_four == 6*h**2 - 6*b*h - 2*e*h and len(terms_mod4) == 3
            and all(coef == 2 for _, coef in terms_mod4), "the characteristic sign reduction changed")
    return {
        "gauge_group": "G=(C_Spin11(qhat,what)^0 x U(1)_8)/<(-1,-1)>",
        "gauge_background": "Pure tangent spin, arbitrary G bundle pulled back from the base, flat C4_D_R bundle, with other independent finite holonomies trivial. The weak and color vector bundles E_w and E_c are honest quotient representations. L_2 is the external charge-two line, h=c1(L_2), e=c1(E_w), and h mod 2 equals (e+c1(E_c)) mod 2.",
        "relative_definition": "Compare the fermion anomaly at D_R holonomy a_D with trivial D_R holonomy at fixed base gauge and metric.",
        "bare_smooth_pure_linear_and_cubic_moments": moments,
        "bare_smooth_pure_Hsieh_2_31_coordinates_mod1": [str(v) for v in bare],
        "bare_smooth_pure_C4_relative_order": 4,
        "wall_completed_relative_character_on_trivial_external_line": 1,
        "wall_completed_relative_character_with_everywhere_nonzero_B0": 1,
        "Higgs_reduction": "A nowhere-zero B0 reduces the gauge background to the stabilizer of its L_2^2 character. It identifies the two doublet bundles as dual, including on backgrounds where h is nonzero two-torsion.",
        "remaining_K_class_with_wall_line": "(rho^-1-1) [E_w] ([L_2]^-2-1)",
        "integral_K_reduction": "x=[L_2]-1, y=[rho^-1]-1, z=[E_w]-2. After multiplication by the flat line difference the rank-zero, determinant-one factor is 6*x^2+6*x*y-2*x*z.",
        "integral_minus_c2_of_reduced_factor": "-6*beta*h - 2*e*h + 6*h^2",
        "wall_completed_relative_sign": "(-1)^<a_bar h_bar (h_bar+e_bar+beta_bar),[Y]> = (-1)^<a_bar h_bar (c1(E_c)_bar+beta_bar),[Y]>",
        "beta_convention": "beta is the integral Bockstein for 0 -> Z -(4)-> Z -> Z/4 -> 0 applied to a_D. The bars in the sign formula reduce the respective classes to Z/2.",
        "wall_completed_order_on_general_split_quotient": 2,
        "inverse_split_response": "The same characteristic sign is its own inverse. The frozen tensor and inflow sectors have not been matched to this sign.",
        "examples": quotient_background_examples(),
    }


def build_report():
    parent, inputs, group = load_inputs()
    kernel = smooth_kernel(parent, inputs, group)
    report = {
        "version": "V114",
        "schema": "susy_v114_compensated_kk_anomaly_v1",
        "parent_core_sha256": PARENT_CORE,
        "split_spectral_reduction": spectral_pairing(),
        "smooth_zero_mode_holonomy": kernel,
        "existing_wall_mass_cancellation": wall_mass_cancellation(inputs, group, kernel),
        "relative_split_fermion_anomaly": quotient_anomaly(kernel),
        "gate_ledger": {f"G{i}": "OPEN" for i in range(1, 9)},
        "terminal_decision": {
            "massive_smooth_KK_eta_cancels_on_split_backgrounds": True,
            "existing_wall_line_cancels_bare_singlet_anomaly": True,
            "displayed_relative_fermion_phase_trivial_in_B0_reduction": True,
            "relative_fermion_obstruction_on_general_split_quotient": True,
            "local_or_quotient_inflow_constructed": False,
            "same_action_microscopic_parent_accepted": False,
            "closed_gates": [],
        },
        "artifact_hashes": {
            "generator_sha256": common.file_sha(Path(__file__)),
            "test_sha256": common.file_sha(TEST_PATH),
        },
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    paragraphs = [
        "# V114 Compensated holonomy and the massive tower",
        "The V113 compensated holonomy has no relative eta contribution from any positive vertical Kaluza–Klein mode on the split compact family. Its smooth zero-mode kernel has one uncancelled singlet phase on ordinary Standard Model backgrounds. The existing wall field P_A cancels that phase. With an everywhere-nonzero B0 the remaining doublet sector also has trivial relative anomaly. General quotient gauge bundles give a residual order-two sign.",
        "## Exact spectral reduction",
        "Take a closed spin five-manifold Y, the frozen square T²/C4 fiber and the V113 flat compensated holonomy. The product metric and connections have zero vertical curvature. Replacing B_R by D_R=A⁻¹B_R makes the unmarked geometry a product and leaves the finite bundle as an internal holonomy. The base gauge connection is pulled back from Y and commutes with the frozen rotations and translations. This gives the split class of backgrounds for the fermion calculation.",
        "On the smooth flat torus cover, the frozen translation lifts and the orientation-preserving orbifold action commute with the vertical Dirac operator D₂ and its chirality grading γ₂. The projected operator is the restriction to invariant sections. The internal D_R commutes with both D₂ and γ₂. Thus for each positive vertical singular value μ, the two graded eigenspaces of D₂² are equivariantly isomorphic through D₂/μ. They carry the same base bundle and connection.",
        "On a horizontal Dirac eigenmode of eigenvalue λ, the product operator D_Y⊗γ₂+1⊗D₂ has the exact block",
        "```text\n[ λ   μ ]\n[ μ  −λ ]\n```",
        "The two eigenvalues are ±√(λ²+μ²) and there is no kernel for μ>0. The cancellation works in the convergent eta series before analytic continuation and also in the reduced eta invariant. It applies at every positive level with either finite holonomy, without truncating the spectrum. The vertical zero modes contribute with their respective chirality signs. [Dai–Freed](https://arxiv.org/abs/hep-th/9405012), [Wahl, product formulas](https://arxiv.org/pdf/0901.0381)",
        "For the symplectic Majorana–Weyl fields, complexification doubles the physical Weyl kernel. In five dimensions the two signs of the odd Clifford volume element are complex conjugates, so spinor charge conjugation interchanges D_Y(E) and −D_Y(E*). The conjugate vertical zero modes therefore give identical horizontal spectra, including kernel multiplicities. Dividing the complex reduced eta by two gives the one physical Weyl contribution with no integer ambiguity from the omitted positive modes. The frozen local chirality labels are those of V70. [Monnier–Moore, symplectic Majorana–Weyl anomaly](https://arxiv.org/pdf/1808.01334)",
        "## The singlet and the two doublets",
        "The flat vertical Dirac square is the covariant Laplacian. Its kernel on the compact cover consists of parallel sections, projected further by the frozen quarter-turn. The V70 and V88 projectors leave H_uA, A0, B0, H_uB and H_dC from the three vector hypers. The Spin(11) gauge multiplet contributes the conjugate weak doublet H_dSigma and thirteen vector-gaugino components. The external Abelian gaugino and the eleven H267 modes are neutral under D_R, as are both visible Higgs multiplets H_uA and H_dC.",
        "The only charged smooth Weyls are A0 and H_uB at D_R charge −1, and H_dSigma at +1. The two doublets are conjugate on a trivial external line. The remaining smooth singlet then has linear and cubic moments −1 and ordinary Spin×C4 anomaly coordinates (3/4,1/2). A primitive loop times K3 gives phase −1 because the untwisted spin Dirac index of K3 is 2. [Hsieh, equation (2.31)](https://arxiv.org/pdf/1808.02881)",
        "Use the existing M_A A0 P_A tensor on the selected z00 wall. In the split quotient the honest charge-two external line is L₂. Give the existing P_A field the line L₂³ with D_R character +1 and trivial A isotropy. Both factors of the central sign KS act trivially because the field is a Spin(11) singlet of even external charge 6. Its scalar R charge is zero and its Weyl R charge is −1. A0 has line L₂⁻³ and opposite D_R and Weyl R characters. The original mass pairs dual bundles and cancels their relative anomaly on every split gauge background. This specifies one wall representation on the reduced group. The other displayed wall fields have zero D_R weight under the inherited component assignments.",
        "Let E_w and E_c denote the rank-two and rank-three complex bundles of the vector representation of the common gauge centralizer. The two remaining charged doublets have gauge and finite bundles E_w L₂⁻²ρ⁻¹ and E_w*ρ, with ρ the charge-one flat D_R line. The original B0 H_uB H_dSigma vertex uses B0 in L₂². An everywhere-nonzero B0 trivializes this line and makes the doublet bundles dual, including when L₂ itself has order two. The relative fermion phase of the displayed spectrum is then one.",
        "## The sign on general split quotient bundles",
        "Allow a general base gauge bundle for (C_Spin11(qhat,what)⁰ × U(1)_8)/⟨(−1,−1)⟩, with the other independent finite holonomies trivial. The connected centralizer is the connected double cover of U(2)×U(3) on the real vector 11. A rotation of one complex plane detects the double cover. The quotient makes E_w, E_c and L₂ honest bundles and is the pullback of the Spin^c(11) gauge group along U(2)×U(3)→SO(11). Thus h=c₁(L₂) reduces modulo two to c₁(E_w)+c₁(E_c). Write e=c₁(E_w), a_D∈H¹(Y;Z/4) for the D_R bundle and β for its integral Bockstein.",
        "Compare the fermion phase at fixed gauge bundle and metric to its value at a_D=0. After the wall singlet pair cancels, duality of Weyl anomalies converts the doublet difference into the flat K class (ρ⁻¹−1)[E_w]([L₂]⁻²−1). The relative eta is the spin Dirac pairing with this flat class and depends on the ordinary K class of the gauge factor. [Freed–Lott, equation (2–33)](https://arxiv.org/pdf/0907.3508)",
        "Write u for the flat class ρ⁻¹−1 and set x=[L₂]−1, y=[ρ⁻¹]−1, z=[E_w]−2 in ordinary K theory. Triple products of these rank-zero classes vanish on the five-complex. They have zero rank, first Chern class and second Chern class, which determine this filtration of complex K theory in dimension five. The gauge factor is therefore −4x+6x²−2zx. Since ρ⁴ is trivial as a flat line, u times the geometric sum 4+6y+4y²+y³ is zero. Multiplying by x gives −4ux=6uyx. Hence the relative eta pairs u with the rank-zero determinant-one class 6x²+6yx−2zx.",
        "For products of two rank-zero classes, the integral −c₂ is the product of their first Chern classes by the splitting principle. Thus the reduced factor has −c₂=6h²−6βh−2eh, using c₁(ρ⁻¹)=−β. The V113 normal Bott argument represents the integral dual of this class by circles. On each circle the relative eta pairing is the flat holonomy of ρ⁻¹. It follows that the phase on all closed split spin backgrounds in this calculation is",
        "```text\n(-1)^⟨ ā h̄ (h̄ + ē + β̄), [Y]₂ ⟩ = (-1)^⟨ ā h̄ (c₁(E_c)̄ + β̄), [Y]₂ ⟩.\n```",
        "Bars denote reduction modulo two. This response is its own inverse. It equals one when the gauge bundle lifts with h even. If B0 trivializes L₂², then h is the integral Bockstein of a mod-two degree-one class. In that case the exponent is the integral of a first Steenrod square because ā lifts modulo four and the remaining degree-two classes lift integrally. The exponent vanishes on oriented Y, confirming the dual-bundle argument even in the torsion Higgs reduction.",
        "## Nontrivial gauge backgrounds",
        "For Y=S¹×S²×S² take primitive D_R on the circle and degree-two generators u,v on the spheres. Use L₂=L_u, E_w=L_v⊕1, E_c=L_(u−v)⊕1⊕1. The product of the determinant lines is L₂, so the canonical Spin^c lift of the complex vector bundle realizes the required quotient background. The H_uB Dirac index on S²×S² is −2 and the conjugate doublet has index zero. The relative phase is −1, agreeing with the characteristic sign. Here the B0 line has nonzero class 2u.",
        "For Y=L(4,1)×S² take ρ=T the primitive flat lens line, let L₂=T and use E_w=F⊕1, E_c=T F⁻¹⊕1⊕1 with deg(F)=1 on the sphere. Again L₂ is the determinant of the combined vector bundles. The characteristic pairing is odd since the primitive a_D pairs with the integral dual of c₁(T) by a unit. As an independent APS check, the sphere Dirac index reduces the virtual bundle to (T⁻¹−1)(T⁻²−1)=T−T⁻¹−T²+1. This combination has rank and first moment zero and degree-four Chern character −2c₁(T)² on the spin disk bundle of Euler number −4 that bounds the lens space. The rational relative self-pairing of the extended generator is −1/4, yielding reduced eta 1/2 modulo integers and the same phase −1. The charge-eight Phi lines are trivial in this test and the B0 line is nontrivial two-torsion. [Freed–Lott, equation (2–34)](https://arxiv.org/pdf/0907.3508)",
        "A second lens test isolates the Bockstein term. Keep ρ=T and E_w=F⊕1, but now take L₂=F and E_c trivial. The sphere index of E_w(F⁻²−1) is −4, giving the lens class −4(T⁻¹−1). Its rank is zero and the degree-four Chern character on the same spin disk bundle is again −2c₁(T)². The phase −1 in this case comes solely from the finite Bockstein in the characteristic sign.",
        "G1–G8 remain open. The computed obstruction concerns the bare relative fermion phase on split backgrounds with the displayed wall content. The full six-dimensional calculation still requires localized representations at the other strata, operators outside the split product class and a microscopic inflow or defect response that realizes the inverse sign.",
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
