"""Two Nf=Nc sectors on the redesigned wall, in a conditional 4D truncation."""

from itertools import product
from math import exp, log, pi, sqrt

import sympy as sp

from v141_vacuum import wall_action
from v143_bulk_redesign import B, C


def angle_matrix():
    return sp.Matrix([[charge[1],charge[0]] for charge in (B,C)])


def solve_real(b_action,h_action):
    # A is area in a common tension unit. The positive cone is t > 1.
    if not 0 < b_action < h_action:
        raise ValueError("the interior requires 0 < S_b < S_h")
    return (sqrt(h_action**2-b_action**2)/(4*pi),
            sqrt((h_action+b_action)/(h_action-b_action)))


def angle_solutions(matrix):
    denominator = abs(int(matrix.det()))
    if not denominator:
        raise ValueError("the two charge directions are dependent")
    reps = []
    for pair in product(range(denominator),repeat=2):
        z = sp.Matrix(pair)/denominator
        if all(v.is_integer for v in matrix*z):
            reps.append(list(map(str,z)))
    return reps


def charge_certificate():
    q = angle_matrix()
    area,t = sp.symbols("A t",positive=True)
    real = 2*sp.pi*area*sp.Matrix([t,1/(2*t)])
    actions = -q*real
    jacobian = sp.factor(actions.jacobian([area,t]).det())
    if jacobian != -16*sp.pi**2*area/t or q.det() != 4:
        raise ValueError("the two hidden factors fail the rank test")
    # Ratios in Einstein frame, where both angular kinetic terms have
    # the same extra volume rescaling.
    k = 1/(2*t*t)
    if sp.simplify((real[1]/real[0])**2-k**2) != 0:
        raise ValueError("inconsistent V140 angular kinetic ratio")
    return {
        "charge_rows":[list(map(int,row)) for row in q.tolist()],"determinant":int(q.det()),
        "old_null_shift_pairings":list(map(int,q*sp.Matrix([2,1]))),
        "angle_representatives_at_positive_prefactors":angle_solutions(q),
        "action_jacobian":str(jacobian),
        "assumption":"Use the tree-level chiral coordinates Z=2π[A(t,1/(2t))+i(φ₁,φ₂)] with period-one angles. A includes a common positive tension unit. For an integral instanton use exp(q·Z), q=(Q₂,Q₁). The real actions are S_b=2πA(t−1/t), S_h=2πA(t+1/t). The ratio of the two angular metric entries for a logarithmic product metric agrees with V140. This is an effective holomorphic normalization. A full Kähler reduction and threshold calculation have not been performed.",
        "inverse":"For dimensionless actions satisfying 0<S_b<S_h the inverse is t²=(S_h+S_b)/(S_h−S_b) and A=sqrt(S_h²−S_b²)/(4π). Nonzero complex thresholds shift the angle solutions. The four representatives count solutions on the original torus for fixed phases, before additional identifications or interactions.",
    }


def composite_polynomials():
    # SU(2) ordering Q1, Qtilde1, Q2, Qtilde2. The two cross-flavor
    # baryons are entries 13,24 and vanish in this chart.
    a,b,c,d,e,f = sp.symbols("v12 v13 v14 v23 v24 v34")
    pf = a*f-b*e+c*d
    mesons = sp.symbols("m0:9")
    baryon,anti = sp.symbols("baryon antibaryon")
    det = sp.Matrix(3,3,mesons).det()-baryon*anti
    coords = (a,b,c,d,e,f)+mesons+(baryon,anti)
    values = (1,0,0,0,0,1)+tuple(sp.eye(3))+(0,0)
    return sp.Matrix([pf,det]),coords,dict(zip(coords,values,strict=True))


