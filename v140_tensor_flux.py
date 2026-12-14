"""Compact flux sum, gauge measure and torsion Gauss law for the polarized U pair."""

from fractions import Fraction
from itertools import product
from math import gcd

import mpmath as mp
import sympy as sp

from v140_tensor_spectrum import thermal_log_oscillators
from v139_branched_tensor import d, ell, h, lam, smooth


def spatial_grams(lengths,area):
    if len(lengths) != 3 or min(*lengths,area) <= 0:
        raise ValueError("three positive spatial lengths and a positive area are required")
    volume = lengths[0]*lengths[1]*lengths[2]
    two = [area*length**2/volume for length in lengths]+[volume/area]
    three = [volume/(area*length**2) for length in lengths]+[area/volume]
    return two,three


def measure_certificate():
    # Gamma0 and Gamma1 are spatial Gram determinants. The time-circle
    # harmonic summands use dt/beta, giving beta^-1 for each squared norm.
    beta,k,mu = sp.symbols("beta K mu",positive=True)
    spatial = sp.symbols("g0:3",positive=True)
    ranks = [1,3,4]
    factors = []
    for degree,rank in enumerate(ranks):
        lower = ranks[degree-1] if degree else 0
        determinant = beta**(rank-lower)*spatial[degree]
        if degree:
            determinant *= spatial[degree-1]
        factors.append((k*mu**(2*(3-degree)))**(rank+lower)*determinant)
    # Squared gauge volume times squared temporal nonzero-mode factor.
    norm_square = sp.factor(factors[2]*factors[0]/factors[1]/(mu*beta)**4)
    target = (k/beta)**4*spatial[2]
    if sp.simplify(norm_square-target) != 0:
        raise ValueError("the reducible gauge measure disagrees with canonical quantization")
    return {
        "spatial_betti_0_to_5":[1,3,4,4,3,1],
        "euclidean_betti_0_to_3":[1,4,7,8],
        "measure_squared":str(norm_square),
        "hilbert_space":"On X5=T³ × (T²/C3), topologically T³ × S², take the direct sum over m in Z⁴ of L²((R/Z)⁴) times the oscillator Fock space. Magnetic flux m is the characteristic class of the compact two-form. The four flat holonomies b are integrated with unit Haar volume. Their Fourier basis exp(2 pi i n.b) gives electric n in Z⁴. These are free lattices with no torsion on X5.",
        "gram":"Let V=l1*l2*l3 and A be the actual quotient area. Unit-period two-forms have diagonal Gram G2=(A*l_i²/V, V/A), ordered by the three complementary coordinate two-tori then the internal sphere. In the integral Poincare dual basis G3=G2^(-1). The flux energy is pi [K m^T G3 m + n^T G3 n / K]. Electric-magnetic exchange sends K to 1/K and swaps the two integer sums. This is a free-sector identity and may leave the physical gauge cone.",
        "measure":"On S¹_beta × X5 use the p=2 gauge volume including the reducible scalar transformation. In physical units 2pi B has period 2pi and coupling squared 2pi/K. Harmonic determinants for degrees 2,1,0 enter with powers 1/2,−1/2,1/2 and scales K mu², K mu⁴, K mu⁶. The purely temporal nonzero tower contributes (mu beta)^(-2) using the primed circle determinant. Their product is (K/beta)² sqrt(det G2). This is exactly the Poisson prefactor for summing temporal winding at fixed magnetic flux. The scale mu cancels.",
    }


