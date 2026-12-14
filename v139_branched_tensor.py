"""Coarse differential tensor sources and quantization probes on cyclic covers."""

from fractions import Fraction
from itertools import product

import sympy as sp

import susy_v136_spinc_compensator_descent_audit as smooth


d, t, h, ell, lam = sp.symbols("d t h ell lambda")


def source_remainders(defect_multiplicity=1):
    """Subtract the coarse candidates, keeping 3-torsion until the last step."""
    # E is the equivariant divisor of all fixed components, d=c1(D) below.
    divisor = d+t
    bare = smooth.source(h,ell)
    shifted = smooth.source(h-2*t,ell+2*h*t-2*t*t)
    correction = 4*h*t+t*t-defect_multiplicity*t*divisor
    return tuple(sp.expand(y-4*divisor**2+correction-(base-4*d*d))
                 for y,base in zip(shifted,bare,strict=True))


def killed_by_flat_character(remainders):
    return all(coefficient % 3 == 0 and powers[-1] > 0
               for value in remainders for powers,coefficient in sp.Poly(value,d,h,t,domain=sp.ZZ).terms())


def branched_descent():
    remainders = source_remainders()
    solutions = [m for m in range(3) if killed_by_flat_character(source_remainders(m))]
    if solutions != [1]:
        raise ValueError("the V138 fixed-section coefficient did not descend uniquely")
    # Adding E on both sides of TM + E³ = p*TQ + E gives sums
    # admitting spin lifts even when E itself has no square root.
    correction = ((1**2+1**2)-(3**2+1**2))//2
    if correction != -4:
        raise ValueError("incorrect spin tangent correction")
    return {
        "space":"Let M be the smooth t-cover and Q its coarse quotient, with p:M→Q. Use closed spin global C3 quotients with only smooth disjoint codimension-two fixed components of the V138 type. Choose the normal orientation with rotation +1 at each component. Use compatible tubular smoothings and spin lifts. The same argument applies to collars and bordisms with these choices.",
        "branch_line":"The fixed divisor line E has the canonical section vanishing simply along the ramification locus. The character line t has the same isotropy, so E tensor t^(-1) has trivial isotropy and gives a line D downstairs, with class d. The cubic of its section defines the branch divisor of class 3d. Locally the total cover is u³=delta in D, with delta a transverse section of D³. Off the zero set this description follows from the principal C3 cover, and the normal coordinate supplies the local extension. D is fixed by the cover and this construction. Merely knowing 3d would lose flat information.",
        "stable_tangent":"The derivative of u³−delta is surjective also at u=0 by transversality. Its real exact sequence gives TM ⊕ E³ ≅ p*TQ ⊕ E equivariantly. The ordinary quotient is spin because the two line contributions have equal mod-two class and pullback under the degree-three map is injective mod two. Choose the induced spin structure. Adding E to both sides, the pairs (E³,E) and (E,E) have spin lambda equal to 5E² and E², computed universally on the circle. Therefore lambda(TM)=p*lambda(TQ)−4E² integrally. Here E also denotes the differential first Chern class in split reference connections. The general connection needs the transgression below.",
        "gauge_descent":"Undo the central isotropy by tensoring the physical Spin-c gauge bundle by t. The resulting bundle has trivial stabilizer action and descends to Q. For its determinant h and Spin-c class ell the physical data are h−2t and ell+2ht−2t². This uses the Spin-c bundle directly and needs no square root of h.",
        "coarse_sources":[str(sp.expand(y-4*d**2)) for y in smooth.source(h,ell)],
        "upstairs_minus_pulled_back_coarse":list(map(str,remainders)),
        "defect_multiplicities_mod_three_passing":solutions,
        "without_fixed_term_residue":"Both sources retain t(d+t)=t E when the localized term is omitted. This is nonzero already on a primitive point stabilizer with d=0.",
        "normalization":"Use a connection on D and the flat t for the reference connection on E. Since t is a flat differential character of exact order three, the two displayed remainders vanish as differential characters. In the free case the divisor has its nonvanishing section and D is the inverse flat character. The correction −4d² is then −t², in agreement with V138 on the free quotient.",
    }