def constraint_check(q=None):
    if q is None:
        q = angle_matrix()
    if q.shape != (2,2) or q.det() == 0:
        raise ValueError("two independent holomorphic constraints are needed")
    polys,coords,point = composite_polynomials()
    if polys.subs(point) != sp.ones(2,1):
        raise ValueError("incorrect normalized target")
    n = len(coords)
    grad = polys.jacobian(coords).subs(point)
    # Linearization of F_i(I) - exp(q_i · delta Z) at the solution.
    constraint = grad.row_join(-q)
    pivots = [0,6]  # v12 and m0
    free = [i for i in range(n+2) if i not in pivots]
    if constraint[:,pivots].det() != 1:
        raise ValueError("singular invariant chart")
    tangent = sp.zeros(n+2,n)
    for j,i in enumerate(free):
        tangent[i,j] = 1
    correction = -constraint[:,pivots].inv()*constraint[:,free]
    for i,pivot in enumerate(pivots):
        tangent[pivot,:] = correction[i,:]
    if constraint*tangent != sp.zeros(2,n):
        raise ValueError("the constraints are not tangent to the proposed chart")
    # Physical chiral fields are 17 independent coordinates on the
    # constrained target and 17 drivers. There are no propagating
    # Lagrange multipliers. All F terms vanish when drivers are zero.
    cross = tangent[:n,:]
    hol = sp.zeros(n).row_join(cross.T).col_join(cross.row_join(sp.zeros(n)))
    if hol.rank() != 34 or hol.det() != -q.det()**2:
        raise ValueError("a chiral flat direction survives in the hidden block")
    # A flat metric on the chosen independent coordinates is a diagnostic
    # only. Compute the quadratic form for the complex moduli after all
    # other independent composites adjust in that example.
    gram = cross.T*cross
    relaxed = sp.simplify(gram[-2:,-2:]-gram[-2:,:-2]*gram[:-2,:-2].inv()*gram[:-2,-2:])
    if relaxed != q.T*sp.diag(sp.Rational(1,2),sp.Rational(1,3))*q:
        raise ValueError("the relaxed quadratic form changed")
    return {
        "normalized_constraints":list(map(str,polys)),
        "composite_count":n,"constraint_rank":constraint.rank(),"physical_chiral_rank":hol.rank(),
        "normalized_holomorphic_determinant":int(hol.det()),
        "diagnostic_relaxed_quadratic_form":[list(map(str,row)) for row in relaxed.tolist()],
        "diagnostic_relaxed_determinant":str(relaxed.det()),
        "trial":"In the decoupled four-dimensional N=1 supersymmetric QCD limit use Pf(V)=Λ₂⁴ for four SU(2) doublets and det(M)−B Btilde=Λ₃⁶ for three SU(3) flavors. Add W=sum_i κ_i D_i (I_i−I_i*) with nonzero couplings. Here D_i denote new singlet chiral drivers, I_i the six V entries, nine M entries and two baryons. The star labels fixed target parameters. Use V12=V34=v₂², M=v₃² times the identity and all other entries zero. Both targets are on smooth quantum branches at the scales they fix. A field-independent constant in W is set to zero. These interactions and target scales are new model inputs.",
        "proof":"Normalize each composite by its target scale and use local variations of Z. In the constraint Jacobian the columns of v12 and m0 form the identity. Eliminate these two variables on the smooth chart. At zero drivers W and all first derivatives vanish. The remaining 17 independent coordinates include both moduli. Their map to all 17 composites has determinant of magnitude four in normalized units. The holomorphic mass pairs these coordinates with 17 drivers. This gives 34 massive chirals, with no auxiliary constraint multipliers counted. At a supersymmetric W=0 point any regular positive Kähler metric preserves the rank and positivity in this block, also in a four-dimensional supergravity truncation without extra sources.",
        "relaxation":"For a numerical-coordinate check take unit driver couplings and canonical kinetic terms on this chart. Minimize the quadratic energy over the other 15 composite variations. The two diagonal SU(2) entries share the first constraint variation and the three SU(3) diagonals share the second. The result is q transpose diag(1/2,1/3) q. This checks readjustment of the hidden composites. The matrix entries are not predicted physical masses.",
    }


def benchmark(b_action=48,h_action=80):
    area,t = solve_real(b_action,h_action)
    recovered = [2*pi*area*(t-1/t),2*pi*area*(t+1/t)]
    if max(abs(x-y) for x,y in zip(recovered,(b_action,h_action),strict=True)) > 1e-10:
        raise ValueError("the vacuum lies outside the intended action chamber")
    return {
        "actions":[b_action,h_action],"t":t,"dimensionless_area":float(format(area,".14g")),
        "v2_over_matching_scale":format(exp(-b_action/4),".11g"),
        "v3_over_matching_scale":format(exp(-h_action/6),".11g"),
        "inputs":"Write Λ₂⁴=μ⁴ C₂ exp(q_b·Z), Λ₃⁶=μ⁶ C₃ exp(q_h·Z). Take μ above both strong scales and below the extra charged thresholds. With positive target values and unit matching constants, choose v₂/μ=exp(−12), v₃/μ=exp(−40/3). These are chosen benchmarks, not predictions. In general S_i=log|C_i|+2N_i log(μ/|v_i|). Choosing target ratios outside the chamber invalidates this solution.",
    }


