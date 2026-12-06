"""Consequences of calibrating the sign of the ordinary Spin(11) term."""

from fractions import Fraction
from itertools import product

import sympy as sp

from v130_compensated_lens_operator import round_lens_xi
from v131_smooth_source import integral_sources, lens_sources


def mixed_character(weak_degree, color_degree, vacuum_sphere_flux, vacuum_deck_weight):
    """Unit external determinant before adding any horizontal torsion."""
    # A colour line of degree n also receives the frozen translation sign d.
    planes = [(weak_degree,0,0), (0,0,0), (color_degree,0,1), (0,0,1), (0,0,1)]
    k = (vacuum_sphere_flux,vacuum_deck_weight,0)
    return integral_sources(planes,k,(-2,1),(-58,-19))


def gravitational_period(order, root_charge):
    """Ordinary smooth differential periods on the round, bounding-spin lens section."""
    if order % 8 or 8*root_charge % order:
        raise ValueError("expected an order-eight-liftable character on a lens of order 8m")
    # APS with the same Chern-root convention as the sphere-times-lens test:
    # xi(D) = -integral p1/24 modulo Z, hence lambda(T) has period -12 xi.
    gravity = -12*round_lens_xi(order,0) % 1
    normal = Fraction(6*root_charge**2,order) % 1
    return {"lambda_TL":str(gravity), "chi_Y":str((3*gravity+normal) % 1),
            "chi_at_split_normal":str(3*gravity % 1), "relative_to_split":str(normal)}


def characteristic_number_probes():
    # Compare gauge-dependent parts after subtracting trivial Spin(11)
    # background with the same tangent and abelian fields on each manifold.
    def evaluate(lambda_p, h_square_p, p_square):
        matter = Fraction(lambda_p,2)+11*h_square_p-Fraction(p_square,2)
        inherited = -Fraction(lambda_p,2)-11*h_square_p-Fraction(p_square,2)
        return {"integrals_lambda_p_h_squared_p_p_squared":[lambda_p,h_square_p,p_square],
                "charged_fermion_minus_trivial":str(matter), "plus_b":str(matter),
                "minus_b":str(inherited)}
    return {"four_spheres_product":evaluate(0,64,0), "K3_times_two_spheres":evaluate(-192,0,0),
            "bundles": "On (S2)^4 choose a vector plane of Euler class 2(A+B) and h=2(C+D), all other planes trivial. On K3 x S2 x S2 choose Euler class 2(A+B) on the spheres and h=0. The K3 has integral lambda=-24. Both are genuine spin gauge bundles with an allowed even external determinant."}


def ordinary_finite_shift(v117,v120):
    rho,s,h,p,lam,ell,z = sp.symbols("rho s h p lam ell z")
    # rho is a flat C4 differential Chern class. Compute first in
    # the integral polynomial ring, before using spin-seven divisibility.
    def difference(gauge,det):
        return gauge*(lam+22*det**2)
    changed = difference(p-2*s*rho+5*rho**2,h+rho)-difference(p,h)
    pure = rho**2*lam+2*rho**4
    remainder = sp.Poly((changed-pure).subs({p:h**2+2*ell,lam:2*z}),rho,s,h,ell,z)
    if any(c % 4 or monomial[0] == 0 for monomial,c in remainder.terms()):
        raise ValueError("the change of finite anomaly retains an additional term")
    group = v117["ordinary_spin_C4_bordism"]
    if (group["group_invariant_factors"] != [2,32] or group["order_two_generator"] != "B-25A"
            or v120["determinant_reduction"]["inherited_even_U"]["relative_phase"] != "1"):
        raise ValueError("the finite relative comparison requires the V117 and V120 conventions")
    return {
        "remaining_relative_cup": "rho² lambda + 2 rho⁴",
        "both_primitive_lens_turns": ["0","0"],
        "proof": "The difference of the two ordinary hyperbolic actions is p(lambda+22h²). On the compensated D_R twist subtract its value at (p,h) from its value at (p-2s rho+5rho²,h+rho). Terms divisible by four after factoring the order-four flat rho vanish. In the remaining characteristic classes use p=h²+2ell and lambda=0 mod two on a closed spin seven-manifold by Wu. The only residual character is rho² lambda+2rho⁴. On both V117 primitive L7(4) spin generators lambda=2c1(rho)² and the value vanishes. These two generate the ordinary spin bordism group of BC4, so it vanishes identically. The argument for divisibility uses the integral class of lambda after factoring the flat character.",
        "scope": "The normalized ordinary finite-twist comparison, with the same D_R gauge projection and parity acting trivially on vector and external determinant characteristics. V120's ordinary reconstructed cancellation survives this branch change in that domain. Absolute tensor phases, arbitrary extra gauge twists and orbifold equivariant anomalies need separate comparisons.",
    }


