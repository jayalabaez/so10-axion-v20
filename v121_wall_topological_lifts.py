"""Finite four-dimensional relative theories for the reconstructed split wall."""

from fractions import Fraction
from itertools import product


def square_root_sum(betti, obstruction, insertion):
    """Character orthogonality on the root torsor."""
    b0, b1 = betti[:2]
    return Fraction(0) if obstruction or insertion else Fraction(2**b1, 2**b0)


def dual_lift_sum(betti, obstruction, insertion):
    """Include both levels of automorphisms of the two-form lift."""
    b0, b1, b2 = betti[:3]
    return Fraction(0) if obstruction or insertion else Fraction(2**(b2+b0), 2**b1)


def classify_central_extensions():
    """Classify the split pullback for every mod-two central extension class."""
    basis = ("H", "C", "K", "T", "p²", "A·p")
    identified = []
    results = []
    for choice in product(range(2), repeat=len(basis)):
        h, c, k, t, parity, cross = choice
        if c or k:
            # On RP3 x S2 choose one of C,K to offset H and p².
            witness = "parity_with_adjusted_connected_bundle"
        elif not h and not parity:
            witness = "parity"
        elif not h:
            witness = "color"
        elif t:
            witness = "finite_Bockstein"
        else:
            witness = None

        if witness in ("parity_with_adjusted_connected_bundle", "parity"):
            # Each term is a vector of coefficients of (u,p²) in H².
            H, P2 = [1, 0], [0, 1]
            C = [h, parity] if c else [0, 0]
            K = [h, parity] if k and not c else [0, 0]
            obstruction = [(h*H[i]+c*C[i]+k*K[i]+parity*P2[i]) % 2 for i in range(2)]
            connected_choice = {"H": H, "C": C, "K": K}
        elif witness == "color":
            # H=u,C=v; A is pulled back from the circle, T=p=0.
            obstruction = [h, c]
            connected_choice = {"H": "u", "C": "v", "K": "0"}
        elif witness == "finite_Bockstein":
            # H=T on L(4,1) x S2 and C=u, all with integral lifts.
            obstruction = [(h+t) % 2, c]
            connected_choice = {"H": "T", "C": "u", "K": "0"}
        else:
            obstruction = None
            connected_choice = None

        if witness is None:
            identified.append(list(choice))
        elif any(obstruction):
            raise ValueError("A split anomaly witness does not lift")
        results.append({
            "coefficients": list(choice),
            "pullback_trivial_on_spin5": witness is None,
            "witness": witness,
            "witness_obstruction_coordinates": obstruction,
            "witness_connected_choice": connected_choice,
            "witness_anomaly_exponent_mod2": None if witness is None else 1,
        })

    expected = [[1, 0, 0, 0, parity, cross]
                for parity, cross in product(range(2), repeat=2)]
    if len(results) != 64 or identified != expected:
        raise ValueError("The central extension classification changed")
    return {
        "basis_H2_over_F2": list(basis),
        "basis_definitions": (
            "H=r2(c1(L2)), C=r2(c1(E_c)), K=r2(c1(K)), A=r2(a), "
            "T=r2(beta4(a)), p the locked parity class. The connected part has "
            "three independent Chern classes, since H=r2(c1(E_w))+C."
        ),
        "scope": (
            "Ordinary central C2 extensions of the split zero-form group "
            "U(2)xU(3)xU(1)xC4_DxC2_P, classified by H²(BG;F2)."
        ),
        "solutions": identified,
        "obstruction_formula_for_solutions": "H+tau*p²+sigma*A*p, tau,sigma in F2",
        "analytic_sufficiency": (
            "On a lift insert H=tau*p²+sigma*A*p in H(A*C+p³). The resulting "
            "terms A*C*p² and A*p⁴ are Sq¹(A*C*p) and Sq¹(A*p³), which pair "
            "to zero on an oriented five-manifold. Here Sq¹A=0 since a lifts "
            "to C4, and Sq¹C=0 since C has an integral lift. The term A²*C*p "
            "vanishes, and p⁵=Sq²(p³) pairs to zero by the spin Wu relation."
        ),
        "witnesses": {
            "parity_with_adjusted_connected_bundle": (
                "Y=RP³xS², p the RP³ generator, a=0, H=u of unit degree on S². "
                "Choose C or K as (h coefficient)*u+(p² coefficient)*p² to "
                "solve the extension obstruction using the indicated nonzero coefficient. "
                "The torsion class p² has an integral Bockstein lift, so these are "
                "realizable connected bundles. The anomaly pairs as u*p³=1."
            ),
            "parity": (
                "The same RP³xS² witness with C=K=0; the anomaly pairs as u*p³=1."
            ),
            "color": (
                "Y=S¹xS²xS², A the mod-two primitive circle class, T=p=0, "
                "H=u,C=v the two sphere classes. The anomaly pairs as A*u*v=1."
            ),
            "finite_Bockstein": (
                "Y=L(4,1)xS² with primitive C4 line, p=0, H=T,C=u. The reduction "
                "T of the generator of H²(L(4,1);Z)=C4 is nonzero and A*T pairs "
                "to one on the oriented three-dimensional lens by Poincare duality. "
                "Thus A*T*u pairs to one on Y."
            ),
        },
        "enumeration": results,
        "minimal_nontrivial_kernel_order": 2,
        "minimality": (
            "The identity extension leaves the inherited RP³xS² sign. Kernel order "
            "two is therefore minimal within ordinary central extensions."
        ),
    }


