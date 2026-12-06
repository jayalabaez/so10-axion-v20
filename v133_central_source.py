"""Test a tensor coupling to the frozen R connection at the V132 stabilizers."""

from fractions import Fraction
from itertools import product


def r_index(tensors, vectors):
    """Coefficients of lambda*r, p(vector)*r, h'^2*r and r², with r=c2(R)."""
    # A symplectic Majorana doublet has ch(R)/2 = 1-r/2+r²/24.
    # The ghost-subtracted six-dimensional gravitino has twist T_C-1.
    signed_rank = tensors-vectors-(6-1)
    signed_ch2_gauge = -9         # one SO11 adjoint, in p=sum x_i² units
    signed_ch2_lambda = -2        # -p1(T) from the gravitino twist
    index_ch2_lambda = signed_ch2_lambda-Fraction(signed_rank,12)
    return [-(index_ch2_lambda/2),-Fraction(signed_ch2_gauge,2),Fraction(0),
            Fraction(signed_rank,24)]


def gs_addition(gamma):
    """Terms in half the even-U square for deltaY=gamma*c2(R)."""
    x,y = gamma
    return [Fraction(x+y),Fraction(2*y-x,2),Fraction(-148*x-472*y,8),Fraction(x*y)]


def diagonal_residues(flavor_weights,r_weight):
    """The extra Cartan t rotates R and the three charged positive hyper halves."""
    mixed = sum(m*m for m in flavor_weights)-9*r_weight*r_weight
    # gamma here multiplies +t². At z00 h'=0 and Y=(6,0) modulo eight.
    rows = []
    for x,y in product(range(8),repeat=2):
        if (-x+2*y-mixed) % 8 == 0 and y % 4 == 0 and (6+x) % 4 == 0:
            rows.append({"gamma_mod8":[x,y],"remaining_transverse_charge":(6+x+2*y) % 8})
    return mixed,rows