def transgression_check():
    # Formal degree-four forms commute. Differentiating eta1*deta2
    # produces u1*u2. There is no second copy of that mixed term.
    f1,f2,u1,u2 = sp.symbols("F1 F2 u1 u2")
    derivative = u1*f2+u2*f1+u1*u2
    if sp.expand((f1+u1)*(f2+u2)-f1*f2-derivative) != 0:
        raise ValueError("the transgressed density does not have the required derivative")
    return {
        "flux_rule":"Use integral tensor cocycles on the underlying smooth quotient Q, allowing arbitrary invariant smooth differential forms on M for the local fluctuations. Equivalently the local forms live in the orbifold de Rham complex on Q. Averaging primitives in a finite chart gives the local Poincare lemma. Invariant partitions of unity make this a fine real resolution. Integral periods refer to Q. This is a choice of tensor flux and large-gauge group in the redesign.",
        "differential_data":"Take the differential refinements Z1,Z2 of the two coarse sources. Through the stable tangent sequence compare the pullback reference connections with the physical connections using Chern–Simons transgression for the integral characteristic polynomials. Include the gauge transgressions after the central twist. Write the resulting three-forms as eta_i, so Y_i=p*Z_i+a(eta_i) with a the topologically trivial character and curvature p*F_i+d eta_i. Use the natural exact sequence and a tubular splitting, with paths of connections and splittings taken up to homotopy. On the quotient the same data specify a coarse differential class with invariant curvature.",
        "action_in_turns":"<Z1 cup Z2,[Q]> + (1/3) integral_M [eta1 p*F2 + eta2 p*F1 + eta1 d eta2] mod 1",
        "derivative_correction":str(derivative),
        "product_proof":"The first summand is the ordinary integral differential cup on Q, so its torsion linking is included once. Only the real-form integral has a divisor of three. The product identities a(eta) cup Z=a(eta F_Z) and a(eta1) cup a(eta2)=a(eta1 d eta2) give this expression. Interchanging the two indices changes the form by an exact term. On an eight-dimensional bordism its derivative plus the reference product is the physical product, with quotient integral one third of the cover integral. Cubing the phase recovers the ordinary cover cup by naturality and the degree-three formula.",
        "locality":"A change of coarse reference by a(alpha_i) is compensated by eta_i → eta_i−p*alpha_i. The product identity cancels the changes on a closed cycle. Closed three-form shifts of integral coarse period pair integrally with the opposite coarse source. Homotopies of the comparison paths change the transgressions by exact forms. The relative cup on Q gives the usual boundary line, and the displayed local form term adds on pieces with matching collars. Under changes of representative the boundary transgression cancels on oppositely oriented faces. This describes the background action and its polarization, with relative data fixed at cuts.",
        "quadratic_law":"On a tensor pair A define q(A)=integral A1 cup A2 in this differential complex. The difference q(A+B)−q(A)−q(B) is the even hyperbolic polarization integral(A1 cup B2 + A2 cup B1). This normalization requires no division of a circle-valued phase or choice of half an odd integral square.",
        "cap_comparison":"On a free end this action equals the smooth V138 response. For a compatible V138 cap W with boundary Y−Y_free, differential Stokes on the coarse bordism gives q(Y)−q(Y_free)=integral_W I8/3 mod 1. This is precisely the V138 transport. Thus the local formula selects its cube root on the common marked domain, using V138's cap hypotheses. It gives no independent quantization of propagating self-dual fields.",
    }