def mapping_torus_checks():
    """Evaluate automorphisms that force the closed relative partition to vanish."""
    # A monomial pairs to one when it is the product of the top classes
    # of all factors, with no repeat.
    def pair(monomial, top):
        return int(sorted(monomial) == sorted(top))

    first = pair(("time", "u", "v"), ("time", "u", "v"))
    second = pair(("x1", "time", "x4", "x2", "x3"),
                  ("time", "x1", "x2", "x3", "x4"))
    if (first, second) != (1, 1):
        raise ValueError("A mapping torus sign changed")
    return {
        "reason": (
            "Naturality makes a relative partition vector fixed by each automorphism "
            "of its background. The inverse anomaly line has holonomy -1 around "
            "either indicated automorphism, so its invariant vector is zero."
        ),
        "nontrivial_H": {
            "wall": "S²xS², with H=u,C=v,a=p=0 and K trivial",
            "gauge_data": "E_w=(line of c1=u-v)+1 and E_c=(line of c1=v)+1+1.",
            "automorphism": "Use a constant primitive C4_D gauge transformation.",
            "mapping_torus": "S¹_time x S² x S² with A=time and unchanged H,C,p.",
            "pairing": "integral(time*u*v)=1",
            "exponent_mod2": first,
            "relative_partition_forced_zero": True,
        },
        "nontrivial_Lambda": {
            "wall": "T⁴ with H=p=0, A=x1,C=x2*x3 and K trivial",
            "gauge_data": "E_w=L_C^-1+1 and E_c=L_C+1+1 with c1(L_C)=x2*x3.",
            "automorphism": (
                "Multiply the L_C^-1 summand of E_w by a circle-valued function "
                "with winding x4. Keep its complement, E_c and K fixed."
            ),
            "mapping_torus": (
                "Clutching gives c1(E_w)=-c1(E_c)+time*x4 up to the time orientation. "
                "The relation L2=K² det(E_w) det(E_c) therefore gives H=time*x4 "
                "while C,A,p stay fixed. The lift of the independent gauge data is "
                "an ordinary G bundle with the original relation."
            ),
            "pairing": "integral(x1*time*x4*x2*x3)=1",
            "exponent_mod2": second,
            "relative_partition_forced_zero": True,
        },
        "scope": (
            "These examples rule out a gauge-natural inverse relative theory with "
            "a nonzero scalar partition vector on every original split background."
        ),
    }


