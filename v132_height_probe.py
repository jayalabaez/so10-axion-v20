"""Primitive K3 height witnesses and the cost of a Morrison-Park presentation."""

import sympy as sp


def mp_coefficients(b, c0, c1, c2, c3):
    f = c1*c3-b**2*c0-c2**2/3
    g = c0*c3**2-c1*c2*c3/3+2*c2**3/27-2*b**2*c0*c2/3+b**2*c1**2/4
    return sp.expand(f), sp.expand(g)


def verify_mp_identities():
    b, c0, c1, c2, c3 = sp.symbols("b c0 c1 c2 c3")
    f, g = mp_coefficients(b, c0, c1, c2, c3)
    xq, yq = c2/3, b*c1/2
    fx, gx = (expr.subs(c0,0) for expr in (f,g))
    slope = sp.cancel((3*xq**2+fx)/(2*yq))
    xp = c3**2/b**2-2*c2/3
    yp = -c3**3/b**3+c2*c3/b-b*c1/2
    if (sp.expand(yq**2-xq**3-fx*xq-gx) != 0 or slope != c3/b
            or sp.cancel(slope**2-2*xq-xp) != 0 or sp.cancel(slope*(xq-xp)-yq-yp) != 0):
        raise ValueError("the section doubling identity failed")
    if sp.expand((4*f**3+27*g**2).subs({c0:0,c1:0})) != 0:
        raise ValueError("the claimed degenerate cubic is smooth")
    a, u, v, A, B = sp.symbols("a U V A B")
    # Start with V²=U³+a⁴AU+a⁶B, and take the scale a to equal the
    # primitive height-atlas denominator. This is a conditional converse.
    ff, gg = mp_coefficients(sp.Integer(1), -a**4*A-3*u**2/4, -2*v, -3*u/2, sp.Integer(0))
    relation = u**3+a**4*A*u+a**6*B
    if sp.expand(ff-a**4*A) != 0 or sp.expand(gg.subs(v**2,relation)-a**6*B) != 0:
        raise ValueError("the conditional nonminimal presentation failed")


