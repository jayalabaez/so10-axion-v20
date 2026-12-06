"""Exact smooth lens–four-manifold tests for the retuned D_R lift."""

from collections import Counter
from fractions import Fraction

import sympy as sp

import susy_v113_compact_wall_monodromy_audit as compact
import v116_smooth_dr_lens as smooth


A, h, s, d, ell = sp.symbols("A h s d ell")


def singlet_inventory(compact_lift, retune):
    """Keep the external bundle power while composing the finite characters."""
    inventory = Counter()
    phases = (1, sp.I, -1, -sp.I)
    changes = retune["changed_single_copies"]
    for row in compact_lift["flavor_checks"]["all_H267_block_rows"]:
        charge = row["charge_magnitude"]
        power = charge - 2*row["Rtilde_flavor_exponent_mod4"]
        old = compact.projectors.clean(
            compact.matrix(row["D_flavor_plus"]) * compact.scalar_power(compact.ZETA, power)
        )
        compact.require(old.is_diagonal(), "the old compensated weights are not diagonal")
        key = row["name"] or ("q0_four_orbit" if charge == 0 else None)
        shift = changes[key]["symplectic_shift_exponent"] if key in changes else 0
        for entry in old.diagonal():
            phase = phases.index(entry)
            inventory[(charge, phase)] += row["copies"] - bool(shift)
            if shift:
                inventory[(charge, (phase + shift) % 4)] += 1
    return inventory


def index_polynomials(inputs, compact_lift, retune, inventory):
    """Use ch_2 of the honest quotient bundles, without square-root choices."""
    frozen = smooth.charge_census(inputs, compact_lift)
    vector_charges = inputs["v91"]["quantized_scout"]["bulk_vector_charge_magnitudes"]
    compact.require(vector_charges == [6, 4, 6]
                    and sum(retune["hyper_weights"]) == 300, "the frozen charged hyper content changed")
    hyper = [0] * 4
    for (charge, phase), multiplicity in inventory.items():
        hyper[phase] += multiplicity * (A + sp.Rational(charge**2, 8)*h**2)
    for charge, shift in zip(vector_charges, frozen["H3_compensated_hyper_shifts"], strict=True):
        k = Fraction(charge, 2)
        scalar = A + k*k*h*h/2
        vector = 5*scalar + s*s/2 - d
        hyper[shift] += scalar
        hyper[(shift-1) % 4] += vector + k*h*s
        hyper[(shift+1) % 4] += vector - k*h*s
    # In the adjoint, 1∧(E⊕E*) gives odd characters; wedges of two E's have charge 2.
    vector_odd = 10*A + s*s - 2*d
    vector_two = 20*A + 4*s*s - 6*d
    difference = [sp.expand(vector_odd - hyper[1] - hyper[3]), sp.expand(vector_two - hyper[2])]
    compact.require(difference == [-16*A-70*h*h, -6*A-77*h*h+3*s*s-4*d]
                    and [sp.expand(value).coeff(A) for value in hyper] == retune["hyper_weights"],
                    "the retuned index polynomial changed")
    return difference


