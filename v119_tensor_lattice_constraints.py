"""Check lattice changes and source-free smooth tests of the frozen tensor data."""

from fractions import Fraction

import sympy as sp

from susy_v113_compact_wall_monodromy_audit import require


def lattice_embeddings(inputs, smooth):
    """Transport the continuous anomaly vectors without changing their Gram matrix."""
    frozen = inputs["v103_route"]["locked_parity_quantum_boundary"]["ordinary_even_U_WCS_boundary"]["frozen_data"]
    scout = inputs["v91"]["quantized_scout"]
    require(scout["H_V_T"] == [300, 56, 1]
            and frozen["lattice"] == "U with Omega=[[0,1],[1,0]]",
            "the rank or the inherited tensor pairing changed")
    a, b, c = (sp.Matrix(items) for items in (frozen["a"], frozen["b"], [int(x) for x in scout["c"]]))
    even = sp.Matrix([[0, 1], [1, 0]])
    odd = sp.diag(1, -1)
    half = sp.Rational(1, 2)
    transport = sp.Matrix([[half, 1], [-half, 1]])
    require(a == sp.Matrix([2, 2]) and b == sp.Matrix([2, -1]) and c == sp.Matrix([-472, -148])
            and transport.T*odd*transport == even, "the inherited lattice vectors changed")
    original = sp.Matrix.hstack(a, b, c)
    moved = transport*original
    gram = original.T*even*original
    require(gram == moved.T*odd*moved and moved == sp.Matrix([[3, 0, -384], [1, -2, 88]])
            and all(int(value) % 2 == 1 for value in moved[:, 0]),
            "the transported odd-lattice vectors fail characteristic integrality")
    require(smooth["ordinary_U_source_comparison"]["inherited"]["h_square_coefficient"] == [-60, -18],
            "the inherited connected coefficient has changed")
    rows = {}
    for label, form, vectors in (("even_U", even, original), ("odd_I11", odd, moved)):
        aa, bb, cc = (vectors[:, i] for i in range(3))
        # The cocharacter generators are (e_i,1/2), i=1..5, and (0,1).
        cochar_tests = [bb+cc/4, cc/4, cc/2, cc]
        require(all(value.is_integer is True for vector in cochar_tests for value in vector)
                and all(value % 2 == 0 for vector in (cochar_tests[0], cochar_tests[-1]) for value in vector),
                "connected Spin^c source fails the cocharacter test")
        signs = {}
        for sign in (-1, 1):
            tau = cc/8 + sign*bb/2
            t1, t2 = sp.symbols("t1 t2")
            cross = (tau.T*form*sp.Matrix([t1, t2]))[0]*sp.Rational(6, 4)
            integral = all(value.is_integer for value in sp.Poly(cross, t1, t2).coeffs())
            signs["minus_b" if sign == -1 else "plus_b"] = {
                "h_square_coefficient": [int(value) for value in tau],
                "three_sphere_circle_WCS_cross_exponent": str(sp.expand(cross)),
                "all_integral_refinements_give_trivial_phase_on_three_sphere_circle": integral,
            }
        require(signs["minus_b"]["all_integral_refinements_give_trivial_phase_on_three_sphere_circle"],
                "the inherited three-sphere comparison changed")
        rows[label] = {"a": list(map(int, aa)), "b": list(map(int, bb)), "c": list(map(int, cc)),
                       "cocharacter_vector_patterns": [list(map(int, vector)) for vector in cochar_tests],
                       "source_signs": signs}
    require(not rows["even_U"]["source_signs"]["plus_b"]["all_integral_refinements_give_trivial_phase_on_three_sphere_circle"]
            and rows["odd_I11"]["source_signs"]["plus_b"]["all_integral_refinements_give_trivial_phase_on_three_sphere_circle"],
            "the alternate sign comparison changed")
    return {
        "embeddings": rows,
        "rational_U_to_I11_isometry": [["1/2", "1"], ["-1/2", "1"]],
        "preserved_Gram_abc": [[int(entry) for entry in row] for row in gram.tolist()],
        "exhaustion_scope": "The rank-two integral unimodular lattices of signature (1,1) are U and I_1,1. On I_1,1, characteristic a of norm 8 has entries ±3,±1, and integral b of norm −4 has entries 0,±2. Their pairing fixes the relative sign and c is unique. In U the original a,b fix c and span the rational plane. The comparison keeps all local factorization pairings and T=1.",
    }