def build_corrected_lens_current(v119,v130,v131):
    frozen = v119["tensor_lattice_and_tadpole_constraints"]["fixed_continuous_factorization"]["embeddings"]["even_U"]
    signs = frozen["source_signs"]
    if (signs["plus_b"]["h_square_coefficient"] != [-58,-19] or frozen["b"] != [2,-1]
            or v131["complete_smooth_string_phase"]["unit_level"]["weak_determinant"]["total_turns_mod_one"] != "1/2"):
        raise ValueError("the inherited tensor coefficients or V131 reference changed")
    expected = [[4,0,0,0],[6,1,0,0]]
    for a,eps in product(range(4),range(2)):
        if lens_sources(1,a,(-2,1),(-58,-19),eps)["Y"] != expected:
            raise ValueError("the corrected mixed current depends on a horizontal sign")
    control = mixed_character(0,1,0,0)
    if control["Y"] != [[0]*4,[0]*4]:
        raise ValueError("the proposed integral-source-free control carries charge")
    phases = {}
    for label,row in v130["quotient_atlas_comparison"]["sectors"].items():
        level = -row["sum_Q_levels"]
        # Oppositely oriented lens sheets at z11 and z00. Their determinant
        # charges are 6 and 2 for the external line and both zero for det Ew.
        phases[label] = {"external_determinant":str(Fraction(level*(6-2),8) % 1),
                         "weak_determinant":"0", "raw_reference":row["raw_Q_turns"]}
        if phases[label]["external_determinant"] != row["raw_Q_turns"]:
            raise ValueError("the external determinant no longer matches the benchmark")
    return {
        "independent_compact_sign_tests":characteristic_number_probes(),
        "smooth_Y_in_V131_coordinates":expected,
        "smooth_current": "Y1=4fu and Y2=6fu+fd. W_b=f(E11-E00)=Y2 on the smooth primitive lens, so the two tensor Bianchi equations hold with b alone. All four independent horizontal tags give the same integral source.",
        "universal_projected_source": "Yplus=Yminus+b p1(V). For the V130 pointed torus, p1(V) has three d² terms from the color planes, plus basic terms and mixed basic terms times d. Thus pi!p1(V)=pi!d²=2N. As b2=-1 the corrected pi!Y2 is zero. The first differential source stays pulled back because its change is twice p1(V); the smooth even-U cross phase remains +1 by the projection formula.",
        "smooth_phase_on_complete_current":phases,
        "source_free_counterexample":{
            "integral_results":control, "Q_unit_determinant_turns":str(Fraction(2**2,8)),
            "background": "Use the same pointed torus, primitive deck and Wilson translations on L8 x S2. Put the unit sphere flux on one color plane, use trivial weak planes and choose the independent basic vacuum line on the lens with charge -1 to compensate the frozen +1 deck charge. The resulting vacuum line is trivial up to the translation sign. This changes the connected gauge background relative to V129; its fermion eta was not assumed to be the V129 benchmark.",
            "proof": "c2(E)=d² and h'=f+d up to the chosen basic presentation, lambda=0 integrally, ell=-d², and 2d=0. Both integral sources vanish. The basic determinant has unit sphere flux, so its cup with N² has period 4/8. Extra flat factors pulled back solely from the lens leave that evaluation unchanged by dimension.",
            "interpretation": "Integral charge cancellation no longer forces agreement of the two raw reference options on the larger marked family. Any mechanism depending solely on a mandatory balancing string current can take W=0 here. The full absolute fixed-stratum action could supply an independent phase.",
        },
        "ordinary_differential_period":{
            "primitive":gravitational_period(8,1),
            "argument": "For either tensor sign chi(Y)=3 lambda(TX)-96 h'^2. On this product sphere times lens-torus family the latter multiple vanishes as a differential character; its non-sphere factors are eight-torsion. At an origin lens section with the product metric lambda(TX)=lambda(TL)+2 M². Positive linking gives the period of M². APS fixes the tangent term in the round orientation. On L(8m,1) with C8 root of weight mj the period is 3/(8m)+6(mj)^2/(8m) modulo one.",
            "meaning": "An integral characteristic can vanish while its differential refinement has nonzero holonomy. A geometric tensor trivialization may carry a three-form with the indicated period. This phase measures the ordinary characteristic on the stated cycle; it is not a further obstruction to an integral source-free background.",
        },
    }
