"""Free, invariant two-form modes on the V139 hexagonal quotient."""

from collections import Counter
from itertools import product
from math import comb, isqrt

import mpmath as mp
import sympy as sp


def tensor_polarization(cone):
    t = sp.Symbol("t", positive=True)
    omega = sp.Matrix([[0,1],[1,0]])
    j = sp.Matrix([-t,-1/(2*t)])
    metric = 2*(omega*j)*(omega*j).T-omega
    inherited = sp.Matrix(cone["tensor_metric"]).applyfunc(
        lambda entry: entry.subs(sp.Symbol("t"),t))
    k = 1/(2*t**2)
    duality = omega*metric
    if (metric != inherited or metric != sp.diag(k,1/k) or duality**2 != sp.eye(2)
            or (j.T*omega*j)[0] != 1 or duality*j != j):
        raise ValueError("the hyperbolic tensor polarization changed")
    return {
        "metric_diagonal":[str(k),str(1/k)],
        "twisted_duality":[[str(v) for v in row] for row in duality.tolist()],
        "cone":"Take j=(-t,-1/(2t)) on the V91 sheet with t>1. Its Spin(11) and external gauge kinetic factors are t−1/t and 148t+236/t. Here t is the real tensor modulus, distinct from the V139 finite character.",
        "polarization":"Use the primitive null basis of the even unimodular U lattice. Write K=1/(2t²). With Lorentzian star squared equal to one on three-forms, star H=Omega G H gives H2=K star H1. The two chiral combinations are sqrt(K) H1 ± H2/sqrt(K). The integral electric and magnetic lattice is kept in the original basis. Independent integer lattices for the two chiral combinations would change the theory.",
        "quantization":"Choose the electric polarization with a single compact two-form B of period one, with H1=dB locally at zero source. The Lorentzian kinetic term is −pi K integral H1 star H1. In temporal gauge write H1=dt wedge E+M. With orientation dt first the conjugate spatial three-form is D=K star5 E=−H2_spatial, in units of 2 pi. Gauss requires d5 D=0. The positive Hamiltonian is pi times K||M||² + K^(-1)||D||². Coexact two-forms give harmonic oscillators and integer periods are imposed on the coarse space.",
    }


def momentum_rotate(m,n):
    # In the lattice basis (1,omega) the coordinate action has columns
    # (0,1) and (-1,-1). Its inverse transpose acts on momenta.
    return -m-n,m