def build_central_source(v83,v112,v113,v132):
    frozen = v83["smooth_bulk_cyclic_parent_audit"]["rotation_roots"]
    cent = v112["odd_rank_global_spin_condition"]["kernel_tangent_and_theta_phase_signs"]
    choice = v113["compact_classical_wall_lift"]["R_compensated_variant"]
    if (frozen["combined_rotation_fourth_power_mod2"] != [1]*5
            or frozen["V70_superfield_projector_reconstruction"]["R_half_angle_on_Phi_plus"] != "zeta^-1"
            or not all(a == b for a,b in cent) or choice["B_R_theta"] != "1"
            or v132["bulk_and_fibre"]["perturbative_calibration"]["matching_sign"] != "plus_b"):
        raise ValueError("the combined spin/R lift or the matter-selected GS sign changed")
    bare = v132["corrected_lens"]["ordinary_differential_period"]["primitive"]
    period = (Fraction(bare["chi_Y"])-Fraction(6,8)) % 1
    flavor = frozen["A3_hyperino_exponents_mod8"][:3]
    if flavor != [1,7,5]:
        raise ValueError("the positively labelled charged flavor weights have changed")
    mixed,diagonal = diagonal_residues(flavor,1)
    if (r_index(1,56) != [Fraction(-3,2),Fraction(9,2),0,Fraction(-5,2)]
            or mixed % 8 != 2 or {r["remaining_transverse_charge"] for r in diagonal} != {4}
            or str(period) != bare["chi_at_split_normal"]):
        raise ValueError("the index, descent or period check failed")
    # On all of the primitive lens-product spin double, Künneth reduces
    # the mixed u*v coefficient modulo 8, the v² coefficient modulo 8,
    # and u²=0. A possible 2-torsion sign of either root drops out of 6r.
    before = [12 % 8,6 % 8]
    shift = [(-12) % 8,(-6) % 8]
    return {
        "locked_patch":{
            "source_shift_in_units_of_c2_R":[6,0],
            "old_transverse_uv_v_squared":before,
            "added_uv_v_squared":shift,
            "residual_uv_v_squared":[(a+b)%8 for a,b in zip(before,shift)],
            "effective_definition":"Use Chi_new=3*(lambda(T plus R_ad)-p1(R_ad))-96h'^2 and Y1_new=Chi_new-2Y2. The combined Spin lift of T plus the oriented adjoint three-plane exists when w2(T)=w2(R_ad), including this marked square family. On separate lifts p1(R_ad)=-4c2(R), which gives Chi_new=Chi+6c2(R). Y2 is the effective V132 source. This defines the summed source directly even where the bare c2(R) would have no independent effective SU2 lift.",
            "identity_on_locked_family":"The parallel supercharge identifies the selected R root with the inverse half-normal root, up to a sign. R_ad is a real trivial line plus the normal plane up to complex conjugation. The Spin bundle N_real plus N_real has lambda=c1(N)^2 for the canonical doubled lift, by the weights on the universal U1. Additivity gives lambda(T plus R_ad)-p1(R_ad)=pi*lambda(Tbase). On S2 x L8 both pi*lambda(Tbase) and 96h'^2 vanish integrally. Thus Y_new + (2,-1)Y2=0 already on the effective marked family. A sign change in the individual lift has no effect on 6c2(R).",
            "split_period_turns":bare["chi_at_split_normal"],
            "old_primitive_period_turns":bare["chi_Y"],"new_primitive_period_turns":str(period),
            "smooth_WCS_change":"On the smooth pointed product benchmark the change of the ordinary even-U cross action is the cup of 6c2(R), pulled from the base, with Y2. Its fibre integral vanishes by pi!Y2=0 on the plus branch. The individual degree-four differential source on the primitive lens section does change.",
            "scope":"An additional quantized effective R coupling on flat locked backgrounds. It has zero curvature polynomial there and vanishes for trivial R. The integral Bianchi test alone supplies neither a microscopic coefficient nor an absolute orbifold WCS measure, nor a source-free response for every determinant and normal background.",
        },
        "independent_SU2_R_test":{
            "coefficient_order":["lambda*r","p*r","h'^2*r","r²"],
            "one_loop":[str(z) for z in r_index(1,56)],
            "proposed_GS_extra":[str(z) for z in gs_addition((6,0))],
            "unrestricted_pure_R_shift_can_match_all_coefficients":False,
            "derivation":"The hypers are R singlets as fermions. The tensorino and gauginos are symplectic Majorana doublets of opposite chirality. The opposite-chirality gravitino contributes ch(T_C)-1. Their signed rank is -60 and gauge ch2 is -9p. Multiplying by the spin Dirac genus gives ch2=-9p+3lambda in the signed R sector. The remaining (ch(R)/2-1)=-r/2+r²/24 gives the stated four coefficients.",
            "integral_obstruction":"For a free SU2 clutching instanton c2=1 on S4 the independent magnetic coefficient gamma is integral in U. The p*r term requires -gamma1+2gamma2=9, which forces gamma1 odd. Canceling the quarter-turn transverse charge by gamma*r alone requires gamma1+2gamma2=6 mod 8 since r restricts to -v². That forces gamma1 even. Also the required lambda*r coefficient -3/2 cannot equal the integer gamma1+gamma2. This diagnoses the freely gauged pure SU2_R model with fixed fields, not a general prohibition on a global R 't Hooft anomaly or composite R connection.",
        },
        "inherited_flavor_cartan_test":{
            "positive_charged_hyperino_weights_mod8":flavor,
            "R_weight_mod_sign":1,
            "twice_extra_p_t_squared_mod8":mixed % 8,
            "effective_possible_residues":diagonal,
            "complete_b_only_solution_for_integral_cartan_extension":False,
            "proof":"Choose an honest continuous Cartan on the cover, commuting with Spin11, restricting to the charged flavor phases of A and its R doublet. Along the t coordinate the required extra p*t² coefficient is (sum m_i²-9m_R²)/2. Odd weights have square one mod eight. For a source shift gamma*t² (a possible h'*t term vanishes at z00), gauge matching requires b.gamma=2 mod8. Effective degree-four descent at z00 requires gamma2 divisible by four because the inherited Y2=0 there. Consequently chi(gamma)=-b.gamma+4gamma2=6 mod8, so chi_new=4 mod8. Exact b-only balance would require zero. The remaining class is in the pullback image of effective degree-four classes and could be balanced by a separate effective magnetic coupling subject to additional tests.",
            "scope":"Necessary mixed-index and stabilizer conditions for a continuous lift including the existing charged hyper flavor. Higher flavor traces, neutral singlet permutations and mixed abelian couplings are not claimed matched. The mod-eight squared-weight check uses only the three charged vector hypers and the R gaugino. The later seven-quartet retuning acts on charged-under-U1 but Spin11-singlet spectators and cannot alter this mixed Spin11 term.",
        },
        "ordinary_embedded_currents":"At a pure fixed point the tangent representation has only one nontrivial real plane. An invariant ordinary string worldsheet has rank-four normal containing trivial directions, whose Euler class is zero on the point stabilizer. A finite sum cannot cover a four-dimensional fixed stratum by two-dimensional worldsheets. An integral current obtained by pushing a stabilizer Chern class along an entire fixed plane is a distinct magnetic mechanism requiring defect data.",
        "sources":["https://arxiv.org/abs/1408.5572","https://arxiv.org/abs/2008.04934",
                   "https://arxiv.org/abs/1808.01334"],
    }