def compact_scalar_certificate(coarse_sources):
    # For basic external data D is pulled from the internal sphere, D²=0.
    # Rows are the electric source of B1 and the Bianchi source of B1.
    basic = smooth.source(h,ell)
    if [str(sp.expand(y-4*d*d)) for y in basic] != coarse_sources:
        raise ValueError("the V139 coarse tensor sources changed")
    forms = list(reversed(basic))
    rows = [[int(form.coeff(ell)),int(2*form.coeff(h,2)),int(24*form.coeff(lam))]
            for form in forms]
    matrix = sp.Matrix(rows)
    minors = [abs(int(matrix[:,cols].det())) for cols in ((0,1),(0,2),(1,2))]
    order = gcd(*minors)
    if rows != [[-1,-38,24],[2,-116,24]] or order != 24:
        raise ValueError("the external spin-probe charge lattice changed")
    generator = sp.Matrix([2,1])/order
    if any(value.q != 1 for value in matrix.T*generator):
        raise ValueError("a probe detects the proposed common period")
    return {
        "four_dimensional_kinetic":"For the normalized area form omega, integral omega=1 and ||omega||²=1/A. Put B1=B_four+phi1 omega. The resulting three-form kinetic coefficient is pi K A. A compact multiplier phi2 imposes dH_four=Z1 using −2 pi i integral phi2(dH_four−Z1). Integrating out H_four gives pi/(K A) for ||d phi2||². Both phi have period one. For theta_i=2 pi phi_i the coefficients in (1/2) f_i² ||d theta_i||² are f1²=K/(2 pi A), f2²=1/(2 pi K A).",
        "angle_couplings":"In the stated inverse-line convention the external response is 2 pi i integral (phi1 Z2 + phi2 Z1). The plus sign for the first term follows by integration by parts of −F wedge C2 on a trivial patch. For a nontrivial electric characteristic the flat angle couples by the integral differential cup.",
        "probe_numbers":["integral ell","integral h²/2","integral lambda/24"],
        "charge_rows_phi1_phi2":rows,
        "absolute_minors":minors,
        "common_shift_order":order,
        "generator_in_period_one_coordinates":[str(value) for value in generator],
        "probe_scope":"On a smooth closed spin four-manifold the intersection form is even, and −integral lambda/12 is the quaternionic spin Dirac index counted in complex dimensions, hence even. The three probe numbers are separately realized by a unit Spin instanton on S4, by h=A+B with the same real gauge plane on S² × S², and by an oriented K3 with trivial gauge data. The first vector is primitive, and the gcd of the maximal minors gives the order of the common shift group of these bulk couplings. This is an external-probe statement. Nonzero total charges need balancing insertions. It does not imply an exact symmetry or a potential for either scalar in the interacting vacuum.",
    }


def theta_sum(coefficient,cutoff):
    if coefficient <= 0 or cutoff < 0:
        raise ValueError("theta sums require positive coefficients and nonnegative cutoffs")
    coefficient = mp.mpf(coefficient)
    value = 1+2*mp.fsum(mp.exp(-mp.pi*coefficient*n*n) for n in range(1,cutoff+1))
    first = mp.exp(-mp.pi*coefficient*(cutoff+1)**2)
    ratio = mp.exp(-mp.pi*coefficient*(2*cutoff+3))
    return value,2*first/(1-ratio)


def flux_log_trace(lengths,area,k,beta,cutoff,*,winding=False):
    if k <= 0 or beta <= 0:
        raise ValueError("the modulus coefficient and inverse temperature must be positive")
    g2,g3 = spatial_grams(lengths,area)
    coefficients = [beta*k*g for g in g3]
    prefactor = 0
    if winding:
        coefficients += [k*g/beta for g in g2]
        prefactor = mp.log(mp.fprod(g2)*(k/beta)**4)/2
    else:
        coefficients += [beta*g/k for g in g3]
    sums = [theta_sum(c,cutoff) for c in coefficients]
    # For every factor theta >= 1, the omitted positive theta tail also
    # bounds the log error. The same argument applies after Poisson summation.
    return prefactor + mp.fsum(mp.log(v) for v,_ in sums),mp.fsum(err for _,err in sums)


def thermal_certificate():
    with mp.workdps(50):
        lengths = (mp.mpf(1),)*3
        area = mp.sqrt(3)/6
        k,beta = mp.mpf(1)/4,mp.mpf(1)
        flux,flux_error = flux_log_trace(lengths,area,k,beta,18)
        winding,winding_error = flux_log_trace(lengths,area,k,beta,18,winding=True)
        dual,_ = flux_log_trace(lengths,area,1/k,beta,18)
        oscillators,osc_error = thermal_log_oscillators(10)
        if (abs(flux-winding) > flux_error+winding_error+mp.mpf("1e-45")
                or abs(dual-flux) > mp.mpf("1e-45") or flux_error+osc_error >= mp.mpf("1e-15")):
            raise ValueError("the thermal trace failed duality or its truncation target")
        return {
            "inputs":"Illustrative dimensionless box beta=L=l1=l2=l3=1, t=sqrt(2), K=1/4. Zero external sources. The Hamiltonian vacuum energy is normal ordered for this comparison.",
            "theta_cutoff":18,"thermal_box_cutoff":10,
            "log_flux_canonical":mp.nstr(flux,16),"log_flux_winding":mp.nstr(winding,16),
            "log_flux_dual":mp.nstr(dual,16),"log_oscillators":mp.nstr(oscillators,16),
            "log_partition":mp.nstr(flux+oscillators,16),
            "partition":mp.nstr(mp.exp(flux+oscillators),16),
            "log_truncation_bound":mp.nstr((flux_error+osc_error)*mp.mpf("1.001"),8),
            "method":"The oscillator sum is −2 sum log(1−exp(−beta omega)) over the five cover integers except the origin. Use omega²=(2pi)²[sum (p_i/l_i)² + 4(m²+mn+n²)/(3L²)]. The omitted shells of maximum norm r contain (2r+1)^5−(2r−1)^5 points. In the unit box omega >= 2pi sqrt(2/3) r, giving a geometric tail bound. Theta tails use the first omitted term and the next-term ratio. Bounds concern truncation before rounding the displayed 50-digit working-precision results.",
        }


