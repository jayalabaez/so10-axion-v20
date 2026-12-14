from math import log,sqrt

import numpy as np
import pytest

import v144_kk_matching as kk
import v144_visible_running as rg


def test_single_site_mass_product_independent_of_overlaps():
    kk.exact_determinants()
    for n in range(1,7):
        a = np.arange(1,n+1,dtype=float)
        u = np.r_[1.,a/3]
        v = np.r_[1.,a[::-1]/4]
        mass = 2.5
        d = np.vstack((np.zeros(n),np.diag(a)))
        gauge = d@d.T+mass**2*np.outer(u,u)
        chiral = np.block([[mass*np.outer(u,v),d],[d.T,np.zeros((n,n))]])
        assert np.linalg.det(gauge) == pytest.approx(mass**2*np.prod(a)**2)
        assert abs(np.linalg.det(chiral)) == pytest.approx(mass*np.prod(a)**2)


def test_first_shell_kinetic_spectrum():
    for r in (0,.125,3.,10.):
        n,shift,gap = kk.mode_data(1.5,r)
        assert n == 2
        assert gap == pytest.approx(sqrt((1+r)/(1+7*r)))
        assert shift == pytest.approx(-2*log(gap))
    with pytest.raises(ValueError):
        kk.mode_data(.9,0)


def test_visible_and_hidden_conditions_with_large_wall():
    ratios = rg.original_preserving_ratios()
    log_c = np.array(rg.heavy.logs(ratios))
    assert max(abs(log_c[3:])) < 1e-10
    for cutoff in (1.5,2.):
        fit = kk.solve_with_wall(48,cutoff)
        s = rg.run_visible(fit["MS_GeV"],fit["M_GeV"])
        parent = s+log_c[:3]+fit["extra_visible_log_C"]
        assert np.allclose(parent,48+fit["wall_action"],rtol=0,atol=1e-6)
        assert fit["relative_wall_kinetic"] > 2
        assert 30*fit["first_unbroken_adjoint_mass_over_KK"] > 6