def hex_shells(max_norm):
    """Complete rotation orbits, retaining both signs of every momentum."""
    if max_norm < 0:
        raise ValueError("the squared-norm cutoff must be nonnegative")
    # m²+mn+n² >= 3/4 max(m²,n²).
    bound = isqrt(4*max_norm//3)
    counts = Counter()
    for m,n in product(range(-bound,bound+1),repeat=2):
        norm = m*m+m*n+n*n
        if not 0 < norm <= max_norm:
            continue
        second = momentum_rotate(m,n)
        third = momentum_rotate(*second)
        if (m,n) == min((m,n),second,third):
            counts[norm] += 1
    return dict(sorted(counts.items()))


def oscillator_certificate():
    # For nonzero external momentum the physical little group acts on
    # two external transverse axes and the two internal axes.
    rotation = sp.diag(1,1,sp.Matrix([[0,-1],[1,-1]]))
    traces = []
    for power in range(3):
        r = rotation**power
        traces.append(int((sp.trace(r)**2-sp.trace(r*r))/2))
    # Covariant gauge: -1/2 log det(Delta2) + log det(Delta1)
    # -3/2 log det(Delta0), with harmonic eigenvectors removed.
    zero_ranks = [comb(4,0),comb(4,1),comb(4,2)+1]
    orbit_ranks = [comb(6,p) for p in range(3)]
    physical = [a[2]-2*a[1]+3*a[0] for a in (zero_ranks,orbit_ranks)]
    if physical != [sum(traces)//3,comb(4,2)] or physical != [2,6]:
        raise ValueError("the transverse and covariant spectra disagree")
    shells = hex_shells(12)
    return {
        "little_group_two_form_traces":traces,
        "ranks_0_1_2_zero_internal_momentum":zero_ranks,
        "ranks_0_1_2_per_nonzero_orbit":orbit_ranks,
        "physical_modes_zero_and_per_nonzero_orbit":physical,
        "shells":[{"norm":q,"orbits":n,"physical_oscillators":n*physical[1]} for q,n in shells.items()],
        "domain":"Use the invariant smooth-cover de Rham complex and its self-adjoint Laplacian, with constant modulus, no extra fixed-point kinetic terms and no singular modes at the cones. A is the quotient area sqrt(3)L²/6 for cover side L. The rotation acts trivially on the U charge lattice.",
        "spectrum":"For zero internal momentum the invariant massless fields are one four-dimensional two-form (locally dual to a scalar) and the scalar from integrating B on the quotient sphere. The mixed vector components have no invariant constant mode. At each nonzero orbit of (m,n), the mass squared is 16 pi²(m²+mn+n²)/(3L²), with six physical polarizations. Opposite orbits are both counted for real fields in the thermal trace. The lowest shell contains two orbits.",
        "gauge_check":"With zero eigenvalues removed the oscillator determinant is det'(Delta2)^(-1/2) det'(Delta1) det'(Delta0)^(-3/2). The scalar ghost hierarchy is necessary. For every heat-kernel time the physical trace equals twice the scalar trace on the full cover, since nonzero modes occur in free triples and the constant internal sector contributes two. The full spacetime zero sector is handled separately by the compact flux measure.",
    }


def thermal_log_oscillators(cutoff):
    """Normal-ordered thermal log trace at beta=L=l_i=1 with a tail bound."""
    if cutoff < 1:
        raise ValueError("the thermal cutoff must be positive")
    axis = range(-cutoff,cutoff+1)
    exterior = Counter(x*x+y*y+z*z for x,y,z in product(axis,repeat=3))
    interior = Counter(m*m+m*n+n*n for m,n in product(axis,repeat=2))
    levels = Counter()
    for p2,multiplicity in exterior.items():
        for q,count in interior.items():
            if p2 or q:
                levels[3*p2+4*q] += 2*multiplicity*count
    result = -mp.fsum(count*mp.log1p(-mp.exp(-2*mp.pi*mp.sqrt(mp.mpf(j)/3)))
                      for j,count in levels.items())
    # Omega >= c*||k||_infinity. The next integer shell has
    # (2r+1)^5-(2r-1)^5 points, a polynomial of degree four in r.
    r = cutoff+1
    c = 2*mp.pi*mp.sqrt(mp.mpf(2)/3)
    ratio = mp.exp(-c)*(mp.mpf(r+1)/r)**4
    first_bound = 2*((2*r+1)**5-(2*r-1)**5)/mp.expm1(c*r)
    return result,first_bound/(1-ratio)


def casimir_certificate(cutoff=60):
    """Nonlocal vacuum energy per external spatial volume in units L^-4."""
    if cutoff < 1:
        raise ValueError("the winding cutoff must be positive")
    with mp.workdps(45):
        axis = range(-cutoff,cutoff+1)
        winding = Counter(m*m-m*n+n*n for m,n in product(axis,repeat=2) if m or n)
        factor = mp.sqrt(3)/mp.pi**3
        partial = -factor*mp.fsum(mp.mpf(count)/q**3 for q,count in winding.items())
        # 8r lattice points on the max-norm shell r, Q >= 3r²/4.
        tail = factor*8*(mp.mpf(4)/3)**3/(4*cutoff**4)
        exact = -8*mp.zeta(3)/27
        if not 0 < partial-exact < tail:
            raise ValueError("the direct winding sum excludes the analytic Casimir value")
        return {
            "L4_times_energy_exact":"-8 zeta(3)/27",
            "L4_times_energy":mp.nstr(exact,16),
            "winding_cutoff":cutoff,
            "direct_sum":mp.nstr(partial,16),
            "absolute_tail_less_than":mp.nstr(tail*mp.mpf("1.001"),8),
            "derivation":"On flat R4 times the quotient the two-form and ghosts give the trace of two scalar cover towers. Poisson summation of the two internal momenta in the proper-time determinant, removing the zero winding, gives −sqrt(3)/pi³ times the sum of (m²−mn+n²)^(-3) over nonzero integer pairs, in units L^(-4). Unique factorization of Eisenstein integers gives 6 zeta(3) L(3,chi_-3) for the sum. The cotangent partial fraction at 1/3 gives L(3,chi_-3)=4 pi³/(81 sqrt(3)).",
            "scope":"Only the nonlocal free tensor contribution at fixed external metric. This excludes other supermultiplet fields, local counterterms and gravitational backreaction. It is not a stabilized radius or a prediction of total vacuum energy.",
        }
