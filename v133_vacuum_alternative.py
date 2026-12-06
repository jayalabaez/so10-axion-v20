"""Test flat crystallographic alternatives and a rigid SO(5) wall Higgs sector."""

from collections import Counter
from itertools import combinations, product

import sympy as sp


def rotating_stabilizers():
    # det(1-R)=2-tr(R); every affine translation offset is conjugate to zero.
    traces = {2:-2,3:-1,4:0,6:1}
    return {str(n): {
        "fixed_points_of_generator":2-trace,
        "chi_on_spin_double":6 % (2*n),
        "current_needed_on_spin_double":-6 % (2*n),
        "ordinary_degree_four_image":sorted({4*i % (2*n) for i in range(n)}),
    } for n,trace in traces.items()}


def add_weights(left,right):
    return tuple((a+b)%3 for a,b in zip(left,right,strict=True))


def vector_weights(weak,color):
    # Entries contain the finite character and six times hypercharge.
    # Multiplicities are retained by the exterior square.
    return [(weak,3)]*2 + [(tuple(-k%3 for k in weak),-3)]*2 + [
        (color,-2)]*3 + [(tuple(-k%3 for k in color),2)]*3 + [((0,0),0)]


def adjoint_projector(weak,color,target):
    vector = vector_weights(weak,color)
    return Counter(ya+yb for ((a,ya),(b,yb)) in combinations(vector,2)
                   if add_weights(a,b) == target)


def direct_twists():
    characters = list(product(range(3),repeat=2))
    census = Counter()
    pure_site_minimum = 3
    for w,c in product(characters[1:], repeat=2):
        if w == c or add_weights(w,c) == (0,0):
            continue
        # Both characters are needed for common centralizer U(2) x U(3).
        if list(adjoint_projector(w,c,(0,0)).items()) != [(0,13)]:
            raise ValueError("unexpected vector centralizer")
        sigma = adjoint_projector(w,c,(2,0))
        if sum(sigma.values()) == 3 and any(abs(y)==6 for y in sigma):
            census["weak_doublet_and_charged_singlet"] += 1
        elif all(y%2 == 0 for y in sigma):
            census["two_color_triplets"] += 1
        elif len(sigma) == 1 and sum(sigma.values()) == 6:
            census["one_bifundamental"] += 1
        else:
            raise ValueError("unclassified adjoint chiral spectrum")
        for h in characters:
            residues = [(2-(w[0]+j*w[1])**2+(h[0]+j*h[1])**2) % 3 for j in range(3)]
            pure_site_minimum = min(pure_site_minimum,sum(q != 0 for q in residues))
    return dict(census),pure_site_minimum


def mod_three_degree_four(expression):
    f,n,d = sp.symbols("f n d")
    # f is pulled from a sphere; n and d are order-three classes.
    polynomial = sp.Poly(expression,f,n,d)
    terms = (f*n,f*d,n**2,n*d,d**2)
    return sum(int(polynomial.coeff_monomial(t)) % 3 * t for t in terms)


def magnetic_classes(enhanced):
    f,n,d = sp.symbols("f n d")
    if enhanced:
        planes,k = [f,0,n+d,n+d,n+d],2*n
    else:
        planes,k = [f+n,n,n+d,n+d,n+d],-n
    determinant = sum(planes)+2*k
    c2 = sum(a*b for a,b in combinations(planes,2))
    ell = -c2-2*sum(planes)*k-2*k*k
    lam = 2*(2*n)**2
    y1 = mod_three_degree_four(lam+2*ell-58*determinant**2)
    y2 = mod_three_degree_four(lam-ell-19*determinant**2)
    if mod_three_degree_four(y1+2*y2) != 0:
        raise ValueError("an independent lattice charge would be required")
    return y1,y2


