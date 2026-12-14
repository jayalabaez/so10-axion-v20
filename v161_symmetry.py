"""Check the flavor invariant and the cost of the new singlet scalar masses."""

import mpmath as mp

from v160_visible import real,spectrum,trace
from v161_orbit import Rotation,norm2,project
from v161_determinant import right


def invariant(m,P):
    H = m*m.H
    return norm2(P*H-H*P)


def matching(p,background):
    # V160's local response, with independent normalized N^c matter factors.
    rho,d0,M,F = [real(background[key]) for key in ("rho","d0","M","F")]
    out = []
    for d in (p["b"],p["a"]):
        k = (d0-d)/rho
        chi = -k*(M/F)**2
        if abs(d0+chi*(F/M)**2*rho-d)>mp.mpf("1e-88"):
            raise ArithmeticError("mixed curvature does not reconstruct the mass")
        out.append(dict(d_GeV2=d,k=k,chi=chi,scale_GeV=M/mp.sqrt(chi)))
    return out


def audit(p,parent,variance):
    P = project()
    low = max(invariant(Rotation(p,j).initial,P) for j in range(3))
    high = invariant(p["endpoint"],P)
    if low>mp.mpf("1e-150") or high<=0 or abs(high/(2*variance)-1)>mp.mpf("1e-80"):
        raise ArithmeticError("flavor invariant mismatch")
    m = Rotation(p,2).initial
    L,R = p["L"],right(p)
    old = spectrum(m,L,mp.matrix(3),0)
    new = spectrum(m,L,R,0)
    cost = [v-u for v,u in zip(new["energy"],old["energy"])]
    st4 = new["st4"]-old["st4"]
    direct = 2*trace(R**2)+4*trace(R*m.H*m)
    if (abs(st4-direct)>mp.mpf("1e-78") or
            abs(cost[2]-cost[0]+st4*mp.log(4)/(32*mp.pi**2))>mp.mpf("1e-78")):
        raise ArithmeticError("singlet threshold mismatch")
    return dict(initial_commutator_max_GeV4=low,final_commutator_GeV4=high,
                singlet_metrics=matching(p,parent["pairing"]["background"]),
                common_cost_GeV4=cost,common_st4_change_GeV4=st4,
                neutral_st4_lower_bound_GeV4=2*trace(L**2))
