"""Projected bulk supertrace, charge rank and a rigid wall stabilization test."""

from cmath import exp
from fractions import Fraction
from math import pi, sqrt

import sympy as sp


def bulk_supertrace(hypers,vectors,tensors,projected_chirals):
    # On a free orbit of internal momenta every component survives once.
    # Rows are bosons, fermions per orbit, then at zero internal momentum.
    rows = {
        "gravity_plus_tensor":[9+3+4*tensors,12+4*tensors,2+1+1+2*tensors,2+2+2*tensors],
        "vectors":[4*vectors,4*vectors,2*vectors,2*vectors],
        "hypers":[4*hypers,4*hypers,2*projected_chirals,2*projected_chirals],
    }
    totals = [sum(x) for x in zip(*rows.values())]
    if totals != [1440,1440,178,178]:
        raise ValueError("the free spectrum disagrees with the V138 projection")
    return {
        "boson_fermion_per_orbit_then_constant":rows,"totals":totals,
        "net_nonlocal_L_minus_four_coefficient":0,
        "scope":"Use the free periodic bulk tower at zero flux with a flat product metric, trivial translations and the supersymmetric V138 rotation. The count includes the physical helicities of gravity. The constant gravity and tensor bosons are two graviton helicities, the area, two tensor modes and the tensor scalar. Hyper constants are two elevens plus eight singlets. All nonzero orbits are free triples. The signed trace vanishes at each eigenvalue. Thus the V140 tensor-only Casimir term cancels in this spectrum for a supersymmetric subtraction. This count excludes wall mixing, interactions, localized terms and SUSY breaking.",
    }


def charge_rank(scalar_rows):
    # A wrapped b couples to the same angles as a unit ell insertion.
    b_phase = sp.Matrix(scalar_rows)[:,0].T
    flat = sp.Matrix([2,1])
    fibre = sp.Matrix([[0,-1]])  # Q=(-1,0) -> Q2 phi1 + Q1 phi2
    t,area = sp.symbols("t A",positive=True)
    action = area*(t-1/t)
    jac = sp.Matrix([action,area/(2*t)]).jacobian([area,t])
    if b_phase != sp.Matrix([[-1,2]]) or b_phase*flat != sp.zeros(1,1):
        raise ValueError("unexpected electric-magnetic polarization")
    return {
        "single_wrapping_phase_row":list(map(int,b_phase)),
        "primitive_null_shift":list(map(int,flat)),"rank":b_phase.rank(),
        "real_action_in_tension_units":str(action),
        "conditional_fibre_phase_row":list(map(int,fibre)),
        "conditional_two_charge_determinant":int(b_phase.col_join(fibre).det()),
        "conditional_real_jacobian":str(sp.factor(jac.det())),
        "scope":"For the b stack the only topological angle is −phi1+2 phi2. Any Fourier potential built only from these wrappings and their conjugates is invariant along (2,1), even with area and tensor-dependent coefficients. The joint Hessian has a null vector if no other term violates this shift. This assumes ungauged axions and no further axion-dependent insertions. For dependence only on the real action A(t−1/t), its level curve also stays flat, but measure factors could change that conclusion. The V132 candidate fibre Q=(−1,0) would have tension 1/(2t) and angle −phi2. The combined phase matrix has determinant one and the two real actions are independent. Neither a wrapped fibre amplitude nor an isolated minimum follows from rank alone.",
    }


def separated_kernel_certificate(cutoff=8):
    """Exact nonvanishing by bounding the imaginary part before 2/pi."""
    if cutoff < 6:
        raise ValueError("the tail estimate needs a cutoff of at least six")
    # p=(2+omega)/3. Write z=p+m+n omega=(x+i sqrt(3)y)/6.
    imag = Fraction(0)
    for m in range(-cutoff,cutoff+1):
        for n in range(-cutoff,cutoff+1):
            x,y = 3+6*m-3*n,1+3*n
            imag += Fraction(216*(3*y**3-3*x*x*y),(x*x+3*y*y)**3)
    # For omitted shells r>cutoff, |z| >= sqrt(3) r/2-1/sqrt(3) > 3r/4.
    # 8r terms per shell. Sum_{r>N} r^-2 <= 1/N.
    tail = Fraction(8,cutoff)*Fraction(4,3)**3
    if imag >= 0 or 3*imag**2 <= tail**2:
        raise ValueError("the separated wall kernel could vanish in the tail")
    return {
        "cutoff":cutoff,"imaginary_partial_over_sqrt3":str(imag),
        "tail_upper_before_2_over_pi":str(tail),
        "partial_imag_before_2_over_pi":format(sqrt(3)*float(imag),".10g"),
        "nonzero":True,
        "proof":"In cover units L=1 put omega=exp(2 pi i/3) and p=1/(1−omega). Use the cover-normalized action with constant quotient factors absorbed into the couplings. For dbar G=delta−1/Acov the periodic inverse gives K(z)=partial² G(z)=(2/pi) sum_(m,n) (z+m+n omega)^(-3). This follows by differentiating the periodic completion of the Weierstrass zeta function twice. At p the rational sum records Im(sum)/sqrt(3). The omitted max-norm shell r has 8r terms, each denominator base larger than 3r/4. Thus the tail is at most 8(4/3)^3/N before the factor 2/pi. The magnitude of the partial imaginary part exceeds the tail bound. At −p the kernel reverses sign and at physical L it scales as L^(-3).",
    }