def higgs_sector():
    # Normalize a nonzero v and quartic coupling to one for exact linear algebra.
    j = sp.Matrix([[0,-1],[1,0]])
    h = sp.diag(j,j,0)
    identity = sp.eye(5)
    flat = h+h**3
    potential = sp.trace(h**2)/2+sp.trace(h**4)/4+1
    coords = list(combinations(range(5),2))
    cols = []
    for i,k in coords:
        a = sp.zeros(5)
        a[i,k],a[k,i] = 1,-1
        deriv = a+a*h**2+h*a*h+h**2*a
        cols.append(sp.Matrix([deriv[r,s] for r,s in coords]))
    hessian_rank = sp.Matrix.hstack(*cols).rank()
    mass_rank = (h-sp.I*identity).rank()
    if flat != sp.zeros(5) or potential != 0 or h*h.H != h.H*h or (hessian_rank,mass_rank) != (4,3):
        raise ValueError("rigid F/D equations or ranks changed")
    return {
        "brane_group":"SO(5) Lie algebra on the fixed stratum with nontrivial color rotation",
        "new_chiral_field":"one wall adjoint H of SO(5), neutral under color and the external U(1)",
        "superpotential":"W_H = lambda v^2 Tr(H^2)/2 + lambda Tr(H^4)/4 + lambda v^4. Couple the surviving 5_+6 and 5_-6 by a nonzero mass coupling Phi_A^T (H-i v I) Phi_C at this wall.",
        "vacuum":"H=v diag(J,J,0), J=[[0,-1],[1,0]], with real v nonzero, vanishing other scalars and flat bulk connections. Trivial flat translations on the weak planes make this a compatible wall vev; the localized moment map commutator vanishes.",
        "adjoint_F_zero":flat == sp.zeros(5),"adjoint_D_zero":h*h.H == h.H*h,
        "superpotential_at_vacuum":str(potential),
        "adjoint_hessian_rank_out_of_10":hessian_rank, "broken_generators":10-hessian_rank,
        "bilinear_rank_out_of_5":mass_rank,
        "unbroken_connected_algebra":"u(2) + u(3) + u(1)_external",
        "massless_charged_vector_hyper_sector":"one weak doublet pair, the U(2) fundamental of external charge -6 and its dual of charge +6, with no colored partner or singlet in these hypers",
        "mass_check":"The matrix H-iv kills the +iv eigenspace and is invertible on the -iv and zero eigenspaces. Orthogonal pairing pairs the opposite eigenvalues. This is the exact mass matrix in the rigid zero-mode truncation. The full spectrum requires a regularized boundary problem for the Kaluza-Klein tower.",
    }


