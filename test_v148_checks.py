import mpmath as mp

from test_v148_fixed_vacuum import example
from v145_wall_breaking import chiral_masses
from v146_supergravity import N, X
from v148_fixed_vacuum import Model, dual_solve, solve


def test_exact_scale_response_of_split_thresholds():
    with mp.workdps(85):
        m = Model(example())
        shifted = Model(example(),log_scale=1)
        y,s,_,_,_ = dual_solve(m)
        for n in (mp.mpf(1),mp.mpc(".98",".04"),y[N[0]]):
            rad = abs(y[X])
            supertrace = sum(sum(a**2 for a in chiral_masses(rad,m.h,m.m,sign))*wt
                             for sign,wt in ((1,1),(-1,1),(0,-2)))
            mess = abs(m.bare+m.k*n*y[X])**2
            split = m.k*abs(n)
            supertrace += m.nmess*((mess+split)**2+(mess-split)**2-2*mess**2)
            delta = shifted.loop(y[X],n)-m.loop(y[X],n)
            assert mp.almosteq(delta,-supertrace/(32*mp.pi**2),rel_eps=mp.mpf("1e-65"))
        # The retained logarithm has a wall-field derivative. A constant
        # tension inside either volume alone cannot duplicate this function.
        direct = lambda z:shifted.loop(y[X],z)-m.loop(y[X],z)
        assert abs(mp.diff(direct,y[N[0]]))>mp.mpf(".01")
        assert m.cw0==0 and shifted.cw0==0
        assert abs(s["u"])>mp.mpf(".3")


def test_relaxing_fields_cannot_screen_a_shift_in_a_fixed_sector():
    with mp.workdps(88):
        inp = example()
        m = Model(inp,p=0,extra=[(1,-1)])
        y,s,_,_,_ = solve(m)
        eps = mp.mpf("1e-11")
        energies = []
        for offset in (-eps,eps):
            trial = Model(inp,p=0,extra=[(1,-1+offset)])
            moved,_,_,_,_ = solve(trial,initial=y)
            energies.append(trial.physical(moved))
        derivative = (energies[1]-energies[0])/(2*eps)
        assert abs(derivative-mp.exp(s["k"]))<mp.mpf("1e-23")
        assert derivative>mp.mpf(".99")
