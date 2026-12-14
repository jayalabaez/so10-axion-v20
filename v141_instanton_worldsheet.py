"""Local Spin(11) ADHM dynamics and anomaly tests for charge k b in V140."""

from fractions import Fraction

import sympy as sp

from v139_branched_tensor import d, ell, h, lam, smooth
from v139_hexagonal_eta import lens_three


k = sp.Symbol("k", integer=True, positive=True)
left, right, internal = sp.symbols("cL cR cI")  # second Chern classes
gravity, vector, gauge, tau = sp.symbols("lambda_sheet p1V ch2Sp tau")


def one_instanton():
    """A regular point in the centered Sp(1) holomorphic quotient."""
    q = sp.zeros(2,11)
    q[0,0],q[0,1],q[1,2],q[1,3] = 1,sp.I,1,sp.I
    if q*q.T != sp.zeros(2) or q*q.H != 2*sp.eye(2):
        raise ValueError("ADHM complex or real moment map failed")
    directions = sp.symbols("u0:22")
    delta = sp.Matrix(2,11,directions)
    linear = delta*q.T+q*delta.T
    constraints = sp.Matrix([linear[0,0],linear[0,1],linear[1,1]]).jacobian(directions)
    a,b,c = sp.symbols("a b c")
    orbit = sp.Matrix(list(sp.Matrix([[a,b],[c,-a]])*q)).jacobian([a,b,c])
    if constraints*orbit != sp.zeros(3) or (constraints.rank(),orbit.rank()) != (3,3):
        raise ValueError("singular ADHM witness")
    return {
        "q_rows":[list(map(str,row)) for row in q.tolist()],
        "linearized_complex_equations":constraints.rank(),"complex_gauge_rank":orbit.rank(),
        "complex_dimension_with_translations":len(directions)-constraints.rank()-orbit.rank()+2,
        "action":"Use the two-derivative (0,4) Sp(k) gauge theory with positive kinetic terms, the ADHM moment-map potential and its gauge Yukawas. In a complex structure B1,B2 are symplectic self-adjoint endomorphisms and Q has size 2k by 11. For symplectic form J use [B1,B2]+Q Q^T J=0 and the compact Sp(k) real moment map (project the sum of [Bi,Bi†] and Q Q†). The three complex fundamental Fermi fields have kinetic gauge coupling and zero additional E,J interactions at vanishing bulk hyper backgrounds. This is the usual smooth instanton branch. No FI resolution or small-instanton prescription is assumed.",
        "witness":"At k=1 B1,B2 are scalar translations. The two Q rows obey QQ^T=0 and QQ†=2 I, hence traceless real moment map zero. They are independent, with free Sp(1) action. Rescaling both by a nonzero real radius preserves the constraints. The holomorphic constraint and orbit ranks give 16 centered complex dimensions plus two translations.",
    }


def matter_rows(charges, twists):
    if len(charges) != 3 or len(twists) != 3:
        raise ValueError("three vector hypers are required")
    adj,anti = k*(2*k+1),k*(2*k-1)
    # Signed complex Weyl multiplicity and ch2, including reality halves.
    # A fundamental Sp(k) has index 1. For SU(2) ch2(doublet) = -c2.
    return {
        "vector":(2*adj,2*(2*k+2)*gauge-adj*(right+internal)),
        "antisymmetric":(-2*anti,-2*(2*k-2)*gauge+anti*(left+internal)),
        "half_hyper":(-22*k,-11*gauge-2*k*vector+11*k*internal),
        "Fermi":(6*k,3*gauge+k*sum((q*h+r*tau)**2
                                  for q,r in zip(charges,twists,strict=True))),
    }


def sheet_polynomial(charges=(3,2,3), twists=(-1,0,1)):
    return sp.expand(sum(ch2-n*gravity/12 for n,ch2 in matter_rows(charges,twists).values()))


def electric_inflow(sources):
    # Algebra of the integral cup with one Thom class, J² = e(N) J.
    current = sp.Symbol("J")
    z1,z2 = (sp.expand(z-4*d*d) for z in smooth.source(h,ell))
    if [str(z1),str(z2)] != sources:
        raise ValueError("unexpected V139 sources")
    diff = sp.expand((z1+2*k*current)*(z2-k*current)-z1*z2)
    extra = diff.coeff(current,1)+diff.coeff(current,2)*(right-left)
    return sp.expand(extra.subs({lam:gravity-left-right,ell:(vector-h*h)/2}))