def build_vacuum_alternative(v132):
    fixed = v132["effective_string_phase"]["geometric_magnetic_source_test"]
    if fixed["required_transverse_current_at_z00"] != 2 or v132["bulk_and_fibre"]["perturbative_calibration"]["matching_sign"] != "plus_b":
        raise ValueError("the V132 fixed-point charge or tensor sign changed")
    profiles = rotating_stabilizers()
    census,minimum = direct_twists()
    f,n = sp.symbols("f n")
    y_direct = magnetic_classes(False)
    y_higgs = magnetic_classes(True)
    if y_higgs != (2*f*n,2*f*n) or y_direct[1] != n*n+2*f*n or minimum != 2:
        raise ValueError("unexpected C3 integral source or stabilizer test")
    sigma = adjoint_projector((0,0),(1,1),(2,0))
    vectors = adjoint_projector((0,0),(1,1),(0,0))
    if sigma or vectors != Counter({0:13,3:2,-3:2,6:1,-6:1}):
        raise ValueError("the enhanced bulk zero modes changed")
    return {
        "parent_core":v132["core_sha256"],"flat_rotation_tests":profiles,
        "classification":"A finite orientation-preserving linear isometry of a two-torus has integral trace 2cos(theta), so the nonidentity possibilities have order 2,3,4,6. For each of them 1-R is onto the torus, conjugating away any translation offset and leaving |det(1-R)| fixed points. On BC_(2n), the primitive spin plane has lambda=2v^2 and the -96 h^2 term vanishes. Only C3 has vanishing pure transverse residue. A free orientation-preserving affine quotient has translation holonomy only. With flat SU(2)_R and a spin sign, one invariant supercharge then implies both, and the flat torus Dirac index of every flat bundle is zero.",
        "direct_C3_twist_census":census, "minimum_nonzero_pure_Y2_sites_over_all_direct_twists":minimum,
        "direct_obstruction":"Keep the full original U2 x U3 as a flat centralizer. Its maximal torus forces the gauge holonomies to be Cartan, with weak and color characters w,c in F3^2 nonzero and unequal up to sign. Translation holonomies coincide and have cube one by the hexagonal rotation relations. At site j the corrected Y2 coefficient is 2-(w_A+j w_T)^2+(h_A+j h_T)^2 mod 3. At least two sites are nonzero even allowing every external twist. A smooth invariant embedded real codimension-four sheet has normal containing a trivial summand on a fixed point (only the vertical two-plane rotates); its ordinary oriented Thom restriction at that point is zero by self-intersection. Thus ordinary geometric sheets cannot remove these pure restrictions. Finite isotropy on internal degrees of freedom and more general sources are separate.",
        "direct_spectrum_obstruction":"For an 11 only weak doublets of Y=+/-1/2, color triplets (3,-1/3) and conjugates, and neutral SM singlets occur. Their cubic anomaly coordinates satisfy D3=A[SU3^2Y]+A[SU3^3]/6=0 and D1=Tr Y-4A[SU2^2Y]-6A[SU3^2Y]=0 for T(fund)=1/2. Complete frozen families and vectorlike localized multiplets have both zero. A Sigma weak branch has |D1|=1 from a single weak determinant, while the color and bifundamental branches have |D3|=1/2. Therefore flavor rephasings of the old 11s cannot give an anomaly-free four-dimensional SM matter census with unchanged anomaly-neutral walls in these direct lifts.",
        "proposed_C3_geometry":"Hexagonal torus C/(Z+omega Z), omega=exp(2 pi i/3). The cyclic group generated by multiplication by omega acts on both the vertical torus and the horizontal primitive L(3,1) test deck, with the corresponding internal rotation in each case. The spin half of the normal character is its square and an inverse SU2_R weight preserves one four-dimensional N=1 supercharge. The torus spin structure is periodic. The two translations both produce omega on the color planes; rotation likewise gives omega there, and both leave all five SO(5) vector coordinates fixed. The orientation-three fixed points form three separate sections. In particular their local gauge algebras include SO5 x U3 at two sites and SO11 at the third. This changes the frozen square vacuum.",
        "cohomology_classes":"On S2 x L3 x (vertical C3 Borel family) put N=u+x for the flat normal, d for the sign-replacement order-three line with translation character omega on each basis vector and trivial deck phases. f is the basic sphere class. The five Spin-c roots are (f,0,N+d,N+d,N+d), the vacuum line k=2N gives charge-two determinant h'=f+N. Gauge/normal lifts exist at odd order. With f^2=0 and 3N=3d=0 the gauge p1 is zero, ell=2 fN+N^2 and lambda=2N^2, hence Y1=Y2=2fN. The untwisted six-dimensional sphere flux is a background probe, not part of the four-dimensional Minkowski vacuum.",
        "corrected_integral_Y1_Y2":list(map(str,y_higgs)), "pure_fixed_charges_with_zero_flux":[0,0,0],
        "ordinary_sheets":"For sections j0,j1,j2 let E_i be the integral Thom class. N=E0+E1-2E2. Indeed the difference has fibre degree zero, and in the universal C3 Borel torus its torsion subgroup is C3_N+C3_d by abelianization and universal coefficients. Restrictions at j0,j1 distinguish N and d; d restricts with weights (0,1,2), and N with (1,1,1). The formula pulls back along the sum of the two C3 monodromies. Thus W_b=2 f(E0+E1-2E2) cancels both sources with b=(2,-1). Each f E_i is an actual invariant codimension-four section over a point of the sphere times the lens. They carry signed integer multiplicities (2,2,-4), with vanishing pure fixed-point restriction. At zero sphere flux no integral magnetic source is needed. String dynamics, electric response and regulator have not been specified.",
        "hyper_projector":"For each full vector 11 choose total intrinsic rotation weights m=0,1,2 on the positive A,B,C chirals respectively, and -1-m on their conjugates, with no flavor translations. Any external phase is included in this assignment. These cube-root flavor actions can be supplied in the diagonal hypermultiplet flavor circles and preserve the bulk Phi_minus Sigma Phi_plus coupling. The translations project out all color components. On the remaining SO5 vector only A+ and C- survive, with external charges +6 and -6. The common vector algebra has dimension 19 before the external U1 and the Sigma kernel is empty.",
        "rigid_higgs":higgs_sector(),
        "scope":"This constructs new rigid geometric gauge/Higgs data, solves their F/D conditions and the ordinary integral two-tensor source test on the specified family. The added wall adjoint and its potential, different torus and holonomies, and replacement wall spectrum are new inputs. Only the vector/Higgs sector is counted. The square-wall chiral families, neutral sector, discrete symmetries, quantum anomaly cancellation, supergravity and empirical vacuum requirements do not transfer.",
        "primary_sources":["https://arxiv.org/abs/hep-ph/0201086","https://arxiv.org/abs/1808.01334"],
    }
