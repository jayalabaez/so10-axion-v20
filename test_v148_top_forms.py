from fractions import Fraction

import mpmath as mp
import pytest

from test_v148_fixed_vacuum import example
from v148_fixed_vacuum import Model, dual_solve, freeze, log_derivatives, response
from v148_top_forms import compact_step, critical_amplitude, topology


def test_compact_momentum_lattice_and_fixed_winding_phase():
    assert topology()["coarse_Euler"]==2
    assert topology()["orbifold_Euler"]==0
    with pytest.raises(ValueError):
        compact_step(0)
    assert compact_step(174)==Fraction(1,3**174)
    # Integer shifts preserve the rotor Hilbert space. A generic shift does not.
    with mp.workdps(62):
        for shift in (mp.mpf("0.13"),mp.mpf(2)):
            phase = mp.exp(2j*mp.pi*shift)
            assert (abs(phase-1)<mp.mpf("1e-58"))==(shift==2)
            # On a specified winding the local change of integration variable
            # gives the same overall phase for any starting momentum.
            for p in (-3,0,4):
                assert mp.almosteq(mp.exp(2j*mp.pi*(p+shift)),phase,
                                   abs_eps=mp.mpf("1e-56"))


def test_rank_one_curvature_and_constrained_zero_mode():
    with mp.workdps(85):
        m = Model(example())
        y,s,h,_,_ = dual_solve(m)
        base,_,_ = freeze(m,s,h)
        d = response(base,y,s)
        g,_ = log_derivatives(m,y,s,1)
        normal = mp.lu_solve(d["hessian"],g)
        for q in (".5","1","1.5","2"):
            trial,_,_ = freeze(m,s,h,113,q)
            t = mp.mpf(q)
            delta = response(trial,y,s)["hessian"]-d["hessian"]
            expected = 113*(t-1)*(t-mp.mpf(".5"))*mp.exp(t*s["k"])*g*g.T
            assert mp.norm(delta-expected)<mp.mpf("1e-44")
            if t<=1:
                with pytest.raises(ValueError):
                    critical_amplitude(m,y,s,d,q)
            else:
                critical = critical_amplitude(m,y,s,d,q)
                edge,_,_ = freeze(m,s,h,critical,q)
                assert mp.norm(response(edge,y,s)["hessian"]*normal)<mp.mpf("1e-43")


def test_poisson_winding_normalization_and_tail():
    with mp.workdps(50):
        n = 40
        total = mp.fsum(mp.mpf(1)/(i*i-i*j+j*j)**2
                        for i in range(-n,n+1) for j in range(-n,n+1) if i or j)
        exact = 6*mp.zeta(2)*mp.dirichlet(2,[0,1,-1])
        # At most 8r points per max-norm shell and Q >= 3r²/4.
        assert 0<exact-total<mp.mpf(64)/(9*n**2)
        ratio = mp.quad(lambda t:t**-3*mp.exp(-1/(4*t)),[0,1,mp.inf])
        ratio /= mp.quad(lambda t:t**-4*mp.exp(-1/(4*t)),[0,1,mp.inf])
        assert mp.almosteq(ratio,mp.mpf(1)/8)
