"""4D instanton restriction of the V141 wrapped sector at the V134 wall."""

from itertools import combinations

import sympy as sp


def index(weights):
    """One Weyl index per unit instanton, with the fundamental giving one."""
    total = sum(x*x for x in weights)
    if total%2:
        raise ValueError("the selected weights do not form integral index data")
    return total//2


def gauge_restriction(group):
    # Joint eigenvalues of H0/(iv) and the index-one Cartan.
    if group not in ("color","weak"):
        raise ValueError("choose color or weak")
    cartan = (0,0,1,-1,0) if group == "color" else (1,-1,0,0,0)
    vector = [(0,0)]+[(sign*a,sign*c) for a,c in zip((1,1,2,2,2),cartan,strict=True)
                       for sign in (-1,1)]
    adj = [(a+b,x+y) for (a,x),(b,y) in combinations(vector,2)]
    broken = [x for a,x in adj if a]
    unbroken = [x for a,x in adj if not a]
    # The Higgs bilinear pairs the plane a in Phi_- with -a in Phi_+.
    mass_slots = []
    for a in (-2,-1,0,1,2):
        copies = index([x for weight,x in vector if weight == a])
        mass_slots.extend([a-1]*copies)
    return {
        "vector":index([x for _,x in vector]),
        "adjoint":index([x for _,x in adj]),
        "broken":index(broken),"unbroken":index(unbroken),
        "Higgs_pair_mass_eigenvalues_in_iv_units":mass_slots,
        "embedding_index":index([x for _,x in vector])//2,
    }


def family_restriction(group,representations,light,families):
    # V133 spinor four -> 2_0 + 1_1 + 1_-1. All mirrors are weak singlets.
    old = 0
    for _,spin,color,_,copies in representations:
        units = spin*int(abs(color)==3) if group == "color" else abs(color)*int(spin==4)
        old += copies*units
    after = sum(weak*int(abs(color)==3) if group=="color" else abs(color)*int(weak==2)
                for color,weak,_ in light)
    removed = 4 if group == "color" else 0  # two conjugate mirror masses per family
    if old-removed != after or after != 4:
        raise ValueError("the V133 mirror pairing is inconsistent with the V134 family")
    return families*old,families*after


def sector(group,family_data,light_data,wall,wrapping):
    g = gauge_restriction(group)
    families = light_data["families"]
    before,after = family_restriction(group,family_data["left_chiral_representations_per_family"],
                                      light_data["light_chiral_matter_color_weak_sixY_per_family"],families)
    slots = g["Higgs_pair_mass_eigenvalues_in_iv_units"]
    # Only the 11 in the V138 packet carries nonabelian index.
    if wall["per_site_representations"]["11_external_neutral_fermion_weight"] != 1:
        raise ValueError("the spectator normal charge changed")
    if (g["embedding_index"] != 1 or wrapping["right_tangent_after_quotient"] != "18*k"
            or wrapping["left_Fermi"] != "4*k" or g["adjoint"] != 18 or 2*len(slots) != 4):
        raise ValueError("the wrapped smooth count and the subgroup index do not match")
    # Entries = UV index, surviving light index, horizontal weight per mode.
    rows = {
        "gaugino":[g["adjoint"],g["unbroken"],-1],
        "orbit_tangent":[g["broken"],0,1],
        "orbit_dual":[g["broken"],0,-1],
        "three_wall_elevens":[3*g["vector"],0,-1],
        "bulk_Higgs_elevens":[2*len(slots),2*slots.count(0),1],
        "three_families_including_mirrors":[before,after,0],
    }
    counts = [sum(row[i] for row in rows.values()) for i in (0,1)]
    weights = [sum(row[i]*row[2] for row in rows.values()) for i in (0,1)]
    # Gauge-orbit Dirac masses and mirror masses have zero horizontal weight.
    # The dual block has a symmetric bilinear. Its Pfaffian in a unit
    # instanton gives one X- per two Weyl modes. Each spectator gives one.
    minus_dual = g["broken"]//2
    plus_higgs = len(slots)-slots.count(0)
    spurion = 2*(minus_dual+3)-2*plus_higgs
    if (weights[0]-weights[1]+spurion != 0 or (weights[0]+8)%3
            or g["broken"]%2 or counts[1] != 18):
        raise ValueError("wall mass saturation or horizontal phase mismatch")
    return {
        "restriction":g,"rows_UV_IR_horizontal":rows,"UV_IR_total":counts,
        "number_absorbed_by_bilinears":counts[0]-counts[1],
        "horizontal_UV_IR":weights,"mass_insertion_horizontal_weight":spurion,
        "Xminus_powers_at_Higgs_and_other_sites":[minus_dual+1,1,1],
        "Xplus_power_at_Higgs_site":plus_higgs,
        "gaugino_modes":g["unbroken"],"family_modes":after,"light_Higgs_modes":2*slots.count(0),
        "holomorphic_beta":3*g["unbroken"]//2-(after+2*slots.count(0))//2,
    }