def sensitivity(example,factor=2):
    """Enclose the solution when each positive input varies independently."""
    if factor < 1:
        raise ValueError("factor must be at least one")
    b,h = example["actions"]
    b_lo,b_hi = b-5*log(factor),b+5*log(factor)
    h_lo,h_hi = h-7*log(factor),h+7*log(factor)
    if b_lo <= 0 or b_hi >= h_lo:
        raise ValueError("an allowed threshold or target leaves the chamber")
    area_lo,t_hi = solve_real(b_hi,h_lo)
    area_hi,t_lo = solve_real(b_lo,h_hi)
    return {
        "factor":factor,"t_range":[t_lo,t_hi],"area_range":[area_lo,area_hi],
        "proof":"Independently rescale the two target ratios and two absolute matching factors within [1/f,f]. S_b varies by at most 5 log f and S_h by 7 log f. The smallest t and largest area occur at minimum S_b and maximum S_h. The opposite corner reverses both extrema. This checks an open range of constant inputs. It does not bound actual compactification thresholds.",
    }


def combined_wall_check(threshold):
    # A 4D holomorphic trial. In this chart the wall coefficients are
    # constants fixed at the benchmark, with no new perturbative axion terms.
    w,fields,point = wall_action()
    wall_mass = sp.hessian(w,fields).subs(point)
    powers = threshold["mass_powers_Xminus_Xplus"]
    # M_i=X−, P_i=X+. Use a holomorphic test function with exactly the
    # selected mass-insertion powers, normalized to one at P=M=1.
    prefactors = sp.Matrix([fields[0]**powers[0][1]*fields[3]**14*fields[4]**2*fields[5]**2,
                           fields[3]**8*fields[4]**5*fields[5]**5])
    slopes = prefactors.jacobian(fields).subs(point)
    if [[sum(slopes.row(i)[3:6]),sum(slopes.row(i)[:3])] for i in range(2)] != powers:
        raise ValueError("the threshold stress test lost a mass insertion")
    q = angle_matrix()
    polys,coords,target = composite_polynomials()
    g = polys.jacobian(coords).subs(target)
    # Same local chart as constraint_check, now including wall variations.
    linear = g.row_join(-q).row_join(-slopes)
    free = [i for i in range(linear.cols) if i not in (0,6)]
    chart = sp.zeros(linear.cols,len(free))
    for j,i in enumerate(free):
        chart[i,j] = 1
    for i,pivot in enumerate((0,6)):
        chart[pivot,:] = -linear[i,free]
    if linear*chart != sp.zeros(2,29):
        raise ValueError("incorrect joint coordinate chart")
    mass = sp.diag(sp.zeros(17),wall_mass,sp.zeros(17))
    mass[:29,29:] = chart[:17,:].T
    mass[29:,:29] = chart[:17,:]
    det = mass.det()
    if det != -16*wall_mass.det() or det == 0:
        raise ValueError("a flat direction returned in the mixed wall test")
    return {
        "normalized_holomorphic_determinant":int(det),"rank":mass.rows,
        "threshold_gradients":[list(map(int,row)) for row in slopes.tolist()],
        "trial":"For a joint 4D test take the V141 normalized 12-field wall superpotential with constant holomorphic coefficients at its reference point. Write P_i=X+ and M_i=X−. Allow the hidden matching factors to vary as P₀² M₀¹⁴ M₁² M₂² and M₀⁸ M₁⁵ M₂⁵. These are deliberately chosen mixing tests with the mass-insertion powers, not computed thresholds. All factors are one at the benchmark.",
        "argument":"The linearized constraints now contain the two threshold gradients in the wall columns. The 17 driver equations still force all composite variations to zero. The invertible 17 by 17 composite Jacobian in the other hidden equations first forces all driver variations to zero. The wall Hessian then fixes the 12 wall variations. Finally the rank-two gauge matrix fixes both complex moduli. Hence arbitrary finite first derivatives of nonvanishing wall-only matching functions preserve rank in this ansatz. Direct holomorphic dependence of the wall superpotential on the moduli would require a new check.",
        "limit":"The V141 exchange calculation at fixed geometry gives a physical L^(-3) coefficient. Freezing holomorphic coefficients in a four-dimensional chart is an additional assumption. A dimensional reduction must determine field normalizations and moduli dependence. The 46-field test excludes visible matter, other light singlets, gravity and the massive tower.",
    }
