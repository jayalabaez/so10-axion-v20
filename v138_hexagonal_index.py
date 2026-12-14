"""Order-three fixed-stratum Dirac index and smooth finite-character checks."""

from itertools import product

import sympy as sp

import susy_v136_spinc_compensator_descent_audit as smooth
import susy_v137_hexagonal_geometric_normal_anomaly_audit as geometric


s, h, ell = geometric.s, geometric.h, geometric.ell
lam, t = smooth.lam, smooth.t
# Each pair uses two existing singlet hypers. The entries are powers of the
# determinant line, so the charge-one normalization of their charges is 2,4.
PAIR_POWERS = (1, 2)
NEUTRAL_SWITCHES = 4


def phase_search(counts):
    """For eight switched hypers, enumerate all opposite-character pairings."""
    possibilities = []
    limits = [range(min(count // 2, 4) + 1) for count in counts[1:]]
    for row in product(*limits):
        pairs = sum(row)
        if pairs > 4 or 8-2*pairs > counts[0]:
            continue
        moment = sum(count*q*q for q,count in enumerate(row,1))
        # V137: a pair changes the coefficient of s*h² by q²/3.
        # Flattening R changes the two gauge coefficients by integers.
        if (509-moment) % 3 == 0:
            possibilities.append((pairs,moment,row))
    return sorted(possibilities)


def fixed_kernel():
    """Sum the two nonidentity spin characters as rational functions of exp(s)."""
    # For Z=zeta^(-k) exp(s), K=1/(Z-Z^-1). Average with weight 1/3.
    # Adding the two terms gives -(u^3-u)/(u^4+u^2+1)/3, u=exp(s).
    u = sp.exp(s)
    k0 = sp.series((u-u**3)/(3*(u**4+u**2+1)),s,0,4).removeO().expand()
    # Internal alpha=+/-1 contributes -1/2 of k0 to the odd part.
    # R now has a flat connection. Its half-trace is also -1/2.
    r = -k0/2
    # K*(Z²+Z^-2)=2K+Z-Z^-1. Average Z-Z^-1 = -2 sinh(s)/3.
    rn = -(2*k0-sp.Rational(2,3)*(s+s**3/6))/2
    return k0,r,rn.expand()


def fixed_polynomial(bulk, pairs=PAIR_POWERS, neutrals=NEUTRAL_SWITCHES):
    counts = bulk["singlet_hyper_counts"]
    charges = bulk["vector_hyper_charge_magnitudes"]
    phases = bulk["total_chiral_rotation_phases_of_vector_hypers"]
    if charges != [6,4,6] or phases != [[0,2],[1,1],[2,0]] or counts != [144,3,19,11,90]:
        raise ValueError("unexpected input spectrum")
    if not 0 <= neutrals <= counts[0] or any(q not in range(1,5) for q in pairs):
        raise ValueError("invalid singlet assignment")
    if any(2*pairs.count(q) > counts[q] for q in range(1,5)):
        raise ValueError("the retuning exceeds the available singlets")
    k0,r,rn = fixed_kernel()
    gauge_p = 2*ell+h**2
    hyper_rank = 11*len(charges)+sum(counts)
    active = 22+neutrals+2*len(pairs)
    # For each nontrivial R rotation the spin-3/2 twist is
    # ch(T4_C) - 1 + Z² + Z^-2 = 3 + 2*lambda4 + Z² + Z^-2.
    # Tensorino and gauginos contribute +1 and -56 copies respectively.
    rank_kernel = (hyper_rank-sp.Rational(3,2)*active)*k0 + (1-56-3)*r-rn
    gravitational = (rank_kernel.coeff(s,3)*s**3
                     -lam*s*(rank_kernel.coeff(s)/12+2*r.coeff(s)))
    # All nonzero internal characters occur in opposite pairs of identical
    # representations. Their even-in-s terms, including h*s², cancel.
    mixed = -9*r.coeff(s)*gauge_p*s
    for q,(m,_) in zip(charges,phases,strict=True):
        kernel = k0 if m == 1 else -k0/2
        mixed += kernel.coeff(s)*s*(gauge_p+sp.Rational(11*q*q,8)*h**2)
    for q,count in enumerate(counts[1:],1):
        mixed += k0.coeff(s)*s*(count-3*pairs.count(q))*q*q*h*h/2
    return sp.expand(mixed+gravitational)


def smooth_certificate():
    # Replacing two switched neutral hypers by a pair twisted by det^q
    # adds q² h² t² / 2. The two opposite t weights remove odd terms.
    moment = sum(q*q for q in PAIR_POWERS)
    matter = smooth.matter_change(NEUTRAL_SWITCHES+2*len(PAIR_POWERS))
    matter += sp.Rational(moment,2)*h**2*t**2
    solutions = []
    for beta1,beta2,gamma1,gamma2 in product(range(3),repeat=4):
        tensor = smooth.tensor_change((beta1,beta2),(gamma1,gamma2))
        difference = sp.Poly(4*(matter-tensor),ell,h,lam,t,domain=sp.ZZ)
        if all(coefficient % 3 == 0 and powers[-1] > 0 for powers,coefficient in difference.terms()):
            solutions.append((beta1,beta2,gamma1,gamma2))
    if solutions != [(2,2,1,1)]:
        raise ValueError("the finite coefficient census changed")
    tensor = smooth.tensor_change((2,2),(1,1))
    old_tensor = smooth.tensor_change((0,1),(1,1))
    # X=S² x S², h=A+B, ell=lambda=0, with a flat line on the lens factor.
    turns = [2*value.coeff(t,2).coeff(h,2)/3 % 1 for value in (matter,old_tensor,tensor)]
    if turns[0] != turns[2] or turns[0] == turns[1]:
        raise ValueError("the nonliftable lens test changed")
    return {
        "paired_moment":moment,
        "beta_and_gamma_mod_three":[list(row) for row in solutions],
        "relative_matter":str(matter),
        "four_times_relative_difference":str(sp.expand(4*(matter-tensor))),
        "lens_turns_matter_old_tensor_new_tensor":list(map(str,turns)),
        "descent":"In the V136 Spin-c basis the correction to each source is 4ht+t², equivalent to ht+t² for flat order-three t. The four coefficients were scanned modulo three. Exactly one of 81 choices passes this coefficientwise sufficient test. The cleared relative polynomial is an integral multiple of 3t, so the V135 filling argument and V136 transfer apply on the same smooth spin category. This uses the ordinary even hyperbolic normalization.",
        "free_restriction":"Away from the fixed sections the additional localized torsion terms vanish. The same ht+t² correction therefore applies on the free quotient.",
    }


def index_certificate(bulk):
    choices = phase_search(bulk["singlet_hyper_counts"])
    if choices[0] != (2,5,(1,1,0,0)):
        raise ValueError("the least paired charge shift changed")
    baseline = geometric.charged_local_index(bulk)
    flat = geometric.charged_local_index(bulk,r_weight=0)
    result = fixed_polynomial(bulk)
    if sp.expand(flat-baseline-3*s*(2*ell+h**2)) != 0:
        raise ValueError("V137 R curvature cross-check changed")
    if result != sp.expand(s*(-2*ell-173*h**2+sp.Rational(61,12)*lam+sp.Rational(443,6)*s**2)):
        raise ValueError("unexpected geometric anomaly")
    if sp.expand(result-flat).coeff(h,2) != 5*s/3:
        raise ValueError("singlet retuning no longer removes the V137 fraction")
    # On CP³, lambda(T)=2H² and integral H³=1. First/second bundles are
    # precisely the two V137 gauge probes. Include a trivial gauge control.
    probes = [result.subs({s:1,lam:2,h:d,ell:l}) for d,l in ((0,1),(1,0),(0,0))]
    return {
        "V137_locked_R_mixed":str(baseline),
        "flat_R_before_singlet_changes":str(flat),
        "pair_counts_q1_through_q4":list(choices[0][2]),
        "neutral_hypers_with_nontrivial_character":NEUTRAL_SWITCHES,
        "choice_rule":"Among opposite-character pairs with eight retuned singlet hypers in total, minimize first the number of charged pairs and then their squared determinant-charge sum. Changing the R connection alone leaves the V137 fractional obstruction. A q pair adds q²/3 to the determinant coefficient. One square cannot equal two modulo three.",
        "kernel_K0_R_Rnormal":list(map(str,fixed_kernel())),
        "site_six_form":str(result),
        "cp3_raw_with_gravity":list(map(str,probes)),
        "gravity_conventions":"Use lambda=p1(T4)/2 and the spin normal root s. The ghost-subtracted gravitino uses T4 complexified plus the two normal eigenlines minus one. Its R half-trace is −1/2 for each nonidentity element. Opposite chiral two-forms cancel in this local polynomial for T=1 with identical geometric and trivial internal tensor actions. Torsion choices of their partition function need separate analysis.",
    }