def build_wall_topological_lifts(v120):
    inherited = v120["reconstructed_wall_checks"]
    if (inherited["basic_split_fermion_character_after_reconstruction"]
            != "(-1)^<a_bar*h_bar*c1(E_c)_bar + p^3*h_bar,[Y]>"
            or inherited["split_witness_phase_after_reconstruction"] != "-1"):
        raise ValueError("The V120 reconstructed split wall character changed")
    examples = [
        ("S4_trivial", [1, 0, 0, 0, 1], False, False),
        ("T4_trivial", [1, 4, 6, 4, 1], False, False),
        ("S2_x_S2_color_automorphism", [1, 0, 2, 0, 1], True, False),
        ("T4_color_clutching", [1, 4, 6, 4, 1], False, True),
    ]
    values = {}
    for name, betti, has_H, has_Lambda in examples:
        root = square_root_sum(betti, has_H, has_Lambda)
        dual = dual_lift_sum(betti, has_Lambda, has_H)
        chi = sum((-1)**k*b for k, b in enumerate(betti))
        if dual != root*Fraction(2)**chi:
            raise ValueError("The root and dual normalizations disagree")
        values[name] = {"square_root": str(root), "dual": str(dual), "Euler_characteristic": chi}

    return {
        "V120_core_sha256": v120["core_sha256"],
        "inherited_anomaly": "(-1)^integral(H*Lambda), Lambda=A*C+p³",
        "square_root": {
            "background": "H=r2(c1(L2)), C=r2(c1(E_c)), A=r2(a), with p the original C2.",
            "field": "ell in C¹(M;F2), delta ell=H, gauge shifts ell -> ell+delta f.",
            "cochain_descent": "delta(ell*Lambda)=H*Lambda",
            "relative_partition": "Sum (-1)^integral(ell*Lambda) over the lift groupoid.",
            "automorphisms": "Each class has |H⁰(M;F2)| automorphisms over the fixed background.",
            "ordinary_extension": (
                "Use a square root of L2 at the wall. The mod-two Chern class of L2 "
                "is the sole lift obstruction; the independent C4 and C2 stay unchanged."
            ),
        },
        "dual": {
            "field": "B in C²(M;F2), delta B=Lambda, with one-form gauge and gauge-for-gauge shifts.",
            "cochain_descent": "delta(H*B)=H*Lambda",
            "relative_partition": "Sum (-1)^integral(H*B) over the two-groupoid of lifts.",
            "homotopy_cardinality": (
                "Classes form an H²(M;F2) torsor, with pi1=H¹(M;F2), pi2=H⁰(M;F2). "
                "A class contributes |H⁰|/|H¹| times its sign."
            ),
            "complementary_obstruction": (
                "The dual lift can exist with H nonzero. Its weighted partition still "
                "vanishes there by the middle-degree Poincare pairing."
            ),
        },
        "cochain_covariance": (
            "For H->H+delta gamma, Lambda->Lambda+delta beta, take ell->ell+gamma "
            "and B->B+beta. Either weighted lift sum changes by "
            "(-1)^integral(gamma*Lambda+H*beta+gamma*delta beta). "
            "The coboundary of this exponent is the change of H*Lambda."
        ),
        "exact_selection": (
            "Both sums vanish unless [H]=[Lambda]=0, by ordinary mod-two Poincare "
            "duality and character orthogonality over H¹ or H². Where both vanish, "
            "the two weights agree since delta(ell*B)=H*B+ell*Lambda. The magnitudes "
            "are |H¹|/|H⁰| and |H²||H⁰|/|H¹|, respectively. Their ratio is 2^chi(M)."
        ),
        "closed_wall_examples": values,
        "mapping_torus_checks": mapping_torus_checks(),
        "central_C2_classification": classify_central_extensions(),
        "scope": (
            "These finite relative theories match the displayed split wall inflow. "
            "They use the original horizontal bundles as backgrounds and can have "
            "vanishing partitions there. The individual nonsplit stratum lift and "
            "microscopic gluing to the bulk still require a construction."
        ),
    }
