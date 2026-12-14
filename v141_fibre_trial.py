"""A relative free-field test of the independent V132 charge on V139 data."""

from collections import Counter
from fractions import Fraction

import sympy as sp

from v139_branched_tensor import d, ell, h, lam, smooth
from v139_hexagonal_eta import lens_three


def shift_census(charges):
    """Count signed residue vectors before discrete relabelings of planes."""
    # s_i in {-1,0,1}. Adding 3 to one entry if needed gives an even-sum
    # D16 lift. This does not change the finite fermion characters.
    counts = Counter({(0,0):1})
    for q in charges:
        new = Counter()
        for (active,mixed),count in counts.items():
            for r in (-1,0,1):
                new[active+abs(r),mixed+q*r] += count
        counts = new
    # The total charge of invariant left fields is -mixed. Require its
    # exact vanishing on the wrapped basic U(1) probe. For even-sum lifts
    # ||s||²/2 mod 3 = 2*active mod 3. The right doublets subtract one.
    return {str(n):counts[n,0] for n in range(len(charges)+1)
            if (2*n-1-4)%3 == 0 and counts[n,0]}


def fibre_trial(fibre_data,sources):
    embedding = fibre_data["positive_current_sector"]
    if (fibre_data["fibre"]["Q"] != [-1,0] or embedding["level"] != 148
            or fibre_data["fibre"]["full_cL_cR"] != [24,12]):
        raise ValueError("the V132 fibre normalization changed")
    external = embedding["external_cocharacter"]
    if any(x%2 for x in external) or any(external[:6]):
        raise ValueError("the external line must commute with Spin(11)")
    charges = [x//2 for x in external[6:]]
    shift = [1,-1,0,0,0,0,0,1,1,0]
    norm = sum(r*r for r in shift)
    mixed = sum(q*r for q,r in zip(charges,shift,strict=True))
    if sum(shift)%2 or norm != 4 or mixed:
        raise ValueError("invalid order-three current shift")
    # k=1, Q=(-1,0): coefficient -Z2, no normal self-intersection.
    z2 = sp.expand(smooth.source(h,ell)[1]-4*d*d)
    if str(z2) != sources[1]:
        raise ValueError("the fibre inflow changed")
    g,p,cL,cR,tau = sp.symbols("lambda_sheet p1V cL cR tau")
    required = -z2.subs({lam:g-cL-cR,ell:(p-h*h)/2,d:-tau})
    left = p/2+sum((q*h+r*tau)**2 for q,r in zip(charges,shift,strict=True))/2
    # Eight transverse bosons of each chirality and 32 left, eight right real fermions.
    central = [8+32//2,8+8//2]
    trial = -(central[0]-central[1])*g/12+left+cL+cR-tau**2
    residual = sp.expand(trial-required)
    if residual != -3*tau**2:
        raise ValueError("the relative free fibre anomaly changed")
    turns = []
    for j in range(3):
        phases = []
        for holonomy in range(3):
            relative = sum(lens_three(q*holonomy+r*j)-lens_three(q*holonomy)
                           for q,r in zip(charges,shift,strict=True))-2*lens_three(j)
            phases.append(relative%1)
        if set(phases) != {Fraction(4*j*j,3)%1}:
            raise ValueError("the free fibre lens character disagrees")
        turns.append(str(phases[0]))
    census = shift_census(charges)
    active = sum(r%3 != 0 for r in shift)
    horizontal = active-2
    standalone = Fraction(norm-2,6)%1
    if ((horizontal-8)%3 or standalone != Fraction(1,3)
            or set(census) != {"1","4","7"}):
        raise ValueError("the fibre wrapping or independent modular control changed")
    return {
        "central_charges":central,"determinant_powers":charges,"net_shift_last_ten":shift,
        "index":str(sp.expand(trial)),"required":str(sp.expand(required)),
        "residual":str(residual),"relative_lens_turns":turns,
        "periodic_invariant_left_right":[active,2],"horizontal_weight":horizontal,
        "residue_counts_by_surviving_left":census,
        "independent_internal_orbifold_T_cubed_turns":str(standalone),
        "trial":"Take the V132 level-one current sector and eight transverse bosons, four translations and four compact scalars on two hexagonal tori. Use two right-moving real quartets. The translation fermions transform as L times I, the internal fermions as R times a spectator doublet. The finite I rotation acts on the internal bosons by opposite cube roots, with spectator action trivial. These are free (0,4) multiplet assignments. The left currents have the V132 Spin(11) embedding and net shift s=(1,−1,0,0,0,0,0,1,1,0) on the last ten fermion planes. This is an extra flavor choice after including the external twist. The lift has even sum, squared norm four and zero inner product with the determinant charges.",
        "comparison":"For the fibre the target is −Z₂. The current sector gives p/2+37h²/2+2τ². The right quartets supply cL+cR−τ², and the gravitational coefficient is −λΣ. Thus on the free complement the difference from −Z₂ is −3τ². This only matches a relative anomalous sector with inflow. Gauging the internal rotation alone as an ordinary free heterotic orbifold would require (||s||²−2)/6 integral. Its residue is 1/3, so that standalone construction fails. This control does not include the geometric tangent action or a compensating bulk line.",
        "projection":"For periodic covering fermions before a spin-structure sum, four left and two right components survive. Their weight 4−2 agrees with the sphere pushforward +8 modulo three. More generally let n count shifted planes. The relative anomaly requires n/2−1=4 modulo three. Each shifted plane gives one left constant component, so n=1,4,7,10. The census counts all 3^10 labeled residue assignments subject to this condition and zero total invariant determinant charge. None has only the two right modes. This leaves insertions or different dynamics necessary in this test.",
        "scope":"This trial tests free fields only. Removing extra currents, computing the global spin-structure sum, recovering the compact spectrum and coupling to the branches remain open. In particular the torus trial does not supply the six-dimensional V138 matter content or evade V132's smooth K3 exclusions. It yields no physical fibre amplitude.",
    }
