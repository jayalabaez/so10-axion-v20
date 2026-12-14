"""Confront the flavor vacuum shift with the post-inflation energy scale."""

from math import sqrt

import mpmath as mp
import numpy as np

from v152_thermal_history import MPL
from v155_reheating import history
from v156_flavor import ETA, U
from v156_flavor_vacuum import Local


def neutral_pair(data,v154,order,coefficient=1):
    """Isolate g X C+ C- at eta=0. Compare the relaxed energy with a square completion."""
    if order not in (4,6):
        raise ValueError("expected the mod-four or mod-six trial")
    # X is neutral, C+ and C- have charge -1 and rho has charge -2.
    power = next(i for i in range(order) if (-2-2*i)%order==0)
    with mp.workdps(85):
        m = Local(data,v154,0.)
        u = m.initial[3]
        g = coefficient*(u/m.scale)**(2*power)
        m.terms.append((g,(7,3,4)))
        z,row = m.solve()
        s = (u*u-g*m.f)/(1+g*g)
        change = (m.f+g*u*u)**2/(1+g*g)-m.f**2
        if (row["inertia"]!=[19,1,0] or abs(z[3]*z[4]-s)>mp.mpf("1e-30")
                or abs(row["vacuum_change_GeV4"]-change)>mp.mpf("1e-35")):
            raise ArithmeticError("neutral pair failed the analytic minimum test")
        return dict(order=order,power=power,coupling=g,analytic_change_GeV4=change,
                    product_shift_GeV2=s-u*u,relaxed=row)


def spurions(M):
    """Dressing test in a holomorphic expansion with no negative powers."""
    r = U/M
    # Z4 charges modulo 4. The breaking scale in Dc u² and J xi S+
    # comes from the same formal spurion rho with charge -2.
    charge = dict(C=-1,eta=-1,Nc=1,Dc=2,J=2,rho=-2)
    tests = ["Dc C C","Dc rho","J C C","J rho","eta Nc","C Nc",
             "eta C","eta C rho","eta C C C"]
    residues = {t:sum(charge[q] for q in t.split())%4 for t in tests}
    # Sources B and X A require odd C number. Other VEVs in this
    # restricted search are neutral under Z4 and have even F charges.
    values = []
    for i in range(8):
        for j in (1,3,5,7):
            for k in range(4):
                if (i+j+2*k)%4==0:
                    values.append(ETA**i*r**(j+2*k))
    if not np.isclose(max(values),ETA*r**3,rtol=1.e-12,atol=0.):
        raise ArithmeticError("unexpected leading analytic source")
    return dict(residues=residues,vev_ratio=r,rho=r*r,source_coefficient=max(values),
                holomorphic_t_B_GeV2=M*M*max(values))


def compare(bath,data,v154,local):
    M = data["top_stop"]["M_GeV"]
    f = bath.spec.f
    trial = spurions(M)
    old_shift = local["tests"][1]["vacuum_change_GeV4"]
    rho = float(bath.eos(1000.)[0]*1000.**4)
    pairs = [neutral_pair(data,v154,n) for n in (4,6)]
    for pair in pairs:
        pair["change_over_radiation"] = pair["relaxed"]["vacuum_change_GeV4"]/rho
    n,t,h,*_ = history(bath,1000.,steps=1600)
    # Locate equality in the unmodified reference history. This diagnoses
    # where it ceases to be consistent if the positive shift is retained.
    target = sqrt(float(old_shift)/3)/MPL
    eq = np.interp(np.log(target),np.log(h[::-1]),t[::-1])
    with mp.workdps(85):
        _,protected = Local(data,v154,trial["rho"]).solve()
        # X^dagger B C+ eta^dagger / M gives t_B of order eta f u/M.
        # Scale all three test sources by that factor for a stress run.
        _,mixed = Local(data,v154,f/M**2).solve()
    # For the diagonal metric term, evaluate the difference analytically
    # rather than subtracting two nearly equal floating-point potentials.
    delta = 2*trial["rho"]
    kinetic = -f*f*delta/(1+delta)
    return dict(spurions=trial,holomorphic=protected,mixed_stress=mixed,neutral_pairs=pairs,
                radiation_at_TR_GeV4=rho,original_shift_over_radiation=old_shift/rho,
                reference_equality_T_GeV=eq,reference_equality_H_GeV=target,
                mixed_t_B_GeV2=f*ETA*U/M,diagonal_metric_change_GeV4=kinetic,
                diagonal_over_radiation=abs(kinetic)/rho,
                coefficient_for_radiation_equality=rho/(f*f*delta))