def circle_product(inputs, compact_lift, inventory, sources):
    """Detect the remaining linear holonomy by spin six-dimensional indices."""
    lam, c3, ind_line, ind_det = sp.symbols("lambda c3 ind_L ind_det")
    second = s*s/2-d
    third = s**3/6-s*d/2+c3/2

    def line_index(q):
        return (q*h)**3/6-lam*q*h/12

    def vector_index(q, sign):
        return 5*line_index(q) + q*h*second + sign*(third+(q*h)**2*s/2-lam*s/12)

    frozen = smooth.charge_census(inputs, compact_lift)
    vector_charges = inputs["v91"]["quantized_scout"]["bulk_vector_charge_magnitudes"]
    lifts = (0, 1, 2, -1)
    hyper_charged = 0
    for charge, phase in zip(vector_charges, frozen["H3_compensated_hyper_shifts"], strict=True):
        q, r = sp.Rational(charge, 2), lifts[phase]
        hyper_charged += r*line_index(q)+(r-1)*vector_index(q, 1)+(r+1)*vector_index(q, -1)
    hyper_singlets = sum(number*lifts[phase]*line_index(sp.Rational(charge, 2))
                         for (charge, phase), number in inventory.items())
    # ch_3(wedge^2 E) = ch_3(E)+s*ch_2(E) for rank five, and its ch_1 is 4s.
    vector = -2*vector_index(0, 1)-4*(third+s*second-lam*4*s/12)
    index = sp.expand(vector - hyper_charged - hyper_singlets)
    reduced = sp.expand(index.subs({lam*h: 2*h**3-12*ind_line, lam*s: 2*s**3-12*ind_det}))
    compact.require(
        index == sp.expand(-2*s**3+4*s*d+22*s*h**2-sp.Rational(7, 3)*h**3+lam*(s+sp.Rational(19, 6)*h))
        and reduced == -12*ind_det-38*ind_line+4*h**3+22*h**2*s+4*s*d,
        "the circle index reduction failed",
    )
    t1, t2 = map(sp.sympify, sources["inherited"]["linear_mixed_beta_shift"])
    z = sp.Symbol("z")
    compact.require(all(k % 4 == 0 for k in sp.Poly(t1.subs(s, h+2*z), h, z).coeffs())
                    and all(k % 2 == 0 for k in sp.Poly(t2.subs(s, h+2*z), h, z).coeffs()),
                    "the circle WCS shift changed parity")
    # On (S2)^3, h=x+y+z and I(L^q)=q^3. Recount the actual split lines.
    explicit_indices = {
        "vector": -2 - 2*8,
        "charged_hyper": 2*(2**3+4*3**3)-2*(4**3+4*3**3)-(3**3+4*2**3)+(1+4*2**3),
        "singlet_hyper": sum(number*lifts[phase]*(charge//2)**3
                             for (charge, phase), number in inventory.items()),
    }
    exact = explicit_indices["vector"]-explicit_indices["charged_hyper"]-explicit_indices["singlet_hyper"]
    compact.require(exact == 106 and exact % 4 == 2, "the independent circle flux recount changed")
    levels = sources["inherited"]["h_square_coefficient"]
    compact.require(all((6*k) % 4 == 0 for k in levels), "a mixed integral source can affect the witness")
    return {
        "category": "Ordinary Spin S1 x M6 with the same reduced Spin^c(11) continuous group on M6.",
        "raw_vector_minus_hyper_holonomy_weighted_index": str(index),
        "index_mod4": "2*(integral_M h^3 + Dirac_index_M(L2))",
        "frozen_WCS_on_circle_products": "The inherited shift is beta*(t1,t2), t1=0 mod4 and t2 even using s=h mod2. The baseline first component lambda_T-2*lambda_c-60*h^2 is even because w4=v4=0 on spin M6. Thus the relative exponent is 0.",
        "three_sphere_product_witness": {
            "background": "M=(S2)^3, h=s=x+y+z, E_w=L2+1, E_c=1^3, canonical Spin^c lift. lambda_T=lambda_c=0 and integral h^3=6.",
            "independent_line_index_recount": explicit_indices,
            "weighted_index": exact,
            "fermion_phase_on_primitive_circle": "-1",
            "any_integral_source_WCS_phase": "1",
            "alternative_pontryagin_sign_scope": "The no-refinement result uses the inherited connected source. The alternate sign has an odd second base coefficient and this refinement proof does not apply.",
        },
        "no_integral_degree_four_refinement_with_fixed_connected_source": "On BU1 x BC4 the admissible torsion source refinements are beta*h and beta^2. On the circle beta^2 vanishes as a differential character, the self-cup of the variation vanishes, and both baseline h^2 coefficients times integral h^3 are divisible by four. Hence every refinement gives phase +1 on this witness. No such refinement can cancel the retuned mixed anomaly on all ordinary smooth backgrounds.",
    }


def source_comparison(inputs):
    """Evaluate the WCS variation for the two recorded signs of p1(V)."""
    frozen = inputs["v103_route"]["locked_parity_quantum_boundary"]["ordinary_even_U_WCS_boundary"]["frozen_data"]
    b, a = frozen["b"], frozen["a"]
    c = [Fraction(coeff) for coeff in inputs["v91"]["quantized_scout"]["c"]]
    topo = inputs["v91"]["finite_G8_topology"]
    compact.require((b, a, c) == ([2, -1], [2, 2], [-472, -148])
                    and topo["fixed_connected_coefficient"] == "-b*lambda_c",
                    "the V91 source coefficients changed")
    rows = {}
    for sign in (-1, 1):
        tau = [ci/8 + sign*Fraction(bi, 2) for ci, bi in zip(c, b, strict=True)]
        pure = [2*sign*bi + ti for bi, ti in zip(b, tau, strict=True)]
        mixed = [sp.expand(-sign*bi*(s+h)+2*ti*h) for bi, ti in zip(b, tau, strict=True)]
        base = [-12*A + sign*bi*ell+ti*h*h for bi, ti in zip(b, tau, strict=True)]
        # On L^3_4, beta^2 denotes the flat differential square, of order four.
        # DeltaY_i=t_i*beta+k_i*beta^2. Only the indicated polarization survives.
        cross = sp.expand(pure[0]*base[1]+pure[1]*base[0])
        coefficient = sp.expand(mixed[0]*mixed[1]+cross)
        compact.require(
            all(term % 4 == 0 for term in sp.Poly(coefficient-h*h*coefficient.coeff(h, 2)
                                                  -s*s*coefficient.coeff(s, 2)).coeffs())
            and coefficient.coeff(h, 2) % 2 == coefficient.coeff(s, 2) % 2 == 0,
            "the inherited WCS term no longer vanishes by spin intersection parity",
        )
        rows["inherited" if sign == -1 else "alternate_pontryagin_sign"] = {
            "formula_in_pontryagin_coordinates": f"{sign}*b*p1(V)/2 + c*h^2/8",
            "lambda_c_coefficient": [sign*bi for bi in b],
            "h_square_coefficient": [int(value) for value in tau],
            "pure_beta_square_shift": [int(value) for value in pure],
            "linear_mixed_beta_shift": [str(value) for value in mixed],
            "polarization_with_base_coefficient": str(cross),
            "WCS_linking_coefficient": str(coefficient),
            "relative_exponent_mod1_on_products": "0",
        }
    compact.require([value % 4 for value in rows["inherited"]["h_square_coefficient"]]
                    == topo["new_scout_tau_mod4"], "the connected source fails its saved G8 restriction")
    correction = [h, s+2*h]
    actual = [bi*(s+h) + 2*(ci/8-Fraction(bi, 2))*h + ci_mixed
              for bi, ci, ci_mixed in zip(b, c, correction, strict=True)]
    z = sp.Symbol("z")
    compact.require(
        all(all(coef % 4 == 0 for coef in sp.Poly((value-h).subs(s, h+2*z), h, z).coeffs())
            for value in actual), "the proposed independent source does not reduce to (h,h)"
    )
    return rows, {
        "extra_integral_torsion_source": ["beta*h", "beta*(s+2*h)"],
        "effective_mixed_beta_shift_mod4": ["h", "h"],
        "product_action": "The product polarization is h^2 times the lens linking value of beta, up to orientation sign. Its exponent is h^2/4 mod 1 on spin M.",
        "constraint": "This is additional source data for an independent finite field and the reduced continuous group. It agrees on these products, with general mixed bordism and microscopic origin untested.",
    }


def build_mixed_smooth_products(inputs, compact_lift, retune):
    inventory = singlet_inventory(compact_lift, retune)
    odd, two = index_polynomials(inputs, compact_lift, retune, inventory)
    weights = []
    chars = (1, 0, -1, 0)
    den = (Fraction(-1, 2), Fraction(-1, 4), Fraction(-1, 2))
    for spin in (0, 2):
        weights.append([sum(value*(chars[j*(q+spin) % 4] - chars[j*spin % 4])
                            for j, value in enumerate(den, 1))/4 for q in range(4)])
    compact.require(weights == [[0, Fraction(3, 8), Fraction(1, 2), Fraction(3, 8)],
                               [0, Fraction(-1, 8), Fraction(-1, 2), Fraction(-1, 8)]],
                    "the two direct lens sums changed")
    phases = [sp.expand(row[1]*odd + row[2]*two) for row in weights]
    v = sp.Symbol("v")
    w = sp.Symbol("w")
    for phase in phases:
        # The polynomial is being evaluated on characteristic numbers, so h^2 and s^2
        # may separately be replaced by even integers.
        reduced = (phase-h*h/4).subs({h*h: 2*v, s*s: 2*w})
        compact.require(all(coeff.q == 1 for coeff in sp.Poly(reduced).coeffs()),
                        "the mixed fermion exponent fails the spin intersection test")
    sources, correction = source_comparison(inputs)
    # All line powers on S^2×S^2 admit the independent index formula I(L_(a,b))=a*b.
    # Recount from actual line weights instead of the aggregate ch_2 cancellation.
    witness_odd_index = 2 - (2*9 + (9+1+8*4)) - (9*9+1)
    witness_two_index = 8 - (8*9+16+4) - 16*4
    witness_phases = [phase.subs({A: 0, h*h: 2, s*s: 2, d: 0}) % 1 for phase in phases]
    compact.require((witness_odd_index, witness_two_index) == (-140, -148)
                    and witness_phases == [sp.Rational(1, 2)] * 2,
                    "the explicit flux witness failed")
    return {
        "category": "Smooth ordinary spin L^3(4;1,1) x M^4 with retuned independent D_R on the lens and a reduced connected Spin^c(11) gauge bundle pulled back from spin M; no claim of a frozen compact torus orbifold fibration.",
        "sources": {
            "SMW_halving_and_fixed_point": "Monnier–Moore, (2.18) and Appendix F.1, https://arxiv.org/abs/1808.01334",
            "even_U_product": "Monnier–Moore, (4.7) and (4.15), https://arxiv.org/abs/1808.01334",
        },
        "definitions": {"A": "A-hat index on M", "h": "c1(L2)", "s": "c1(E_w+E_c)",
                        "d": "c2(E_w+E_c)", "ell": "(p1(V)-h^2)/2", "beta": "c1 of the lens C4 line"},
        "sampled_spin_lifts": [0, 2],
        "lens_reduced_eta_character_weights": [[str(term) for term in row] for row in weights],
        "vector_minus_hyper_odd_index": str(odd),
        "vector_minus_hyper_charge_two_index": str(two),
        "fermion_exponents_before_mod_one": [str(value) for value in phases],
        "fermion_exponent_mod_one": "integral_M h^2/4",
        "unit_SU3_or_SU2_instanton_on_S4": {"fermion_exponent_mod1": "0", "fixed_WCS_exponent_mod1": "0"},
        "nonliftable_flux_witness": {
            "M": "S2 x S2 with h=s=u+v, E_w=L_(1,1)+1, E_c=1^3",
            "spin_c_lift": "The canonical lift of E_w+E_c has determinant L2=L_(1,1); rank-11 real bundle has w2=h mod2 !=0.",
            "odd_and_charge_two_index": [witness_odd_index, witness_two_index],
            "fermion_phase_both_spin_lifts": "-1", "inherited_WCS_phase": "1",
        },
        "ordinary_U_source_comparison": sources,
        "candidate_independent_mixed_source": correction,
        "circle_product_and_global_refinement_obstruction": circle_product(inputs, compact_lift, inventory, sources),
        "fixed_WCS_torsion_argument": "The gauge projection sends E to E tensor rho^-1 and h to h+beta. Integral lambda_c shifts by -(s+h)*beta+2*beta^2; this is computed on free cocharacters before restriction. For each source the standard even-U relative response leaves t1*t2*beta^2 and the polarization of the pure beta^2 shift with the base characteristic. Other terms vanish by bidegree and the flat product rule.",
    }
