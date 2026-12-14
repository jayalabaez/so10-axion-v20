"""Gauge normalizations and projected one-loop threshold logs for V143."""

from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations
from math import isfinite, log, sqrt

from v140_tensor_spectrum import hex_shells


ORDER = ("1","weak","color","hidden2","hidden3")
# Entries are linear forms evaluated on the Higgs H0/iv and on four
# commuting traceless or hypercharge generators. The Spin(6) vector is
# 3_{-2} + bar3_{+2} in V133 k units. Thus Y on its 3 is -1/3.
PLANES = (
    (1,F(1,2), F(1,2),0,0),(1,F(1,2),-F(1,2),0,0),
    (2,-F(1,3),0,F(1,2),0),(2,-F(1,3),0,-F(1,2),0),(2,-F(1,3),0,0,0),
    (3,0,0,0,F(1,2)),(3,0,0,0,-F(1,2)),
)


def indices(weights):
    rows = list(weights)
    return [factor*sum(w[i]**2 for w in rows)
            for i,factor in enumerate((F(3,5),1,1,1),1)]+[0]


def index_tables():
    vec = [tuple(sign*x for x in row) for sign in (1,-1) for row in PLANES]
    adj = [tuple(x+y for x,y in zip(a,b,strict=True)) for a,b in combinations(vec,2)]
    broken = defaultdict(list)
    higgs = defaultdict(list)
    for w in adj:
        if w[0]:
            broken[abs(w[0])].append(w)
    for w in vec:
        # In Phi_- the mass operator is H-iv. Count also the conjugate
        # plane in Phi_+, with equal squared charges.
        higgs[abs(w[0]-1)].extend([w,w])
    vector = indices(vec)
    orbit = indices(w for w in adj if w[0])
    if (vector != [1,1,1,1,0] or indices(adj) != [12]*4+[0]
            or orbit != [12,10,9,10,0] or sum(map(len,broken.values())) != 74
            or indices(higgs[0]) != [F(3,5),1,0,0,0]):
        raise ValueError("the V143 mass eigenspaces or indices changed")
    return (vector,orbit,{m:indices(ws) for m,ws in broken.items()},
            {m:indices(ws) for m,ws in higgs.items()})


def log_terms():
    """(mass parameter, fixed multiplier, b_i) for m/M=multiplier*parameter."""
    vec,orbit,gauge,higgs = index_tables()
    for n,row in sorted(gauge.items()):
        yield "vector",n,[-2*x for x in row]
    for n,row in sorted(higgs.items()):
        if n:
            yield "Phi",n,row
    yield "dual",1,orbit
    for i in range(6):
        yield f"fourteen_{i}",1,vec
    # Two colored Dirac pairs plus one charged singlet per family.
    # The neutral mirror N carries no gauge index.
    for i in range(3):
        for name,y,dim in (("U",F(2,3),3),("D",F(1,3),3),("E",F(1),1)):
            yield f"mirror_{name}_{i}",1,[2*dim*F(3,5)*y*y,0,int(dim==3),0,0]
        yield f"H3_site_{i}",1,[0,0,0,0,1]
        yield f"H3_mirror_{i}",1,[0,0,0,0,1]
    for i in range(2):
        yield f"H2_mirror_{i}",1,[0,0,0,1,0]


def logs(ratios=None):
    """Logarithmic matching coefficients in action units, positive real masses."""
    ratios = {} if ratios is None else ratios
    terms = list(log_terms())
    if set(ratios)-{key for key,_,_ in terms}:
        raise ValueError("unknown threshold")
    result = [0.0]*len(ORDER)
    for key,n,row in terms:
        m = n*ratios.get(key,1)
        if m <= 0 or not isfinite(m):
            raise ValueError("the heavy threshold must be finite and positive")
        for i,coefficient in enumerate(row):
            result[i] += float(coefficient)*log(m)
    return result


