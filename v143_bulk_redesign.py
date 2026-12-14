"""A rank-two gauge source in a redesigned hexagonal bulk and wall spectrum."""

import sympy as sp

import v138_hexagonal_index as fixed
import v138_hexagonal_wall as old_wall
import v139_hexagonal_eta as eta


ell,h,lam,tau,s = fixed.ell,fixed.h,fixed.lam,fixed.t,fixed.s
u,d = sp.symbols("u d")  # u=ch2(fundamental of the separate SU(3))=-c2
p = 2*ell+h*h
SO_VECTORS = (6,4,6,0,0,0)
TRIPLETS = (8,)*6+(-8,)*6+(0,)*30
SWITCHED_NEUTRALS = 42
B = (2,-1)
C = (-2,-1)


def pair(a,b):
    return a[0]*b[1]+a[1]*b[0]


def redesign_counts(bulk):
    # Replace enough singlet components in each nonzero charge bin to
    # preserve the full external character. Fix H-V by the neutral bin.
    old = bulk["singlet_hyper_counts"]
    charges = bulk["vector_hyper_charge_magnitudes"]
    v = 14*13//2+8+1
    n_h = v+273-29
    singlets = [0]
    for q in (2,4,6,8):
        singlets.append(old[q//2]+11*charges.count(q)-14*SO_VECTORS.count(q)
                        -3*sum(abs(x)==q for x in TRIPLETS))
    singlets[0] = n_h-14*len(SO_VECTORS)-3*len(TRIPLETS)-sum(singlets)
    moments = [14*sum(q**j for q in SO_VECTORS)+3*sum(q**j for q in TRIPLETS)
               +sum(count*(2*i)**j for i,count in enumerate(singlets)) for j in (2,4)]
    if (singlets != [56,3,16,5,54] or moments != [7440,419136]
            or singlets[0]-SWITCHED_NEUTRALS < 3 or min(singlets[1:3]) < 2):
        raise ValueError("insufficient singlets or incorrect charge moments")
    return {
        "Spin14_vector_external_charges":list(SO_VECTORS),
        "SU3_triplet_charge_multiplicities":{"8":6,"-8":6,"0":30},
        "singlets_at_0_2_4_6_8":singlets,"H_V_T":[n_h,v,1],"external_D2_D4":moments,
        "switched_neutral_hypers":SWITCHED_NEUTRALS,
        "remaining_unswitched_neutrals":singlets[0]-SWITCHED_NEUTRALS,
        "choice":"Use Spin-c(14) times a separate simply connected SU(3). Write u=ch2 of its fundamental, equal to minus c2. All bulk hypermultiplets are full. Each complex triplet entry denotes one hyper with its conjugate understood. Opposite external charges remove the SU(3) cubic times U(1) anomaly. Three new neutral 14s cancel the irreducible Spin(14) quartic together with the original three charged vectors. The extra triplets replace charged singlets at fixed abelian moments. Only the neutral bin adjusts H−V.",
    }


def sources():
    return tuple(sp.expand(value+component*u)
                 for value,component in zip(fixed.smooth.source(h,ell),C,strict=True))


def continuous(spectrum):
    n_h,n_v,n_t = spectrum["H_V_T"]
    d2,d4 = spectrum["external_D2_D4"]
    # Spin(N) traces tr_adj F²=(N−2)tr_vec F²,
    # tr_adj F⁴=(N−8)tr_vec F⁴+3(tr_vec F²)².
    # SU(3) tr_f F²=2u, tr_f F⁴=2u², tr_adj F⁴=36u².
    spin4,tri3,p2 = sp.symbols("tr_vector4 tr_triplet3 p2T")
    gravity = sp.Rational(4,5760)*((7*(n_h-n_v)+23*n_t-291)*lam**2
                                  -(n_h-n_v+29*n_t-273)*p2)
    abelian = -sp.Rational(d2,96)*lam*h*h+sp.Rational(d4,384)*h**4
    spin = (-(len(SO_VECTORS)-12)*lam*p/12
            +((len(SO_VECTORS)-6)*spin4-12*p**2)/24
            +sum(q*q for q in SO_VECTORS)*p*h*h/8)
    triplet = (-(len(TRIPLETS)-6)*lam*u/12+(2*len(TRIPLETS)-36)*u*u/24
               +sum(q*q for q in TRIPLETS)*u*h*h/8+sum(TRIPLETS)*tri3*h/12)
    index = sp.expand(gravity+abelian+spin+triplet)
    z1,z2 = sources()
    extra = sp.expand(z1*z2-fixed.smooth.source(h,ell)[0]*fixed.smooth.source(h,ell)[1])
    if index != sp.expand(z1*z2) or pair(B,C) or pair(C,C) != 4:
        raise ValueError("the enlarged tensor factorization failed")
    t = sp.Symbol("t",positive=True)
    j = (-t,-1/(2*t))
    return {
        "tensor_charges":[list(B),list(C)],"lattice_gram":[[pair(a,b) for b in (B,C)] for a in (B,C)],
        "index":str(index),"new_part":str(extra),"smooth_sources":[str(z1),str(z2)],
        "coarse_sources":[str(sp.expand(z-4*d*d)) for z in (z1,z2)],
        "kinetic_factors":[str(pair(j,b)) for b in (B,C)],
        "triplet_count_minus_adjoint_index_mod_six":(len(TRIPLETS)-6)%6,
        "derivation":"The old vector b=(2,−1) is orthogonal in U to the primitive direction cH=(−2,−1). This is necessary without fields charged under both simple groups. The sign is chosen by j·cH=t+1/t. The new product term is u(−3λ+96h²)+2u². Equating the λu and u² coefficients selects 42 triplets. The h²u term then requires the sum of external charge squares to be 768. The class u is integral and cH belongs to the old even lattice. The simply connected SU(3) count obeys 42−6=0 modulo six. This is a polynomial and charge test, without a complete global anomaly or ultraviolet construction.",
    }


def finite_and_sites(spectrum,bulk,packet):
    # All extra nontrivial-character rank is carried by the two larger
    # projected vector hypers and by the additional neutral switches.
    v = spectrum["H_V_T"][1]
    switched = SWITCHED_NEUTRALS+4+2*14
    if switched-30 != v-56 or spectrum["H_V_T"][0]-300 != v-56:
        raise ValueError("the gravitational and finite rank changes differ")
    dp = 3*p+6*u   # added adjoint ch2
    dh = 3*9*h*h  # added active hyper ch2
    old_matter = fixed.smooth.matter_change(8)+sp.Rational(5,2)*h*h*tau*tau
    relative_matter = old_matter+(dh-dp)*tau**2/2
    old = fixed.smooth.source(h,ell)
    shifted = [y+4*h*tau+tau**2 for y in fixed.smooth.source(
        h-2*tau,ell+2*h*tau-2*tau**2)]
    delta_tensor = ((shifted[0]+C[0]*u)*(shifted[1]+C[1]*u)
                    -(old[0]+C[0]*u)*(old[1]+C[1]*u))
    cleared = sp.Poly(4*(relative_matter-delta_tensor),ell,h,u,lam,tau,domain=sp.ZZ)
    if any(exps[-1]==0 or coeff%3 for exps,coeff in cleared.terms()):
        raise ValueError("smooth finite-character comparison failed")
    k0,r,_ = fixed.fixed_kernel()
    # The full active and inactive characters differ from V138 only by
    # representations in the ch2 term. All relative rank terms cancel.
    rank_diff = ((v-56)-sp.Rational(3,2)*(switched-30))*k0-(v-56)*r
    if sp.expand(rank_diff) != 0:
        raise ValueError("unmatched normal gravitational variation")
    delta_site = s*(k0.coeff(s)*(3*p+42*u-dh)+r.coeff(s)*(dh-dp))
    site = sp.expand(fixed.fixed_polynomial(bulk)+delta_site)
    # Two of the 17 opposite-weight components must carry charge.
    # An all-neutral compensator leaves +9 s h² from the enlarged vectors.
    line = old_wall.line_index
    new_walls = (old_wall.wall_polynomial()+s*p+17*line(s)+15*line(-s)
                 +line(-s+3*h)+line(-s-3*h)
                 +10*s*u+6*(line(5*s)+line(-5*s)))
    if sp.expand(site+new_walls) != 0:
        raise ValueError("uncanceled local anomaly at the three fixed sites")
    # Product branch sphere D=H+a. New matter has the same signed
    # horizontal rank moments as V139 and changed mixed coefficients.
    a,H = eta.a,eta.H
    pushed = sp.expand(sp.prod(z-4*(H+a)**2 for z in sources())).coeff(H,1)
    fermions = eta.fermion_reduction(packet)+a*(dh-dp-3*(p+10*u-9*h*h))
    diff = sp.Poly(2*(fermions-pushed),ell,h,u,lam,a,domain=sp.ZZ)
    if any(exps[-1]==0 or coeff%3 for exps,coeff in diff.terms()):
        raise ValueError("the mixed horizontal product probe failed")
    return {
        "active_rank":switched,"smooth_cleared_difference":str(cleared.as_expr()),
        "fixed_bulk_per_site":str(site),"fixed_wall_per_site":str(sp.expand(new_walls)),
        "sum_at_three_sites":["0"]*3,"twice_horizontal_difference":str(diff.as_expr()),
        "rotation":"Keep the hexagonal V138 inverse-spin compensator, trivial translations and trivial simple-group gauge twists. Keep the original three vector phase pairs (0,2),(1,1),(2,0). Give all three new vectors and 42 triplets (1,1) so they have no constant chiral field. Switch 42 neutral singlets and the same two conjugate pairs of determinant powers 1 and 2. Nontrivial-character hyper rank rises from 30 to 74, exactly the increase of the gaugino rank. The retuned singlet zero modes have the same allowed X+ bilinears as V138.",
        "wall_packet":"At each site replace the weight-one 11 by two weight-one 14s. Add 15 neutral fermions and a pair of determinant powers ±3, all of weight −1. Taking all 17 neutral would leave +9 s h². Add a 3 and conjugate 3 of the new SU(3), both of weight five, and six neutral fermions of weight −5. Keep the original singlet packet and X drivers. The positive-weight blocks admit X− and X−^5 masses, respectively, and the negative-weight blocks use X+ and X+^5. The new light hidden fields and their massive partners below cancel pairwise in the wall index.",
        "scope":"Use the same localized −tau E term as V138. The new SU(3) has trivial stabilizer and its new integral class is pulled from the quotient. The V139 difference of sources is unchanged. The smooth order-three and horizontal product comparisons check coefficient divisibility for flat characters. They do not certify a full equivariant determinant or a microscopic string sector for the enlarged group.",
    }