def fourier_kernel(cutoff=48,heat=0.001,site=1):
    """Independent heat-smoothed Fourier evaluation of partial²/dbar at site*p."""
    if heat <= 0 or cutoff < 1:
        raise ValueError("positive smearing and cutoff required")
    result = 0j
    for m in range(-cutoff,cutoff+1):
        for n in range(-cutoff,cutoff+1):
            if not (m or n):
                continue
            momentum = 2*pi*complex(m,(2*n+m)/sqrt(3))
            phase = 2j*pi*site*(2*m+n)/3
            result += (0.5j*momentum.conjugate()**2/momentum
                       *exp(phase-heat*abs(momentum)**2))
    return result*2/sqrt(3)


def wall_action(length=1):
    """Normalized test with c_i=-1 at L=1. Length is a real parameter."""
    plus,minus,driver,spectator = [sp.symbols(key+"0:3") for key in ("P","M","Z","S")]
    variables = plus+minus+driver+spectator
    w = sum(driver[i]*(plus[i]*minus[i]-1)+plus[i]*spectator[i]**2/2
            +spectator[i]*plus[i]*(1-plus[i]*plus[(i+1)%3]**2/length**3) for i in range(3))
    point = dict(zip(variables,(length,)*3+(sp.S.One/length,)*3+(0,)*6,strict=True))
    return w,variables,point


def length_check():
    length = sp.Symbol("L",positive=True)
    w,fields,point = wall_action(length)
    gradient = sp.Matrix([sp.diff(w,f) for f in fields])
    if w.subs(point) != 0 or gradient.subs(point) != sp.zeros(12,1):
        raise ValueError("the readjusted wall fields are not F-flat")
    tangent = sp.Matrix([sp.diff(point[f],length) for f in fields]+[1])
    derivative = gradient.jacobian(fields+(length,)).subs(point)
    if (derivative*tangent).applyfunc(sp.simplify) != sp.zeros(12,1):
        raise ValueError("the radius derivative was evaluated at frozen wall fields")
    return {"dimensionless_length":"L relative to the benchmark",
            "stationary_branch":"P_i=L, M_i=1/L, S_i=Z_i=0",
            "F_term_null_tangent_at_unit_length":[int(x.subs(length,1)) for x in tangent]}