def gauss_sector(j,current):
    # In the lens control both spatial source classes equal j H a.
    # Fuse a b=(2,-1) current of class current*H*a before imposing Gauss.
    magnetic = (j+2*current)%3
    electric = (j-current)%3
    z = sp.Symbol("z")
    total = sum(z**((electric*n)%3) for n in range(3))
    projector = sp.rem(total,z*z+z+1,z)/3
    return {
        "twist":j,"current":current,"magnetic_mod3":magnetic,"electric_mod3":electric,
        "electric_projector":int(projector),
        "passes_charge_constraints":magnetic == 0 and projector == 1,
    }


def gauss_certificate(control):
    rows = [gauss_sector(j,w) for j,w in product(range(3),repeat=2)]
    supported = [[row["twist"],row["current"]] for row in rows if row["passes_charge_constraints"]]
    if supported != [[r["twist"],r["current_b_on_H_a"]] for r in control["rows"]]:
        raise ValueError("the quantum charge projection disagrees with V139")
    return {
        "sectors":rows,"allowed_twist_current_pairs":supported,
        "background":"On the spatial product S²_H × L³(3) take the V139 coarse-kernel control, with zero underlying gauge instanton class and the same order-three line a. Both sources have class j H a. On S¹ × X5 the temporal torsion sectors in H³ have order three and are paired with H⁴(X5) through lens linking. The torsion gauge-volume divisor |Tor H²| is also three.",
        "derivation":"The magnetic constraint requires a trivialization of the first integral source. The electric sum is (1/3) sum over n=0,1,2 of exp(2 pi i n(j−w)/3). Here w H a is the current multiplied by b=(2,−1). Thus the torsion projector suppresses unmatched electric charge. In particular there is no extra factor of three in the source-free partition function. The two constraints are logically separate even when their residues coincide.",
        "scope":"A passing entry describes charge compatibility only. A current insertion still needs a physical string Hilbert space, its worldsheet fields and the electric anomaly cancellation. No independent electric and magnetic torsion labels are multiplied into the state count.",
    }


def source_section(u,v,coefficient,cutoff=18):
    """One conjugate pair of harmonic three-form backgrounds, with unit intersection."""
    return mp.fsum(mp.exp(-mp.pi*coefficient*(m+u)**2-2*mp.pi*mp.j*m*v)
                   for m in range(-cutoff,cutoff+1))


def response_certificate():
    with mp.workdps(50):
        u,v = mp.mpf(1)/5,mp.mpf(1)/3
        k = mp.mpf(1)/4
        reference = source_section(u,v,k)
        changed = source_section(u+1,v,k)
        error = abs(changed/reference-mp.exp(2*mp.pi*mp.j*v))
        periodic = abs(source_section(u,v+1,k)-reference)
        if max(error,periodic) > mp.mpf("1e-45"):
            raise ValueError("the anomaly-line transition check failed")
    return {
        "connection":"For topologically trivial flat source representatives C1,C2 the flux factor is sum_m exp(−pi K ||m+C1||²−2 pi i integral m wedge C2), with m the integral harmonic three-form flux. The phase sign is chosen for the compensating line. In a unit intersection pair (u,v) the transition under u→u+1 is exp(+2 pi i v) by reindexing, and v→v+1 acts trivially. Use the compatible connection d−2 pi i u dv.",
        "comparison":"For the u loop the holonomy includes the inverse of the transition and is exp(−2 pi i v). For the v loop it is exp(+2 pi i u). With the loop direction first, V139's positive cup gives the opposite two exponents, by integrating the winding of one source against the other. The coefficients extend by bilinearity in the integral intersection pairing. This is an inverse-line check in the continuous flat sector. V139 supplies the background torsion refinement, while the torsion Gauss test checks charge selection separately.",
        "test_u_v":["1/5","1/3"],
        "inverse_holonomy_turns":[str((-Fraction(1,3))%1),str(Fraction(1,5))],
    }