def flux_obstruction():
    # A local residue can be multiplied by arbitrary ordinary integral test
    # classes. Check the inherited linear coupling and self-polarization.
    rows = []
    for a,b in product(range(3),repeat=2):
        linear = Fraction(-a+2*b,3) % 1
        cross = Fraction(4*a*b,3) % 1
        rows.append({"residue":[a,b],"linear_turns":str(linear),"polarization_turns":str(cross)})
    allowed = [r["residue"] for r in rows if r["linear_turns"] == r["polarization_turns"] == "0"]
    if allowed != [[0,0]]:
        raise ValueError("unexpected residue survived both quantization probes")
    return {
        "linear_test":"On the hexagonal torus times S4 use ell=1 on S4, h=0. In the two source slots the sphere periods are (2,−1). The equivariant fixed divisor E0 has cover degree one. A two-form large shift (a,b)E0 in the hyperbolic cross coupling would change the action by (−a+2b)/3 turns. Equivalently on the seven-dimensional product with a unit circle, shift eta by (a,b) E0 times the circle generator. This tests quantization on background fields, independently of a source-free vacuum.",
        "polarization_test":"Over B=(S²)^3 with unit generators A,B2,C, take the projective line bundle P(1 ⊕ L²) with c1(L)=C and rotate the second summand by a cube root of unity. The spin total space has two fixed sections. At the zero section the normal Euler class is 2C. For two independent tensor fluxes (a,b)E0 A and (a,b)E0 B2, the cover cross polarization has integral 2ab times integral E0² A B2 = 4ab. Division by three must give an integer on a closed eight-cycle. This condition tests an extension of the same quadratic law to unrestricted fluxes, even when their linear coupling passes.",
        "rows":rows,"surviving_residues":allowed,
        "scope":"Among independently insertable single-section divisor residues with arbitrary integral test classes, only the zero residue passes both probes without further defect action. This excludes the naive unrestricted divided cup. It leaves other prescriptions with correlated sectors or extra localized responses undecided.",
    }


def branched_lens_probe(holonomy, mixed_degree=1):
    """Relative phase from changing D by a flat lens line on a branched example."""
    # D=H+a, h=f, gauge plane f+b with b=mixed_degree*a0, a=j*a0.
    # H and f are sphere generators. Only H*f*a*b can integrate.
    return Fraction(-8*holonomy*mixed_degree,3) % 1


def torsion_certificate():
    turns = [branched_lens_probe(j) for j in range(3)]
    return {
        "manifold":"Q=S²_H × S²_f × L(3,1), with positive lens linking. Use D of class H+j a, where a is the flat primitive lens character. The cube has a section with three simple zeros on the first sphere. The cyclic cover is a hexagonal torus fibred over the other factors with horizontal deck twist. Keep the pre-twist determinant f and a gauge vector plane f+a with nine trivial real directions. They admit Spin-c gauge data since a has odd order. Use compatible product connections and the same local branch models for each j.",
        "calculation":"The torsion contribution to ell is f a + a²/2, since p1(V)=(f+a)². Relative to j=0, both coarse sources shift by delta=−8j H a−4j² a². The cross cup changes by delta(2 lambda+ell−77 f²−8 H²)+delta². The sphere squares vanish and the lens has no degree-six differential character. The sole top term is −8j H f a². The transgression forms have identical local densities under the flat change and the associated cover integrals cancel. Thus the relative turns are −8j/3 modulo one. The changes cube to unity, so the cover check by itself misses them.",
        "turns_for_j_0_1_2":list(map(str,turns)),
        "trivial_mixed_gauge_control":[str(branched_lens_probe(j,0)) for j in range(3)],
        "vacuum_control":"For V138's combined horizontal-plus-vertical character with no independent deck twist, the t-cover uses the diagonal free kernel. The branch line is the sphere degree-one line with no separate lens twist. For the product lens and sphere data with the original gauge plane f, ell=0 and H²=f²=0. The coarse source characteristics vanish, and for the split product with flat cover torus the physical four-form curvatures vanish. Both characters are topologically trivial, giving zero turns in this normalization. The nonzero lens test changes the external gauge background and the cover.",
    }