def presentation_degrees(n):
    if n < 0:
        raise ValueError("the intersection with the zero section must be nonnegative")
    # Let m=deg b, delta=deg a. In this class of nonminimal presentations,
    # n <= m+delta; 0 != c0 forces m <= 4+2 delta for a primitive P.
    general = max(0,(n-4+2)//3)
    coordinate_divisible = max(0,(n-4+1)//2)
    return {
        "P_dot_O": n,
        "minimal_model_c0_c1_degree_upper_bounds": [8-2*n,6-n],
        "primitive_general_scale_degree_lower_bound": general,
        "primitive_coordinate_divisible_scale_degree_lower_bound": coordinate_divisible,
        "scale_degree_upper_bound_given_any_section": n,
    }


def global_scale_bounds(target_sf, correction):
    # Section height = 2 Kbar + 2 (P.O) - correction*S.
    kbar = (2,6)
    doubled = [target_sf[0]+correction-2*kbar[0],target_sf[1]-2*kbar[1]]
    if any(i % 2 for i in doubled):
        raise ValueError("the section intersection does not give an integral F4 divisor")
    intersection = [i//2 for i in doubled]
    deficit = [n-2*k for n,k in zip(intersection,kbar,strict=True)]
    return {
        "section_intersection_divisor_S_F":intersection,
        "primitive_scale_divisor_lower_bounds_S_F":[max(0,(i+2)//3) for i in deficit],
        "coordinate_divisible_scale_divisor_lower_bounds_S_F":[max(0,(i+1)//2) for i in deficit],
    }


def k3_lattice_witness(height):
    """Compute the Shioda projection from a primitive frame embedding."""
    if height not in (37,148):
        raise ValueError("expected one of the frozen heights")
    unit = sp.eye(10)
    # Ambient coordinates are eight orthonormal negative axes and p,q in U.
    # D6 is the even-sum sublattice in the first six E8 axes.
    form = sp.diag(*([-1]*8),1,1)
    form[8,8] = form[9,9] = 0
    form[8,9] = form[9,8] = 1
    roots = [unit[:,i]-unit[:,i+1] for i in range(5)] + [unit[:,4]+unit[:,5]]
    g = unit[:,8]-74*unit[:,9] if height == 148 else unit[:,0]+unit[:,6]+unit[:,8]-18*unit[:,9]
    basis = sp.Matrix.hstack(*roots,g)
    gram = basis.T*form*basis
    root_gram, cross = gram[:6,:6], gram[:6,6]
    correction = -(cross.T*root_gram.inv()*cross)[0]
    norm = gram[6,6]+correction
    if norm != -height or root_gram.det() != 4 or abs(gram.det()) != 4*height:
        raise ValueError("the projected generator or D6 determinant changed")
    fold = sp.diag(1,1,1,1,1,-1,1,-1,1,1)
    if (fold*roots[-2] != roots[-1] or fold*g != g or fold.T*form*fold != form):
        raise ValueError("the spinor-branch transposition fails to preserve the frame")
    return {
        "height":height, "generator_coordinates":list(map(int,g)),
        "frame_gram_matrix":[list(map(int,row)) for row in gram.tolist()],
        "NS_discriminant_absolute":int(abs(gram.det())), "root_correction":int(correction),
        "section_intersection_with_zero":int((height+correction-4)/2),
        "root_lattice":"D6", "primitive_MW_rank":1, "MW_torsion_order":1,
        "component":"identity" if correction == 0 else "near_vector",
    }


def build_height_probe(v91, v102, v119, v131):
    targets = v102["target_height_pole_atlas"]["target_sections"]
    c = v119["tensor_lattice_and_tadpole_constraints"]["fixed_continuous_factorization"]["embeddings"]["even_U"]["c"]
    target = v91["tensor_cone"]["F4_lattice_map"]["new_c_maps_to"]
    if ([(-c[1]),-c[0]-2*c[1]] != target or target != [148,768]
            or v131["conditional_fibre_candidate"]["candidate_charge_in_effective_orientation"] != [-1,0]
            or [row["height"] for row in targets] != [37,148]):
        raise ValueError("the frozen fibre class or candidate height has changed")
    verify_mp_identities()
    results = {}
    for row in targets:
        h, n = row["height"], row["P_dot_O"]
        lattice = k3_lattice_witness(h)
        if lattice["section_intersection_with_zero"] != n or lattice["component"] != row["component"]:
            raise ValueError("the example fails to match the required D6 component")
        results[str(h)] = {"presentation":presentation_degrees(n), "complex_K3_example":lattice,
                           "conditional_global_F4_bounds":global_scale_bounds(
                               row["conditional_height_divisor_S_F"],lattice["root_correction"])}
    return {
        "height_divisor_by_displayed_normalization":target, "fibre_slice_results":results,
        "scope":"The existence result concerns separate complex elliptic K3 surfaces, one witness per primitive height convention. The frozen Jacobian over C(X)(T), the compact threefold and the string theory require additional data.",
        "K3_lattice_argument":"In the K3 lattice choose U_ell for the elliptic fibration and E8(-1) plus a second U=(p,q) for its frame. D6 consists of all integral even-sum vectors in the first six E8 axes, and is saturated there since the remaining axes are zero. Extending by g with p-coordinate one preserves saturation. A generic period perpendicular to the resulting primitive hyperbolic rank-nine sublattice gives that exact Neron-Severi lattice. An elliptic chamber for U_ell gives a section and frame. The squared norm in the frame outside D6 is bounded above by -h times the square of the g coefficient, so its roots are precisely D6, giving one geometric I2* fibre. NS/Triv is free cyclic on g, and the negative squared norm of its Shioda projection is the computed height. The even sign change on axes 6 and 8 swaps the two spinor nodes and fixes g; this last statement is a lattice compatibility test, not Galois descent of a surface.",
        "holomorphic_MP_obstruction":"On the ruling P1 the minimal fundamental bundle has degree 2. For a scale section a of degree delta taking f',g' to a^4 A,a^6 B, let m=deg b. The Morrison-Park coefficients c0,c1 have degrees 4(2+delta)-2m and 3(2+delta)-m. On scaling down the section its projective third coordinate is ab, so the reduced pole divisor degree n is at most m+delta. If c0=c1=0 then the generic discriminant vanishes. For delta=0 the two target upper degree bounds are both negative, excluding any ordinary holomorphic minimal presentation with this marked section even without a primitivity assumption.",
        "primitive_nonminimal_bound":"If c0=0 on a nonsingular generic fibre then c1 and b are nonzero and the claimed generator is twice the rational point (c2/3,b c1/2), by the tangent slope c3/b. Thus for a primitive marked section m<=4+2 delta, whence n<=4+3 delta. If a^2 and a^3 divide the section numerators so that b suffices after scaling, n<=4+2 delta. No common-factor normalization was assumed for the first bound.",
        "global_F4_derivation":"For a global holomorphic presentation on a flat crepant F4 realization with the stipulated sole Cartan divisor S, the section intersection class Z=(height+correction*S)/2-Kbar. Along every prime divisor, comparison of integral section coordinates gives Z <= [b]+D, where D=[a]. Nonzero c0 gives 2[b] <= 4(Kbar+D). Thus 2Z-4Kbar <= 6D. If a^2 and a^3 divide both numerators then Z <= [b] and 2Z-4Kbar <= 4D. Effective F4 classes have nonnegative S,F coefficients; taking ceilings separately yields the stated necessary bounds. This uses divisorial valuations and makes no assertion about base points in codimension two.",
        "conditional_upper_construction":"Conversely given the V102 primitive coordinates (U,V,Z) satisfying V^2=U^3+Z^4 A U+Z^6 B, choose a=Z, b=1,c3=0,c2=-3U/2,c1=-2V,c0=-a^4 A-3U^2/4. These are globally holomorphic forms on P1 in the prescribed degrees. The resulting MP coefficients are exactly a^4 A and a^6 B and its displayed point is (U,V). This bounds the required scale degree by n if the target section exists.",
        "primary_sources":["https://arxiv.org/abs/1606.07444","https://arxiv.org/abs/alg-geom/9502005",
                           "https://arxiv.org/abs/0907.0298"],
    }