def gaussian_source_certificate():
    # On the exact subspace choose one unit vector. Its Hodge dual is
    # coexact. A source pair has components e1,w1 and e2,w2 in this frame.
    k = sp.Symbol("K",positive=True)
    u,e1,e2,w1,w2 = sp.symbols("u e1 e2 w1 w2",real=True)
    exponent = -k*((u+e1)**2+w1**2)-2*sp.I*u*w2
    saddle = -e1-sp.I*w2/k
    integrated = sp.expand(exponent.subs(u,saddle))
    if sp.expand(exponent-integrated+k*(u-saddle)**2) != 0:
        raise ValueError("invalid source completion of the square")
    dual = integrated.subs({k:1/k,e1:e2,w2:w1,w1:w2},simultaneous=True)
    if sp.simplify(integrated-dual-2*sp.I*(e1*w2-e2*w1)) != 0:
        raise ValueError("the local polarization change is inconsistent")
    return {
        "domain":"Use a compact Euclidean six-dimensional quotient with V139 periods, invariant Hodge domain and fixed positive K. The total source classes must vanish integrally for the unsourced Gaussian amplitude. For topologically trivial differential sources choose global three-form representatives C1,C2 modulo integral closed forms. Their four-form curvatures need not be zero. The Euclidean sign below selects the inverse of the V139 background line.",
        "integrand":"For integral normalized curvature F of a compact two-form B set H1=F+C1. Use exp(−pi K ||H1||² − 2 pi i integral F wedge C2). Varying B gives d(K star H1+i C2)=0, so H2=i K star H1 obeys dH2=dC2 and dH1=dC1. The Lorentzian relation uses star²=+1 in place of Euclidean star²=−1.",
        "hodge_split":"Decompose C_i=c_i+e_i+w_i into harmonic, exact and coexact parts. The lattice sum is over harmonic m. Integrating over the exact fluctuations multiplies the source-free oscillator measure by exp[−pi(K||w1||²+||w2||²/K)+2 pi i integral e1 wedge w2]. This follows by completing the square because −star w2 is exact. The remaining harmonic factor is the theta section of c1,c2.",
        "exact_mode_exponent_over_pi":str(integrated),
        "polarization_change":"Poisson summation in the unimodular skew intersection lattice of free H³ gives the harmonic factor K^(−b3/2) exp(2 pi i integral c1 wedge c2) when exchanging c1,c2 and K with 1/K. The exact-mode phase supplies the rest of integral C1 wedge C2. The harmonic gauge measure contributes K^(b2−b1+b0) in the ratio. Together the coupling factor is K^(chi/2), which is one for a thermal circle product. This compares polarizations, with a fixed gauge-volume convention.",
        "charge_projection":"A nonzero magnetic class prevents a global trivialization. Integrating over flat B shifts in H²(M;R/Z) pairs the electric characteristic in H⁴(M;Z) with every flat character. The compact-group average is zero unless that full integral class vanishes. For a trivial total source, the finite measure factor is |Tor H³(M)|/|Tor H²(M)|. On S¹ times X5 the Kunneth formula reduces this to |Tor H³(X5)|, in agreement with the finite flux Hilbert space.",
    }


def torsion_heisenberg():
    # Algebraic control on X5=L³(3) x T². This is separate from the
    # physical spatial quotient, whose H³ is torsion-free in the two boxes.
    labels = list(product(range(3),repeat=2))
    def pairing(x,y):
        return (x[0]*y[1]-x[1]*y[0])%3

    def add(x,y):
        return ((x[0]+y[0])%3,(x[1]+y[1])%3)

    # Translation U(x)|z>=|z+x>, clock V(y)|z>=zeta^L(z,y)|z>.
    # Verify the commutator and nondegeneracy on every label.
    if any((pairing(add(z,x),y)-pairing(z,y)-pairing(x,y))%3
           for x,y,z in product(labels,repeat=3)):
        raise ValueError("the torsion flux commutator changed")
    characters = {tuple(pairing(z,y) for z in labels) for y in labels}
    if len(characters) != len(labels):
        raise ValueError("degenerate torsion pairing")
    return {
        "auxiliary_space":"L³(3) × T² with T² an ordinary torus, used only as a torsion algebra check.",
        "torsion_group":"C3 × C3",
        "linking_matrix_numerators_mod_three":[[0,1],[2,0]],
        "states":len(labels),"distinct_clocks":len(characters),
        "proof":"The generators are the lens torsion two-class times each torus one-class. Linking is the product of lens linking 1/3 and the skew torus pairing. Translations and clocks obey V(y)U(x)=exp(2 pi i L(x,y)) U(x)V(y). Nine distinct characters and transitive translations give an irreducible nine-state space. Counting simultaneous electric and magnetic torsion labels would yield 81 and would violate this commutator.",
    }