def wall_certificate(wall_packet,unused_neutrals):
    if (unused_neutrals < 3 or [-1,0,1] not in wall_packet["singlets_weight_det_power_copies"]
            or wall_packet["X_plus_X_minus_Z_fermion_weights"] != [1,-3,1]):
        raise ValueError("the proposed neutral messengers or spectators are absent")
    # Spin-normal weights of the superfield monomials in W and stabilizer phases.
    # Unswitched H,Hc have geometric scalar weight zero, total C3 phase 1.
    terms = {
        "Z P M":(2+2-2,0),"P S²":(2+0,0),"S P":(0+2,0),
        "S P² partial H":(0+4-2,1-1),"P² partial Hc":(4-2,1-1),
        "Hc dbar H":(2,1+1+1),
    }
    if any(w != 2 or phase%3 for w,phase in terms.values()):
        raise ValueError("the derivative interactions break the prescribed rotation")
    kernel = separated_kernel_certificate()
    fourier = fourier_kernel()
    cross_check = fourier_kernel(56,0.0005)
    partial = float(kernel["partial_imag_before_2_over_pi"])
    tail = float(Fraction(kernel["tail_upper_before_2_over_pi"]))
    if (abs(fourier-cross_check) > 1e-9 or abs(fourier.real) > 1e-9
            or abs(fourier.imag*pi/2-partial) > tail):
        raise ValueError("the Fourier kernel is inconsistent with the separated sum")
    w,fields,point = wall_action()
    mass = sp.hessian(w,fields).subs(point)
    if w.subs(point) != 0 or any(sp.diff(w,f).subs(point) != 0 for f in fields):
        raise ValueError("nonzero rigid vacuum F-term")
    incidence = sp.eye(3)+2*sp.Matrix([[0,1,0],[0,0,1],[1,0,0]])
    if mass.rank() != 12 or mass.det() != incidence.det()**2:
        raise ValueError("a wall rescaling survives")
    return {
        "action_change":True,"new_multiplets":0,"available_unswitched_neutral_hypers":unused_neutrals,
        "weights_and_phases":{key:[w,p%3] for key,(w,p) in terms.items()},
        "kernel":kernel,"L3_kernel_at_p_imag_Fourier":format(fourier.imag,".11g"),
        "incidence_determinant":int(incidence.det()),"normalized_holomorphic_determinant":int(mass.det()),
        "normalized_holomorphic_rank":mass.rank(),"rigid_flat_chirals_in_test_block":12-mass.rank(),
        "length_test":length_check(),
        "normalized_scalar_mass_squared_polynomial":str((mass.T*mass).charpoly().as_expr().factor()),
        "local_terms":"At each site i use P=X+, M=X−, driver Z and the neutral spectator S of fermion weight −1. Retain Z(P M−v²) and m P S²/2. Choose three independent neutral bulk hyper pairs H_i,Hc_i from the 140 that retained their original projection, with rotation phases (1,1) and no constant modes. Write z=x+iy, ∂=(∂x−i∂y)/2 and dbar=(∂x+i∂y)/2. Add Hc_i dbar H_i in the bulk, a_i S_i P_i and beta_i S_i P_i² partial H_i at site i, and gamma_i P_j² partial Hc_i at j=i+1 cyclically. The first bulk term denotes the existing kinetic superpotential in cover normalization. The new wall terms are hypotheses. For dimension-one wall fields and dimension-two bulk fields, a,beta,gamma have mass dimensions 1,−3,−2. All couplings are external-gauge neutral.",
        "integration":"The phase-one fields obey H(omega z)=omega H(z), so partial H is allowed at a fixed site and the constant-mode ambiguity is absent. Vary Hc_i to obtain dbar H_i=gamma_i P_j² partial delta_j. The solution is H_i=gamma_i P_j² partial G(z−z_j), while Hc_i vanishes at S=0. The Schur complement adds c_i S_i P_i² P_j² with c_i=beta_i gamma_i K(p L). The odd kernel would cancel for identical symmetric sources. Here the two sources are distinct and each oriented link uses its own hyper. Its spin-normal weight −6 supplies the needed frame dependence.",
        "regulator":"Use smooth, radial wall profiles of unit integral with nonoverlapping supports on the cover, projected by the rotation. The separated holomorphic kernel is unchanged by radial averaging at either end by the mean value property. No same-site exchange occurs at tree level for these independent hypers. The sourced field itself is singular in the zero-width limit. The construction uses finite width and leaves profile-dependent kinetic terms, ultraviolet matching and gravity open. The Fourier comparisons use square cutoffs 48 and 56 and heat times 0.001 and 0.0005 as numerical controls only.",
        "solution":"With Z_i=S_i=0, solve P_i M_i=v_i² and P_i P_j²=−a_i/c_i. Every nonzero choice of the three ratios has nine solutions on (C*)³ because the logarithmic exponent matrix I+2 cycle has determinant nine. The driver gradients are independent and the three S gradients add this invertible block after row and column rescaling. Consequently the 12 by 12 holomorphic Hessian is invertible for nonzero inputs, even with the S masses. W and all first derivatives vanish. At v=m=a=1,c=−1 and P=M=1 the certificate gives the exact mass check. Positive kinetic metrics preserve rank. The neutral fields do not change the gauge D-terms. At the normalized point the other spectator and Higgs bilinears retain their V138 coefficients because P=M=1 and S=0.",
        "limits":"This is a rigid tree-level test at fixed geometry. Couplings are free, so neither the VEV scale nor the physical masses are predicted. The three ratios adjust for any L. In the branch just constructed the on-shell W is identically zero. No radion force follows from the L dependence of the exchange. A dynamical supergravity completion of these derivative terms is not assumed.",
    }