def orbit_charge_congruence(inputs):
    """Test changing the continuous charges of whole spectator four-orbits."""
    scout = inputs["v91"]["quantized_scout"]
    require(scout["bulk_vector_charge_magnitudes"] == [6, 4, 6],
            "the frozen H3 charges changed")
    fixed = [6]*22 + [4]*11 + [2]*3 + [4]*3 + [6]*3 + [8]*2
    d2, d4 = (sum(q**p for q in fixed) for p in (2, 4))
    n, m = sp.symbols("n m", integer=True)
    c1, c2 = 8*m-176, 4*m
    d2_total, d4_total = -12*(c1+c2), 6*c1*c2
    moment = sp.expand((d4_total-d4-4*(d2_total-d2))/64)
    even_moment = sp.expand(moment.subs(m, 2*n+1))
    require((d2, d4) == (1264, 44224)
            and moment == 3*m*m-57*m-744
            and [int(moment.subs(m, k)) % 12 for k in range(4)] == [0, 6, 6, 0]
            and even_moment == 12*n*n-102*n-798,
            "the orbit charge-count congruence changed")
    sample_m = -36
    orbits = (36, 0, 3, 5, 20)
    require(sum(orbits) == 64
            and sum(k*k*count for k, count in enumerate(orbits)) == 53-9*sample_m
            and sum(k**4*count for k, count in enumerate(orbits)) == 3*sample_m**2-66*sample_m-691,
            "the alternate odd-lattice charge-count scout changed")
    # h²=36 times an integral generator ensures all source and Spin characteristic
    # coefficients below are integral for arbitrary m, including the odd-only branches.
    cubic = 36
    tangent_half = 7-sp.Rational(2, 3)*m
    ll_minus, ll_plus = (m-45)/6, (39-m)/6
    p1_eval = sp.expand(2*cubic*tangent_half)
    ind = sp.expand((2-tangent_half)*cubic/12)
    tau_minus = sp.Matrix([m-22, (m+1)/2])
    tau_plus = sp.Matrix([m-20, (m-1)/2])
    require(p1_eval == 504-48*m and ind == 2*m-15
            and sp.expand(cubic*ll_minus) == 6*m-270 and sp.expand(cubic*ll_plus) == 234-6*m,
            "the family of zero-tadpole characteristic data changed")
    gravity, gauge = sp.Matrix([1, 1]), sp.Matrix([2, -1])
    require(tangent_half*gravity-ll_minus*gauge+tau_minus == sp.zeros(2, 1)
            and tangent_half*gravity+ll_plus*gauge+tau_plus == sp.zeros(2, 1),
            "the family does not have zero source in both conventions")
    return {
        "fixed_H3_and_selected_mode_moments_D2_D4": [d2, d4],
        "candidate_c_U_coordinates": [str(c1), str(c2)],
        "c_source_integrality": "b·c=176 gives c1=2c2−176. U integrality requires c2=4 mod8, equivalently odd m. On I_1,1 integrality permits every c2 divisible by 4. The odd-lattice condition is weaker before imposing the spectator moments.",
        "spectator_moment_polynomial": str(moment),
        "divisibility_proof": "Each complete spectator orbit of external charge 2k contains four hypermultiplets, so (D4−D4_fixed−4(D2−D2_fixed))/64 is a sum of k^4−k^2, divisible by 12. Substituting factorization forces m=0 or3 mod4. On U this means m=3 mod4 (n odd when m=2n+1). Odd I_1,1 alone permits m=0 mod4.",
        "inherited_tau_U": ["m-22", "(m+1)/2"],
        "inherited_tau_I11": ["m-11", "12"],
        "odd_only_moment_scout": {
            "m": sample_m, "orbit_counts_at_q0_q2_q4_q6_q8": list(orbits), "odd_h_square_coefficient": [-47, 12],
            "scope": "An arithmetic count with altered continuous moments. It is not installed as a new space-group representation.",
        },
        "zero_tadpole_family": {
            "h_cube": cubic,
            "p1_times_h": str(p1_eval),
            "lambda_c_over_h_square_minus_sign": str(ll_minus),
            "lambda_c_over_h_square_plus_sign": str(ll_plus),
            "Dirac_index_of_L2": str(ind),
            "proof": "For each m, realize the displayed characteristic numbers on the rank-one Wall spin manifold with b3=4. Existence follows since 504−48m−4·36 is divisible by 24. The SU3 block supplies c2=−λ_c since c1(E)=h; both signs give Y0=0. On S¹×M6 the weighted fermion index is 2(h³+index(L2))=2 mod4. Whole even-charge orbit changes affect that index only by multiples of four if the finite character multiplicities are equal along each four-orbit translation cycle. Thus with the fixed H3 and selected-mode characters the minus sign survives even the odd-only continuous charge reassignments. The zero-source WCS relative phase is one.",
        },
        "scope": "This uses the inherited connected H3 and 11-mode sector and whole-orbit spectator retunes. It does not classify simultaneous changes to the finite phases of the selected fields or to the tensor action.",
    }