def magnetic_balance():
    H,a = sp.symbols("H a")
    sources = [sp.expand(v-4*(H+a)**2) for v in smooth.source(h,ell)]
    pushforward = [value.coeff(H,1) for value in sources]
    transverse = sp.expand(sources[0]+2*sources[1])
    if pushforward != [-8*a,-8*a] or transverse != sp.expand(3*lam-96*h*h-12*(H+a)**2):
        raise ValueError("the coarse product sources or their sum changed")
    # In the mixed lens use ell=f*b, and in the pure lens use ell=0.
    # Here b denotes the lens line in the mixed gauge plane.
    f,b = sp.symbols("f b")
    examples = {}
    for name,spin_class in (("mixed",f*b),("pure",0)):
        reduced = [sp.Poly(y.subs({ell:spin_class,lam:0,h:0}).expand().subs(H**2,0),
                           H,a,f,b,modulus=3).as_expr() for y in sources]
        if name == "mixed":
            reduced = [v.subs(a**2,0) for v in reduced]
        current = reduced[1]
        if not sp.Poly(reduced[0]+2*current,H,a,f,b,modulus=3).is_zero:
            raise ValueError("a tested current does not cancel both magnetic equations")
        examples[name] = {"sources_mod_three":list(map(str,reduced)),"W_b_mod_three":str(current)}
    return {
        "sphere_pushforward_before_reduction":list(map(str,pushforward)),
        "transverse_source":str(transverse),
        "examples":examples,
        "proof":"Integrating either integral source over S²_H gives −8a=a in order-three cohomology. A nonzero underlying torsion class therefore requires a current. With b=(2,−1), W_b=Z2 cancels both integral sources if and only if Z1+2Z2=0. On both lens tests this holds since lambda, h² and H² vanish topologically and 3a=0. The resulting classes are H a−f b on the mixed test and H a−a² on the pure test. They admit signed geometric representatives using a regular sphere point and the standard embedded lens subspaces dual to powers of the lens generator. They describe integral charge balance on the seven-dimensional probes. An electric coupling and the anomaly of physical strings would still enter a sourced comparison.",
        "source_free":"In the split product family with all gauge data basic, integral source freedom forces a to have trivial characteristic class and both basic smooth characteristics to vanish. Even if the flat line then has nonzero holonomy, every term in the relative product pairs a flat character with a zero characteristic class. The relative phase is zero on this source-free subfamily.",
    }


def coarse_kernel_control():
    # Keep f and its matching vector plane fixed and turn on only j*a
    # in D. Unlike the mixed eta test, here the gauge plane has no a.
    # On the product Q=S² x S² x L3 the order-three class H*a is
    # detected by integration along S²_H. The ramification map sends
    # H to 3 E0, including in integral Borel cohomology.
    rows = []
    for j in range(3):
        source = -8*j % 3
        current = source
        rows.append({
            "twist":j,
            "coarse_coefficients_on_H_a":[source,source],
            "pulled_back_coefficients_on_E0_a":[3*source%3,3*source%3],
            "current_b_on_H_a":current,
            "after_current":[(source+2*current)%3,(source-current)%3],
        })
    return {
        "rows":rows,
        "geometry":"Keep the mixed lens geometry but take the sphere gauge plane f and determinant f, with no mixed gauge line. Then ell=0, lambda is zero integrally, and a² vanishes topologically on L³. In Q the component H a is nonzero by the integral sphere pushforward. At any one branch point the coarse Thom class H pulls back to 3E0 because the normal coordinate is cubed. Hence H a pulls back to zero for 3a=0 even as an integral equivariant class.",
        "consequence":"The coarse rule imposes an extra magnetic constraint in this example despite the vanishing relative phase and the vanishing pulled-back integral charge. Consequently a coarse tensor trivialization is additional physical data. It cannot be inferred from the orbifold Bianchi test alone. At j=0 the example reduces to the original source-free control.",
    }