def wall_restriction(family_data,light_data,wall,wrapping):
    data = {name:sector(name,family_data,light_data,wall,wrapping) for name in ("color","weak")}
    return {
        **data,
        "regime":"Restrict the wrapped b string to smooth, large 4D gauge instantons aligned with the unbroken group, at zero family and light Higgs values. Work below the compactification and wall thresholds, with the displayed nonzero V134 and V138 masses and no additional light charged states. This counts chiral indices and allowed mass contractions in the projected effective theory. It does not compute the six-dimensional intersection determinant or finite normalization.",
        "embedding":"Take the Cartan diag(1,−1,0,...) in either unitary block and divide the squared-weight trace by two. The 11 restricts to a fundamental and its dual plus singlets for either group, so p1(V)/2 has unit instanton magnitude. In the signed complexified basis the Higgs generator H0/(iv) has eigenvalues ±1,±1,±2,±2,±2,0. In the exterior square, nonzero sums of eigenvalues give the complex orbit tangent. The zero sums commute with H0. The unit vector trace gives index two, the adjoint gives 18.",
        "pairings":"Each broken gaugino mode pairs with an orbit-tangent mode through the Higgs mechanism. The derivative of the gauge orbit map multiplies each broken root by its nonzero H0 eigenvalue. The trace form pairs opposite roots of the dual block, and the real vector form pairs the two components of each spectator instanton index. The V134 matrix H0−iv pairs opposite vector eigenplanes except at +1. The V133 mirror terms remove two colored conjugate pairs per family. All breaking lines, neutral mediators and remaining spectator singlets have zero nonabelian index.",
        "transport":"Use V139 horizontal charges, keeping nonzero wall fields as transforming backgrounds. The bulk contributes −18+4=−14. The orbit and dual indices cancel in the horizontal sum, the three extra elevens contribute −6 and the family fermions have weight zero. Thus the full weight −20 agrees with the V141 tensor result −8 modulo three. X− and X+ carry horizontal weights +2 and −2. The mass insertions have the opposite weight to the removed modes. This identity is a spurion check. A charged condensate need not be invariant under an arbitrary external holonomy.",
        "topology":"For a smooth localized 4D sector on the one-point compactification S4 the determinant has h=0 since H²(S4)=0. The tangent Pontryagin number vanishes, and the product branch line has no external component. All such tensor charges from Z1,Z2 are therefore proportional to b. The trivial hypercharge and external bundles introduce no second angle. This excludes singular abelian defects, curved gravitational instantons and extra tensor couplings from the statement.",
    }


def selection_rules(light):
    # General full matrices in the Yukawas permit family-independent charges.
    # Q,U,D,L,E,N,Hu,Hd in signed color, weak dimension and six Y.
    labels = {(3,2,1):"Q",(-3,1,-4):"U",(-3,1,2):"D",(1,2,-3):"L",
              (1,1,6):"E",(1,1,0):"N"}
    # Down Higgs shares the gauge representation of L.
    rows = [(labels[tuple(rep)],*rep,3) for rep in light]+[("Hu",1,2,3,1),("Hd",1,2,-3,1)]
    r3 = dict(Q=2,U=1,D=1,L=2,E=1,N=1,Hu=3,Hd=3)
    b3 = dict(Q=1,U=-1,D=-1,L=0,E=0,N=0,Hu=0,Hd=0)
    axial = {name:(-2 if name in ("Hu","Hd") else 1) for name in r3}
    for op in (("Q","U","Hu"),("Q","D","Hd"),("L","N","Hu"),("L","E","Hd")):
        if [sum(table[f] for f in op) for table in (r3,b3,axial)] != [6,0,0]:
            raise ValueError("a displayed light Yukawa violates the test symmetries")
    anomalies = {}
    for group,adj in (("color",6),("weak",4)):
        totals = [adj*3,0,0]
        for name,color,weak,_,copies in rows:
            units = weak*int(abs(color)==3) if group=="color" else abs(color)*int(weak==2)
            for i,value in enumerate((r3[name]-3,b3[name],axial[name])):
                totals[i] += copies*units*value
        anomalies[group] = totals
    if anomalies != {"color":[0,0,12],"weak":[0,9,8]}:
        raise ValueError("the spurion selection rules changed")
    kc,kw,power = sp.symbols("kc kw p")
    solution = sp.solve([9*kw,2*power-2,12*kc+8*kw-4*power],[kc,kw,power],dict=True)
    if solution != [{kc:sp.Rational(1,3),kw:0,power:1}]:
        raise ValueError("unexpected analytic instanton channel")
    return {
        "scalar_charges_3R_3B_A":{name:[r3[name],b3[name],axial[name]] for name in r3},
        "theta_spurions_3R_3B_A":anomalies,"solution":{str(x):str(y) for x,y in solution[0].items()},
        "argument":"In the minimal renormalizable light theory take R(Hu,Hd)=1, R(Q,L)=2/3 and R(U,D,E,N)=1/3. Assign axial charge +1 to matter and −2 to Higgs fields. Use ordinary baryon number. The four Yukawas preserve these assignments. Include the unit-instanton factors as spurions of charge (R,B,A)=(0,0,12) for color and (0,3,8) for weak. A holomorphic term without matter insertions can only involve the Higgs invariant X=Hu wedge Hd, neutral moduli and the gauge factors. At powers kc,kw,p of the color factor, weak factor and X, the three equations are 3kw=0, 2p=2 and 12kc+8kw−4p=0. The unique solution kc=1/3, kw=0, p=1 is outside the analytic integer-instanton expansion. In particular there is no moduli-only term in that expansion.",
        "scope":"This is a holomorphic selection rule for the specified 4D light action with Yukawas only, inert moduli and no extra charged spurions apart from the gauge factors. It counts nonabelian anomalies. It does not postulate exact global symmetries of the ultraviolet theory. Higher-dimension wall operators, masses, nontrivial abelian or gravitational backgrounds, additional strong sectors and soft breaking can change the rule.",
    }