def tadpole_and_ordinary_quadratics(embeddings, v118):
    """Distinguish a sourced test, a source-free one, and ordinary refinements."""
    smooth = v118["retuned_smooth_D_R_gauge_products"]
    circle = smooth["circle_product_and_global_refinement_obstruction"]
    parity = v118["joint_finite_lens_tests"]["spin_lens_restrictions"]["C2_Klein_diagonal"]
    require(circle["three_sphere_product_witness"]["weighted_index"] == 106
            and [row["P265_axis_exponent_mod1"] for row in parity] == ["9/16", "7/16"]
            and [row["bare_exponent_mod1"] for row in parity] == ["13/16", "3/16"],
            "a bound smooth witness changed")
    roots = [Fraction(k, 4) for k in range(4)]
    require(all(Fraction(row[key]) not in roots for row in parity
                for key in ("P265_axis_exponent_mod1", "bare_exponent_mod1")),
            "a linking quadratic refinement could now match the parity witness")
    lam, h, s, d = sp.symbols("lam h s d")
    index = sp.sympify(circle["raw_vector_minus_hyper_holonomy_weighted_index"].replace("lambda", "lam"))
    details = {}
    for sign, ell in ((-1, -14), (1, 13)):
        values = []
        for data in embeddings["embeddings"].values():
            a, b = sp.Matrix(data["a"]), sp.Matrix(data["b"])
            tau = sp.Matrix(data["source_signs"]["minus_b" if sign == -1 else "plus_b"]["h_square_coefficient"])
            values.append(16*a+sign*ell*b+tau)
        coefficient = sp.expand(index.subs({s: h, d: -ell*h*h, lam: 32*h*h})).coeff(h, 3)
        weighted = 2*coefficient
        require(all(vector == sp.zeros(2, 1) for vector in values) and weighted % 4 == 2,
                "the zero-source gauge test changed")
        details["minus_b" if sign == -1 else "plus_b"] = {
            "tangent_lambda_coefficient_of_h_square": 32,
            "gauge_lambda_c_coefficient_of_h_square": ell,
            "SU3_c2_coefficient_of_h_square": -ell,
            "Y0_topological_class": [0, 0],
            "weighted_index": int(weighted),
            "relative_fermion_phase": "-1",
            "usual_WCS_relative_phase": "1",
        }
    k = sp.Symbol("k", integer=True)
    require(all((128*j-8*j**3) % 24 == 0 for j in range(24))
            and sp.factor(128*k-8*k**3) == -8*k*(k-4)*(k+4),
            "the spin six-manifold realization congruence changed")
    return {
        "RP7_source_free_checks": {
            "round_gravity": "On round RP7 the Pontryagin curvature form vanishes. For either spin lift, λ_T is 0 in H4=Z/2 (the four stable complex tangent weights give half their sum of squares, even).",
            "gauge_source": "P is pure H267, so its ordinary gauge projection is trivial. The D_R²P side has determinant sign and λ_c=2β²=0, with β of order two. The inherited h² coefficients on both lattices are even, so these sources are topologically zero and the natural flat differential lift is zero since H³(RP7;R)=0.",
            "possible_ordinary_quadratic_values": list(map(str, roots)),
            "proof": "An ordinary normalized torsion quadratic refinement on H4(RP7;Λ) has bilinear linking of denominator two. The identity q(2x)=2q(x)+b(x,x)=0 implies 4q(x)=0. Its relative shift adds a half-integral linking term. Therefore neither the pure parity nor the bare Klein-diagonal sixteenth-integral phases fit. A mixed-only Klein quarter phase might fit a nonstandard refinement, so this conclusion uses the full bare restriction.",
        },
        "three_sphere_tadpole_comparison": {
            "Y0_U_minus_b": "(-60,-18) h² is nonzero on (S²)^3",
            "normalization": "Use Bianchi [Y0]+PD[worldsheet charge]=0.",
            "required_charge_on_each_of_three_factor_spheres": {
                label: [-2*entry for entry in data["source_signs"]["minus_b"]["h_square_coefficient"]]
                for label, data in embeddings["embeddings"].items()
            },
            "ordinary_string_inflow": "Three disjoint factor spheres can represent the tadpole, each with trivial normal and ∫h=1. A shift ΔY=t β h gives sum of worldsheet coupling Q·t/4 = −6 τ·t/4, integral. Ordinary charge-proportional inflow alone supplies no compensating phase on this representative. No existence or intrinsic anomaly of the physical strings is asserted.",
        },
        "zero_tadpole_circle_witness": {
            "manifold": "S¹ times the Wall spin M6 with torsion-free cohomology, H²=Zh, ∫h³=2, ∫p1(T)h=128 and b3=4. Wall's congruence holds for every kh. The zero Euler characteristic gives a nonzero tangent field, which together with the circle tangent frames two normals.",
            "gauge_bundle": "Take E_w=L2+1 with c1(L2)=h and choose E_c an SU3 bundle with the displayed c2. The c2 map BSU3→K(Z,4) is 6-connected, so this class lifts on a 6-complex. The canonical Spin^c lift of the sum has c1(det)=h and λ_c=−c2(E_c).",
            "branches": details,
            "tadpole_and_response_scope": "The connected source has zero integral characteristic class, and β, pulled from S¹ with primitive C4 holonomy, has zero integral class. Thus the characteristic tensor tadpole vanishes without strings. The differential flat shift βh has product zero with the reference characteristic class and with itself (the circle has no integral c1(β)); standard WCS gives no relative phase. This checks the ordinary smooth class with its framing, and does not establish a frozen torus fibration or a microscopic solution.",
        },
        "primary_sources": [
            "https://doi.org/10.1007/BF01389738",
            "https://arxiv.org/abs/1711.04777",
            "https://arxiv.org/abs/1808.01334",
            "https://arxiv.org/abs/1608.05894",
        ],
    }


def build_tensor_lattice_constraints(inputs, v118):
    """Return exact lattice and tadpole obstructions bound to V91 and V118."""
    embeddings = lattice_embeddings(inputs, v118["retuned_smooth_D_R_gauge_products"])
    return {
        "fixed_continuous_factorization": embeddings,
        "whole_orbit_charge_congruence": orbit_charge_congruence(inputs),
        **tadpole_and_ordinary_quadratics(embeddings, v118),
    }
