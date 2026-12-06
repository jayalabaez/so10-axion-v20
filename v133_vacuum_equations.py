"""Vacuum strata and the determinant-normal sign on a Higgs defect."""

from fractions import Fraction
from itertools import combinations, product
from math import gcd

import sympy as sp


FIELDS = ("Phi_+", "Phi_-", "B0", "X", "Xbar")
CHARGES = ((4,0), (-4,0), (2,0), (3,1), (-3,-1))


def vacuum_stratum(v8_nonzero, vB_nonzero, vX_nonzero):
    """Nonzero coordinates forced by F_driver=0 and the two canonical D equations."""
    # D_X forces |X|=|Xbar|. When Phi_- B0²=0, B0 cannot be nonzero:
    # that would set Phi_-=0 and leave a strictly positive external D term.
    nonzero = (v8_nonzero, v8_nonzero or vB_nonzero, vB_nonzero, vX_nonzero, vX_nonzero)
    rows = [q for q,on in zip(CHARGES,nonzero,strict=True) if on]
    entries = gcd(*(abs(k) for row in rows for k in row))
    minors = gcd(*(abs(a*d-b*c) for (a,b),(c,d) in combinations(rows,2)))
    if minors:
        factors = [entries, minors//entries]
    elif entries:
        factors = [entries]
    else:
        factors = []
    # The mass entries a~B0 and M,mu~Phi_- B0 share a nonzero chamber.
    return {
        "nonzero_VEVs":[name for name,on in zip(FIELDS,nonzero,strict=True) if on],
        "unbroken_abelian_dimension":2-len(factors),
        "finite_stabilizer_invariant_factors":[v for v in factors if v>1],
        "doublet_matrix_rank":2 if vB_nonzero else 0,
        "localized_triplet_mass_nonzero":bool(vB_nonzero),
        "nine_S_mass_rank":9 if nonzero[1] else 0,
    }


def packet_moments(sign):
    """Four left chiral multiplets; (determinant weight, flat normal weight)."""
    if sign not in (-1,1):
        raise ValueError("unit sign required")
    weights = [(sign,1), (sign,-1), (-sign,0), (-sign,0)]
    c,n,lam = sp.symbols("c n lambda")
    density = sp.expand(sum((a*c+b*n)**3/6-(a*c+b*n)*lam/12 for a,b in weights))
    spurion_weights = [-2*sign,2*sign]
    if density != sign*c*n**2 or any(2*weights[i][0]+spurion_weights[i//2] for i in (0,2)):
        raise ValueError("wall mass or mixed index inconsistent")
    return {"weights":[list(w) for w in weights], "degree_six_index":str(density),
            "mass_factors_in_pair_order":(["Phi_- B0/Mstar","B0"] if sign==1
                                          else ["B0","Phi_- B0/Mstar"])}


def spin_defect_proof():
    # For total degree five in the spin AHSS of BU1 x BU1 the sole entry
    # is E²(4,1). Use monomials c², cn, n² and the dual of Sq².
    incoming = sp.Matrix([[0,0,0,0],[0,1,1,0],[0,0,0,0]])
    outgoing = sp.Matrix([[1,0,0],[0,0,1]])
    if outgoing*incoming != sp.zeros(2,4) or incoming.rank()+outgoing.rank()!=3:
        raise ValueError("spin filling test failed in degree five")
    return {
        "E2_4_1_dimension":3,
        "incoming_d2_rows":[list(map(int,row)) for row in incoming.tolist()],
        "outgoing_d2_rows":[list(map(int,row)) for row in outgoing.tolist()],
        "spin_bordism_BU1_squared_degree_five":0,
        "identity": "On a closed spin Y^5 with determinant L, flat plane N and transverse B0 in L², let Z be its oriented zero set. The root L gives its real normal rank-two bundle a spin structure, inducing spin on Z. Then xi_Z(N)-xi_Z(1)=integral_Y c(L) c(N)^2 modulo one in differential cohomology.",
        "filling": "The spin AHSS for BU(1)^2 has only H4(-;F2) in total degree five. The dual Sq² at d2 sends the two diagonal basis elements out and the mixed basis element in. Extend the lines over a spin six-filling and extend B0 smoothly with a transverse zero set D relative to the boundary. Its normal is L²; D is spin with the specified boundary Z. APS gives half the integral over D of the square of the normalized curvature of N. Since N is flat on Y, this square is a relative form; pairing it with D, whose relative dual is 2c1(L), yields the differential cup on Y. The rank subtraction removes the gravitational term. Connections and collars can be chosen product near the boundary.",
        "on_a_flat_normal_root": "For N=2M, the sheet eta is the ordinary flat cup 2 M². Twice the change under M→M+Lambda for a flat sign Lambda is zero by bilinearity. Multiplication by the site level and inversion give a relative counterterm for the raw mixed reference.",
        "on_the_vacuum": "If B0 never vanishes, Z is empty. On the liftable family there is also a direct proof: c(L) N²=(4c(L)) M² and M² is flat, while 4c1(L)=0 as an integral characteristic. The result needs no parallel-connection assumption on B0.",
        "scope": "The normal reference N is flat and is specified on the marked spin base. A curved or unmarked six-dimensional orbifold requires its own descent and source theory.",
    }


def build_vacuum_equations(v90,v112,v116,v130,v132):
    data = v90["charged_neutral_and_compensator_repair"]
    registry = data["operator_charge_registry"]
    rigid = v112["rigid_zero_mode_vacuum"]
    if ([registry[n]["U1_8"] for n in FIELDS] != [8,-8,4,6,-6]
            or [registry[n]["U1_X"] for n in FIELDS] != [0,0,0,10,-10]
            or any(registry[n]["Z4R"] for n in FIELDS)
            or data["vacuum"]["F_flat_relations"] != ["Phi+ Phi-=v8^2","Phi- B0^2/M*=vB^2","X Xbar=vX^2"]
            or rigid["driver_Jacobian_rank"] != 3 or rigid["singlet_mass_rank"] != 9
            or v116["rigid_vortex_numerical_witness"]["charge_matrix"] != [list(r) for r in CHARGES]):
        raise ValueError("the driver slice, charges or nonzero mass data changed")
    magnetic = v132["effective_string_phase"]["geometric_magnetic_source_test"]
    if (magnetic["required_transverse_current_at_z00"] != 2
            or magnetic["ordinary_quarter_turn_pullback_image_in_Z8"] != [0,4]):
        raise ValueError("the magnetic obstruction changed")
    wall_vevs = [r for r in v90["localized_isotropy_characters"]["phase_rows"]
                 if r["field"] in ("X_+10","Xbar_-10")]
    if len(wall_vevs)!=2 or any(r["local_phase_sum_mod8"] for r in wall_vevs):
        raise ValueError("z00 term does not admit the assumed local scalar values")
    strata = {"".join(str(int(i)) for i in key): vacuum_stratum(*key)
              for key in product((False,True),repeat=3)}
    level_rows = {}
    for label,row in v130["quotient_atlas_comparison"]["sectors"].items():
        level = row["sum_Q_levels"]
        unit = Fraction(4,8)
        # The V132 source-free control includes a unit sphere
        # determinant; its B0 must have zeros with net sphere degree two.
        raw, correction = level*unit, -2*level*Fraction(1,8)*2
        if (raw+correction) % 1 or str(raw % 1)!=row["raw_Q_turns"]:
            raise ValueError("the Higgs-sheet inverse does not cancel the raw sign")
        level_rows[label] = {"raw_turns":str(raw % 1),"sheet_turns":str(correction % 1)}
    return {
        "input_cores":{"V"+str(n):p["core_sha256"] for n,p in
                       ((90,v90),(112,v112),(116,v116),(130,v130),(132,v132))},
        "slice":"Canonical rigid singlet truncation, three written drivers at zero in the vacuum, no additional scalar condensates, zero FI terms, full-rank singlet Yukawas and nonzero displayed mass couplings. The torus uses charge-two external and determinant-X coordinates. Changing driver constants changes action parameters.",
        "orbit": {
            "parameterization":"For fixed nonzero A=v8², D=Mstar vB² and C=vX² write B0=z and X=x. Then (Phi+,Phi-,B0,X,Xbar)=(Az²/D,D/z²,z,x,C/x). The complexified gauge torus acts on (z,x) as (g²z,g³ h x), transitively with kernel {(1,1),(-1,-1)}. There is no independent sign choice of square root for B0.",
            "D_slice":"|X|=|Xbar|=sqrt(|C|). For r=|B0|²>0 the remaining D equation is 2|A|²r⁴+|D|²r³−2|D|⁴=0. Its left side is strictly increasing from negative to positive on the positive line, including A=0. Thus there is one real D-flat representative modulo compact gauge phases.",
            "real_hessian_rank_out_of_16":14,
            "hessian_argument":"At zero potential the Hessian is the sum of squares of the linearized F and D equations. The rank-three holomorphic product Jacobian constrains three complex charged variations. Its transpose constrains three complex driver variations. The two real D derivatives are independent along the real rescalings of the complex gauge orbit, by positive definiteness of the charge Gram matrix on the nonzero VEVs. Only the two compact gauge directions remain. This covers eight chiral scalars in the rigid truncation.",
            "gauge_preserved_branch_with_same_mass_and_rank":["011","111"],
        },
        "driver_limit_order":["v8_squared_nonzero","vB_squared_nonzero","vX_squared_nonzero"],
        "driver_limit_strata":strata,
        "fixed_point_on_vacuum":"Choose the undeformed flat product square with trivial external horizontal transport and zero sphere flux. B0 and Phi± are invariant constant modes; the chosen local X and Xbar have zero z00 phase. Thus the pure vertical spin-cover stabilizer acts in the presence of the five rigid VEVs. Its transverse tensor source is 6v² and the required inverse is 2v² in Z/8, including at zero horizontal flux. Restricting to these Higgs values therefore does not remove the magnetic test. This local conclusion assumes the project's displayed lifts and does not establish the remaining global wall representations or nonlinear supergravity solution.",
        "higgs_defect_reference":spin_defect_proof(),
        "holomorphic_wall_patch": {
            "unit_plus":packet_moments(1), "unit_minus":packet_moments(-1),
            "new_chirals_multiplicity":4, "R_charge_assignment":[1]*4,
            "construction":"At a chosen marked wall take the four chiral multiplets with the displayed determinant and flat normal weights. The pairs have holomorphic masses proportional to B0 and Phi_- B0/Mstar. The two coefficients carry determinant charges +2 and -2. Both have R charge zero and the chirals have R charge one, so each mass term has R charge two. Setting the new chirals to zero preserves the written Higgs F and D equations and their masses have full rank on the massive branch. Their only degree-six index term is the specified mixed sign level. On continuous U(1)^2 lifts the spin-filling result leaves no extra closed torsion character. Site levels can be added by signed copies; on a C8-liftable normal only their parity affects the flat cup.",
            "interpretation":"The new multiplets give an optional marked four-dimensional determinant realization of the same inverse represented by the Higgs defect eta. These descriptions count the phase once. Coupling solely to the chosen flat reference line is additional action data. The unchanged original action has not been shown to contain these multiplets, nor has a microscopic lift of these wall couplings been derived.",
            "closed_lens_checks":level_rows,
        },
        "primary_sources":["https://arxiv.org/abs/hep-th/9405012","https://arxiv.org/abs/math/0211216",
                           "https://arxiv.org/abs/2011.10102"],
    }