def massive_color_branch():
    # Block columns are the up and down flavors. Epsilon contractions can
    # be absorbed into a common determinant-one change of weak row basis.
    u,v,d,e = sp.symbols("u1 u2 d1 d2")
    up,down = sp.Matrix(3,3,sp.symbols("a0:9")),sp.Matrix(3,3,sp.symbols("b0:9"))
    higgs = sp.Matrix([[u,d],[v,e]])
    mass = sp.kronecker_product(higgs,sp.eye(3))*sp.diag(up,down)
    if mass != sp.Matrix.vstack((u*up).row_join(d*down),(v*up).row_join(e*down)):
        raise ValueError("the light Yukawa block does not factor")
    if sp.kronecker_product(higgs,sp.eye(3)).det().factor() != sp.expand(higgs.det())**3:
        raise ValueError("the Higgs determinant power changed")
    # Holomorphic variable T defined by the color instanton factor exp(-T).
    # Freeze other thresholds and allow a general T-independent Higgs deformation.
    T,C,X = sp.symbols("T C X")
    added = sp.Function("f")
    condensate = C*sp.exp(-T/3)*X
    derivative = sp.diff(condensate+added(X),T)
    if sp.simplify(derivative+condensate/3) != 0:
        raise ValueError("incorrect color modulus response")
    return {
        "determinant":"(u1*d2−u2*d1)^3 det(Yu) det(Yd)",
        "scale_matching":"Lambda_pure^9=Lambda_6^3 det(m)",
        "branches":3,
        "conditional_W":"3 exp(2 pi i n/3) [Lambda_6^3 det(Yu) det(Yd)]^(1/3) X",
        "dW_dT_at_fixed_X":str(derivative),
        "modulus_test":"For a further rigid test assume the color instanton factor is exp(−T) for an unfixed chiral coordinate T and hold the remaining thresholds fixed. T denotes a complex gauge coupling coordinate whose imaginary part contains the wrapped angle. It is distinct from the real six-dimensional tensor parameter t. Then W=C₀ exp(−T/3) X + f(X). Even allowing an arbitrary T-independent Higgs deformation f, the T derivative is −C₀ exp(−T/3) X/3. It cannot vanish at finite T for nonzero X and C₀. A second T-dependent term, new constraints or supergravity could change this conclusion. This F-flatness test leaves nonsupersymmetric extrema undecided.",
        "derivation":"Treat the Higgs doublets as external chiral sources, with full-rank up and down Yukawa matrices. Order the six color fundamentals by weak component, then family. Up to a determinant-one epsilon rotation the mass matrix is ([Hu,Hd] tensor I3) diag(Yu,Yd). For X nonzero the six flavors have nonzero masses. Matching to pure supersymmetric SU(3) gives the three gaugino-condensate branches. The cube root is collective strong dynamics. One trip around the color theta circle permutes the branches.",
        "vacuum_test":"At fixed nonzero coefficient C the branch has W=C X. Its two Higgs derivatives are C epsilon Hd and −C epsilon Hu, so there is no supersymmetric Higgs stationary point with X nonzero in this truncation. In the canonical rigid metric with fixed C the Higgs F energy is |C|² times the sum of squared Higgs norms. The color phase alone drops out. Moduli derivatives of C multiply X. The original zero-Higgs point has massless quarks, so integrating them out there is invalid. This calculation proves neither a physical mu parameter at the origin nor a stabilized radius. It assumes the color SQCD limit, with other forces and operators neglected.",
    }