def matching_certificate(parent):
    if (parent["breaking"]["mass_rank_of_14"] != 12
            or parent["threshold_characters"]["mass_powers_Xminus_Xplus"] != [[18,2],[18,0]]
            or parent["angles"]["charge_rows"] != [[-1,2],[-1,-2]]):
        raise ValueError("the inherited charged content changed")
    _,_,gauge,higgs = index_tables()
    total = [sum(row[i] for _,_,row in log_terms()) for i in range(5)]
    base = logs()
    ratio = F(4)*F(3,5)**6
    if abs(base[3]-base[1]-log(float(ratio))) > 1e-12:
        raise ValueError("the weak-hidden splitting failed")
    return {
        "order":list(ORDER),"vector_indices":{str(m):list(map(str,v)) for m,v in sorted(gauge.items())},
        "Higgs_indices":{str(m):list(map(str,v)) for m,v in sorted(higgs.items())},
        "total_heavy_b":list(map(str,total)),
        "mass_terms":[[key,m,list(map(str,row))] for key,m,row in log_terms()],
        "base_log_C":[round(x,10) for x in base],"hidden_to_weak_factor":str(ratio),
        "normalization":"With a common generator normalization the zero-mode integral gives 1/g4²=Aphys/g6² plus fixed-site terms. Use S=8π²/g²=2π/α. The V133 color vector has k=−2, so Y on the seven planes is (1/2,1/2,−1/3,−1/3,−1/3,0,0). Its squared trace in the 14 is 5/3. The Cartans of weak, color and hidden SU(2) each have trace one. Hence g1²=(5/3)gY² and all four normalized bulk actions are S_b. The separate hidden SU(3) uses S_h. The massive abelian directions have zero projection in 6Y apart from the specified unitary blocks.",
        "formula":"Take the common matching reference M to be the unit broken-vector mass. Extrapolate each light theory to M in a mass-independent scheme. For dS/d log μ=−b, each heavy multiplet contributes L_i=b_i log(m/M) to log C_i. Thus S_i(light,M)=S_parent−L_i+δ_i. A chiral contributes T_i and a massive vector with its eaten chiral contributes −2T_i. The residual δ_i includes local terms, finite matching, changes of scheme and any uncomputed tower effects. In a hidden block log|C_i|=L_i−δ_i in this convention. A reference different from M also changes the explicit power of μ in Λ^(2N).",
        "spectrum":"Use canonical quadratic terms, the V134 orbit trace metric and negligible mixing with higher modes. The commutator with H0 gives masses n M, n the absolute sum of two signed plane labels (1,1,2,2,2,3,3). The Higgs pair has masses |a−1| rPhi M for a signed single label a. The zero eigenspace stays in the light beta functions. Assume a common dual mass, six complete spectator 14s, three families of heavy mirrors, two hidden-doublet mirror pairs, and three pairs each of hidden triplet spectators and mirrors. A mass ratio denotes the positive magnitude in units of M. The phase of the holomorphic determinant is not fixed by these logarithms.",
        "difference":"With unit vector mass parameter the universal spectator and dual terms drop out of L_hidden2−L_weak. The remaining factor C_hidden2/C_weak from mass logs alone is 4(3/5)^6 rPhi rD1 rD2, where rD1,rD2 are the two hidden-doublet mirror mass ratios. The broken vectors supply (3/5)^6 and the Higgs masses supply 4 rPhi. A common brane kinetic shift for all Spin(14) directions also cancels in this difference.",
    }


def tower_log(cutoff):
    """Illustrative step-function log sum in units of the first KK mass."""
    if cutoff < 1 or not isfinite(cutoff):
        raise ValueError("choose a cutoff at or above the first shell")
    return sum(n*log(cutoff/sqrt(q)) for q,n in hex_shells(int(cutoff**2)).items())


def tower_certificate(spectrum):
    orbits = hex_shells(4)
    spin = -2*12+2*len(spectrum["Spin14_vector_external_charges"])
    hidden = -2*3+sum(spectrum["SU3_triplet_charge_multiplicities"].values())
    if (spin,hidden) != (-12,36) or orbits != {1:2,3:2,4:2}:
        raise ValueError("the unperturbed tower changed")
    return {
        "b_per_nonzero_orbit":[spin]*4+[hidden],
        "log_sums_at_cutoffs_in_KK_units":{str(x):round(tower_log(x),9) for x in (1,1.5,2,3)},
        "domain":"For unbroken boundary conditions each nonzero momentum triple has one full N=2 vector and one N=2 hyper per bulk hyper. With the V140 hexagonal shells the unbroken tower has b=−12 per Spin(14) direction and +36 for the separate SU(3) per orbit. A sharp step cutoff gives a contribution b times sum n_q log(cutoff/sqrt(q)) to S at the first shell when running down from that cutoff. This is a regulator illustration. Its power sensitivity is absorbed into renormalized bulk terms. Wall mass mixing can split levels. The bulk-universal part cancels in the hidden SU(2) minus weak comparison.",
        "unfixed":"The theory does not supply a common regulator and subtraction condition, renormalized localized kinetic functions, wavefunction factors, a physical KK-to-wall scale ratio or normalized superpartner masses. The bulk and wall anomaly coefficients constrain topological couplings, but do not fix finite real kinetic terms. The following tests set unresolved residuals to zero unless explicitly varied.",
    }