def inflow_certificate(sources,charges,twists,allowed):
    rows = matter_rows(charges,twists)
    dim = sp.expand(sum(n for n,_ in rows.values()))
    matter = sheet_polynomial(charges,twists)
    target = electric_inflow(sources)
    # Compare in the split trivialization of the divisor on the free part.
    # A non-split connection also has the V139 transgression.
    residual = sp.expand(matter.subs(internal,-tau**2)-target.subs(d,-tau))
    if (dim != -12*k or matter.coeff(gauge) != 0 or residual != -3*k*tau**2
            or matter.coeff(internal) != 9*k):
        raise ValueError("the local string index fails the V139 inflow test")
    compatible = [[j,n] for j in range(3) for n in range(3)
                  if (j+2*n)%3 == (j-n)%3 == 0]
    if compatible != allowed:
        raise ValueError("the V140 charge projector changed")
    return {
        "charge_per_sheet":[2,-1],"V140_compatible_twist_and_stack_residue":compatible,
        "action":"In units of a positive tension scale, the area term is k(t−1/t) Area. In the B1 polarization impose dH1=Z1+2k J, with J the integral Thom current. The electric factor is exp(−2 pi i k integral_sheet B1), defined as holonomy with the inflow line. A unit-period large gauge shift drops out. The magnetic singularity and the electric factor belong to the same stack. The inverse bulk line cancels the positive sheet index in these conventions.",
        "fermion_rows_signed_complex_rank_ch2":{name:[str(n),str(ch2)] for name,(n,ch2) in rows.items()},
        "signed_complex_rank":str(dim),"Sp_gauge_coefficient":int(matter.coeff(gauge)),
        "matter":str(matter),"required_index":str(target),"free_part_difference":str(residual),
        "normal_convention":"Orient the Spin(4) normal so e(N)=cR−cL and lambda(N)=−cL−cR. Here cL,cR are second Chern classes, not central charges. Use the sheet sign +ch2−rank p1(Tsheet)/24 for a left complex Weyl fermion. The real vector gaugino carries R and I doublets, the antisymmetric hyperino carries L and I, and the 11 half-hyper fermions carry I. I denotes the six-dimensional R symmetry. The half-real multiplicities are included in each row.",
        "descent":"Off the branch use the flat character tau of the compensator, d=−tau in a trivialization of E. The R doublet has cI=−tau². The Fermi lines carry net roots q h+r tau with q=(3,2,3), r=(−1,0,1) including the external twist. They descend through the diagonal Spin-c kernel. The difference −3k tau² vanishes for this flat order-three differential line. A continuous independent R background is outside this comparison. This tests the index and selected holonomies, without a construction of junctions, framing dependence or the full global Pfaffian.",
    }


def lens_turns(stack,j,det_holonomy,charges=(3,2,3),twists=(-1,0,1)):
    """Relative eta of the real fermions on L(3,1), trivial other bundles."""
    if stack < 1:
        raise ValueError("a positive stack size is required")
    # The signed complex dimension of the I doublet fields is -18k.
    total = -18*stack*lens_three(j)
    for q,r in zip(charges,twists,strict=True):
        base = det_holonomy*q
        total += 2*stack*(lens_three(base+r*j)-lens_three(base))
    return total % 1


def lens_certificate(charges,twists):
    rows = []
    for n in (1,2,3):
        for det in range(3):
            values = [lens_turns(n,j,det,charges,twists) for j in range(3)]
            if values != [Fraction(-4*n*j*j,3)%1 for j in range(3)]:
                raise ValueError("the lens determinant and the sheet response differ")
            rows.append([n,det,list(map(str,values))])
    return {
        "stack_det_and_relative_turns":rows,
        "test":"Compare the relative reduced eta on the three-dimensional anomaly probe L(3,1), with split normal, trivial Sp(k) and Spin(11) bundles and an arbitrary flat determinant. Subtract the value at zero compensator with the determinant fixed. For weight r reduced into 0,1,2 the Dirac difference is r(r−3)/6. The R-doublet multiplicity is −18k. Each complex Fermi line has multiplicity 2k. Compare with −4k j²/3 turns by lens linking. This is an anomaly probe, distinct from the five-dimensional spatial charge projection.",
    }


def wrapped_certificate(charges,twists):
    # Periodic covering spin structure, with trivial Sp(k) equivariance.
    # The index uses the sign of 2D chirality on the full real bundle.
    # Left tangent spin weight +1, right -1 in the chosen C3 convention.
    adj,anti = k*(2*k+1),k*(2*k-1)
    representations = [
        ("vector",1,2*adj,[(0,-1),(0,1)]),
        ("antisymmetric",-1,2*anti,[(0,-1),(0,1)]),
        ("half_hyper",-1,22*k,[(0,-1),(0,1)]),
        ("Fermi",1,2*k,[(s*q,s*r) for q,r in zip(charges,twists,strict=True)
                        for s in (1,-1)]),
    ]
    selected,det_charge,weight = {},0,0
    for name,chirality,multiplicity,pairs in representations:
        kept = [(q,r) for q,r in pairs if (chirality+r)%3 == 0]
        selected[name] = sp.expand(multiplicity*len(kept))
        weight += chirality*selected[name]
        det_charge += multiplicity*sum(q for q,_ in kept)
    surviving = sp.expand(selected["antisymmetric"]+selected["half_hyper"]-selected["vector"])
    if (surviving != 18*k or selected["Fermi"] != 4*k or sp.expand(weight+8*k) != -6*k
            or sp.expand(det_charge) != 0):
        raise ValueError("wrapped projection or horizontal determinant mismatch")
    return {
        "invariant_fermionic_components_before_quotient":{name:str(num) for name,num in selected.items()},
        "right_tangent_after_quotient":str(surviving),"left_Fermi":str(selected["Fermi"]),
        "horizontal_weight":str(sp.expand(weight)),"pushforward_weight":str(-8*k),
        "total_determinant_charge":str(sp.expand(det_charge)),
        "projection":"Wrap the internal quotient once with stack k, periodic spin on the covering torus, no vertical flux and trivial Sp(k) lift. Use V139 horizontal transport. A positive chiral spinor uses the square root of the canonical line, hence phase +1 modulo three, and the opposite spinor has −1. Keep the constant modes when this weight plus the internal character vanishes. The real Pfaffian counts each kept component once, since the opposite-spin conjugate has opposite horizontal weight. Nonzero eigenmodes are paired in the index. The two surviving Fermi components have opposite determinant powers ±3.",
        "comparison":"The signed horizontal weight is −14k. On the product with d=H+a and basic normal and gauge bundles, sphere integration of k b·Z−2k² e(N) gives −8k a. The difference −6k a vanishes. On the smooth instanton branch the gauge constraints and quotient remove the vector count from the right movers. The remaining 18k and 4k agree with the 4D indices of one Spin(11) adjoint Weyl field and two vector chirals. This projection omits mass insertions and independent wall intersection fields. It provides no nonzero superpotential prefactor. Even at k=1 the free zero-mode measure has many more modes than the two superspace modes.",
    }
