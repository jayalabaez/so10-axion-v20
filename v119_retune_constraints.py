"""Universal mixed-witness congruences for the frozen mass-preserving retunes."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product

import sympy as sp

import susy_v113_compact_wall_monodromy_audit as compact
from v116_smooth_dr_lens import charge_census
from v118_mixed_smooth_products import singlet_inventory, source_comparison


require = compact.require


def orbit_and_mass_checks(inputs, compact_lift):
    singlets = inputs["v92_route"]["smooth_singlet_projectors"]
    source = singlets["source_derived_four_orbit_matrices"]
    A, U, V = (compact.matrix(source[name]) for name in ("A4", "U4", "V4"))
    pairs = list(zip(U.diagonal(), V.diagonal(), strict=True))
    require(len(set(pairs)) == 4 and (1, 1) not in pairs
            and A**4 == sp.eye(4) and A*U == V*A and A*V == U.inv()*A,
            "the four translation eigenspaces are no longer one orbit")
    require(all(A[:, i] == sp.eye(4)[:, (i+1) % 4] for i in range(4)),
            "the quarter rotation is not transitive on those eigenspaces")
    orbit_copies, fixed_lines = Counter(), {}
    blocks = singlets["eleven_mode_normal_aligned_witness"]["direct_sum_blocks"]
    for item, row in zip(blocks, compact_lift["flavor_checks"]["all_H267_block_rows"], strict=True):
        block = item["certificate"]
        flavor = block["underlying_flavor"]
        k = compact.matrix(flavor["external_k"])
        u = compact.projectors.clean(compact.matrix(flavor["U"])*k**2)
        v = compact.projectors.clean(compact.matrix(flavor["V"])*k**2)
        require(item["copies"] == row["copies"] and block["q_magnitude"] == row["charge_magnitude"],
                "the frozen singlet blocks are misaligned")
        if row["kind"] == "four_orbit":
            require(u == compact.projectors.symplectic_embed(U)
                    and v == compact.projectors.symplectic_embed(V)
                    and all(compact.matrix(p).is_zero_matrix for p in block["constant_projectors"].values()
                            if isinstance(p, list)), "the frozen empty orbit changed")
            orbit_copies[row["charge_magnitude"]//2] += row["copies"]
        else:
            require(u == v == sp.eye(2), "a mass or VEV line has a nontrivial translation character")
            fixed_lines[row["name"]] = row["copies"]
    require(dict(orbit_copies) == {0: 36, 2: 4, 3: 2, 4: 22}
            and fixed_lines == {"S2": 3, "S4": 3, "S6": 3, "Phi_plus": 1, "Phi_minus": 1},
            "the frozen mass and spectator census changed")
    network = {row["id"]: row["factors"] for row in inputs["f102_driver"]["source_bound_operator_network"]
               if row["include_in_constant_tensor_system"]}
    require(network["V93_lambda"] == ["Phi_-", "S2", "S6"]
            and network["V93_kappa"] == ["Phi_-", "S4", "S4"]
            and network["V90_6"] == ["10", "10", "H_uA"]
            and network["V90_17"] == ["Phi_-", "B0_dag", "H_uA", "H_dC"],
            "the protected mass or charged rephase constraints changed")
    selected = inputs["v93_route"]["smooth_R_and_wall_mass_extension"]["fixed_wall_selection"]
    require(selected["new_wall_tensor"] ==
            "Phi_minus*(S2^T lambda S6 + S4^T kappa S4/2), with lambda=I3,kappa=I3 as a witness",
            "the written nondegenerate singlet pairings changed")
    return {
        "distinct_translation_characters": [[str(a), str(b)] for a, b in pairs],
        "empty_four_orbit_copies_by_L2_charge": {str(k): count for k, count in orbit_copies.items()},
        "fixed_line_multiplicities": fixed_lines,
        "scope": "Hold the V113 backgrounds A,U,V and D_R gauge/normal/R action fixed. Retune unitary order-four flavor phases commuting with the frozen translations, rotation, external charge and locked P265, with invariant VEVs and fixed nondegenerate singlet masses.",
        "orbit_constraint": "On every nonzero-charge empty orbit isotypic block, operators commuting with U,V,A have identical eigenphase multiplicities in each of its four translation slots. Thus changes in each positive-half C4 count are multiples of four. Neutral orbit changes do not enter the two gauge-flux tests.",
        "mass_constraint": "At invariant Phi_-, the nondegenerate S2-S6 pairing forces contragredient phase matrices. Their odd eigenphases therefore occur in n matched pairs, 0<=n<=3. The symmetric nondegenerate S4 pairing forces equal multiplicities of i and -i.",
        "conditional_H3_rephase_extension": "For scalar H3 rephasings the invariant B0 VEV fixes the B shift and the written Giudice–Masiero term forces opposite A,C shifts t,-t. The single-character up Yukawa enforces 2q10+t=0 mod4. More generally for a full-rank three-family up Yukawa with ordinary U10^4=1, taking determinants of its invariance gives det(U10)^2=i^(-3t), so t is even. The t=2 rephase exchanges the shifts 1,3 of equal-charge H3 copies A,C and preserves both mixed index sums and the parity-even smooth census.",
    }


def flux_indices(inputs, compact_lift, retune):
    # E_w=L2+1, E_c=1^3, hence the eleven vector weights split into
    # one trivial line, five positive and five negative complex planes.
    fundamental = [(0, 0), (1, 3), (-1, 1)] + [(0, 3)]*4 + [(0, 1)]*4
    vector = Counter((k+l, (q+r) % 4) for (k, q), (l, r) in combinations(fundamental, 2))
    vector[(0, 0)] += 1
    old = charge_census(inputs, compact_lift)
    charges = inputs["v91"]["quantized_scout"]["bulk_vector_charge_magnitudes"]
    shifts = old["H3_compensated_hyper_shifts"]
    require(charges == [6, 4, 6] and shifts == [1, 0, 3], "the H3 background changed")
    charged = Counter((k+charge//2, (q+r) % 4) for k, q in fundamental
                      for charge, r in zip(charges, shifts, strict=True))
    rows = {}
    for label, branch in (("V113_unretuned", {"changed_single_copies": {}}), ("V117_retuned", retune)):
        singlets = Counter({(charge//2, q): n for (charge, q), n in
                            singlet_inventory(compact_lift, branch).items()})
        signed = vector.copy()
        signed.subtract(charged)
        signed.subtract(singlets)
        odd = sum(n*k*k for (k, q), n in signed.items() if q % 2)
        two = sum(n*k*k for (k, q), n in signed.items() if q == 2)
        circle = sum(n*k**3*(0, 1, 2, -1)[q] for (k, q), n in signed.items())
        eta = [(f*odd+g*two) % 1 for f, g in
               ((Fraction(3, 8), Fraction(1, 2)), (Fraction(-1, 8), Fraction(-1, 2)))]
        rows[label] = {"signed_odd_and_charge_two_lens_indices": [odd, two],
                       "lens_eta_exponents_mod1": [str(x) for x in eta],
                       "circle_index_mod4": circle % 4}
    require(rows["V113_unretuned"] == {"signed_odd_and_charge_two_lens_indices": [-130, -148],
                                       "lens_eta_exponents_mod1": ["1/4", "1/4"], "circle_index_mod4": 0}
            and rows["V117_retuned"] == {"signed_odd_and_charge_two_lens_indices": [-140, -148],
                                        "lens_eta_exponents_mod1": ["1/2", "1/2"], "circle_index_mod4": 2},
            "the two flux witnesses disagree with the frozen line trace")
    return rows


def gauge_and_joint_constraints(inputs, compact_lift, rows):
    sources, _ = source_comparison(inputs)
    first, second = sources["inherited"]["h_square_coefficient"]
    require((first, second) == (-60, -18), "the inherited connected WCS levels changed")
    # On lens × spin four, ∫h²=2. The linear variation uses the two
    # h*beta shifts, and any pure beta² refinement only pairs with base Y.
    lens_allowed, circle_allowed = set(), set()
    for t1, t2, k1, k2 in product(range(4), repeat=4):
        lens_allowed.add(Fraction(2*(t1*t2+first*k2+second*k1), 4) % 1)
        circle_allowed.add(Fraction(6*(first*t2+second*t1), 4) % 1)
    require(lens_allowed == {0, Fraction(1, 2)} and circle_allowed == {0},
            "an integral refinement changed the two exact WCS phase sets")
    gauges = []
    for n in range(4):
        # All changes except those 10n odd contributions are multiples of 1/2.
        lens = (Fraction(1, 4)-Fraction(3*10*n, 8)) % Fraction(1, 2)
        circle = Fraction(2*n, 4) % 1
        require(not (lens == 0 and circle == 0), "the two finite retune requirements unexpectedly agree")
        gauges.append({"odd_S2_S6_pairs": n, "lens_exponent_mod_half": str(lens),
                       "circle_exponent_mod1": str(circle),
                       "lens_matches_some_integral_source_by_itself": lens == 0,
                       "circle_matches_some_integral_source_by_itself": circle == 0})
    old = charge_census(inputs, compact_lift)
    even = [x-y+(2 if i == 0 else 0)
            for i, (x, y) in enumerate(zip(old["H3_complex_half"], old["vector"], strict=True))]
    require(even == [-13, 1, -10, 1], "the parity-even finite character changed")
    # The canonical pure C4 eta numerator must be a multiple of 8 to
    # admit an even-U quarter-integral action. Probe all residues.
    odd_residues = {(O-(even[1]+even[3])) % 8 for O, E in product(range(32), repeat=2)
                    if (5*O+8*E) % 8 == 0}
    require(odd_residues == {6}, "the mixed parity necessity changed")
    return {
        "baseline_witnesses": rows,
        "lens_gauge_background": "L3_4 × S² × S² with primitive D_R lens holonomy, E_w=L2+1, E_c=1³, h=s the sum of the sphere generators; line Dirac index k².",
        "circle_gauge_background": "S¹ × (S²)^3 with primitive D_R circle holonomy, E_w=L2+1, E_c=1³, h=s the sum of the sphere generators; line Dirac index k³.",
        "lens_congruence_proof": "The unretuned lens phase is 1/4 on each spin lift. Each odd S2/S6 pair adds 1²+3²=10 to the odd hyper index. Empty orbits change that index in multiples of four; S4 odd phases enter in pairs with index 2²+2²=8. Charge-two changes have an even index. Hence each spin lens exponent is (1-3n)/4 modulo 1/2. Every allowed standard even-U shift is 0 or 1/2, forcing n odd.",
        "circle_congruence_proof": "The frozen circle index is divisible by four. Empty orbit changes are fourfold and S4 cubes are multiples of eight. An odd paired S2/S6 phase contributes signed difference ±(1³−3³), of residue two mod4. Thus the retuned index is 2n mod4. The WCS shift vanishes for all integral source refinements, so n must be even.",
        "integral_WCS_exponents_lens_and_circle": [[str(x) for x in sorted(lens_allowed)],
                                                 [str(x) for x in sorted(circle_allowed)]],
        "gauge_requirements_by_odd_pair_count": gauges,
        "simultaneous_gauge_matching_in_retune_class": False,
        "parity_even_H_minus_V_weights": even,
        "pure_D_R_quarter_integral_necessity": "For total signed odd and charge-two counts O,E, the canonical lens numerator over 32 is 5O+8E. A quarter-integral pure D_R exponent requires O=0 mod8.",
        "P_odd_odd_weight_residue_mod8": min(odd_residues),
        "mixed_D_R_P_Klein_exponents": ["1/4", "3/4"],
        "joint_constraint_proof": "Subtract the fixed parity-even odd count two, obtaining O_P=6 mod8. On RP7 where rho=sigma is the parity sign line, M has values ±1/8 and N=0. Thus the residual −O_P M is ±1/4 after the pure axes are removed. It is outside the ordinary even-U range 0,1/2.",
        "joint_finite_matching_in_retune_class": False,
        "boundary": "These are necessary-test obstructions for the stated mass-preserving flavor retunes and the inherited connected even-U source. They do not classify changes to the gauge lift, action, field content, or independent refinements outside that source ansatz.",
    }


def s4_rotation_witness(inputs, compact_lift, retune, baseline):
    # All three S4 line copies have identical smooth matrices. Their
    # symmetric identity form admits a real quarter-turn in two copies.
    rotation = sp.Matrix([[0, -1, 0], [1, 0, 0], [0, 0, 1]])
    require(rotation.T*rotation == rotation**4 == sp.eye(3)
            and rotation.eigenvals() == {1: 1, sp.I: 1, -sp.I: 1},
            "the S4 phase pair does not preserve the written symmetric mass")
    neutral = retune["changed_single_copies"]["q0_four_orbit"]
    require(neutral["positive_dimension"] == 4 and neutral["symplectic_shift_exponent"] == 1
            and neutral["updated_space_group_relators_verified"] and neutral["constant_N1_rank"] == 0,
            "the V117 neutral orbit rephase no longer has the required character")
    hyper = charge_census(inputs, compact_lift)["hyper"]
    hyper = [n+d for n, d in zip(hyper, (-6, 5, 0, 1), strict=True)]
    require(hyper == retune["hyper_weights"], "the S4 alternative no longer has the pure V117 character")
    odd, two = baseline["signed_odd_and_charge_two_lens_indices"]
    odd -= 2*2**2
    exponents = [(Fraction(3, 8)*odd+Fraction(1, 2)*two) % 1,
                 (Fraction(-1, 8)*odd-Fraction(1, 2)*two) % 1]
    require(exponents == [Fraction(1, 4)]*2 and baseline["circle_index_mod4"] == 0,
            "the S4 alternative does not illustrate the independent lens obstruction")
    return {
        "retune": "Hold S2 and S6 fixed, use the real quarter-turn on two of the three identical S4 copies and the verified V117 +i shift on one empty neutral four-orbit.",
        "retuned_hyper_weights": hyper,
        "pure_D_R_character": "Same as V117, hence zero in ordinary pure Spin×C4.",
        "three_sphere_circle_index_mod4": 0,
        "lens_gauge_exponents_mod1": [str(x) for x in exponents],
        "boundary": "Removes the circle sign and retains a lens phase outside the inherited connected even-U torsion refinement range.",
    }


def build_retune_constraints(inputs, compact_lift, retune):
    rows = flux_indices(inputs, compact_lift, retune)
    return {
        "frozen_retune_class": orbit_and_mass_checks(inputs, compact_lift),
        "joint_and_gauge_constraints": gauge_and_joint_constraints(inputs, compact_lift, rows),
        "S4_counterfactual_witness": s4_rotation_witness(inputs, compact_lift, retune, rows["V113_unretuned"]),
    }
