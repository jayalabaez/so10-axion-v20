import numpy as np
import pytest

from test_v150_soft_flow import parent_fit
from v150_soft_flow import fit, COUNTS
from v150_visible_vacuum import (flat_ray, background, potential, analytic_masses,
                                  hessian, margins, rational_envelope)


def test_exact_flat_ray_is_unbounded_only_in_the_old_fixed_potential():
    for row in (fit(parent_fit(),COUNTS),fit(parent_fit())):
        x,ew = row["x"],row["ew"]
        h = np.array([.1,1.,10.,1000.,2000.])
        p = np.zeros((len(h),49),complex)
        l2 = abs(ew["mu"])*h/x[5]
        p[:,1] = h
        p[:,4+12] = np.sqrt(h*h+l2)
        p[:,34+13] = np.sqrt(l2)
        p[:,34+14] = np.sign(ew["mu"])*np.sqrt(l2)
        a = flat_ray(row)
        direct = potential(row,p)
        assert np.allclose(direct,a["coefficient_TeV2"]*h*h+a["linear_TeV3"]*h,rtol=1e-10)
        if row["active"]==COUNTS:
            assert direct[-1]<0
            assert a["coefficient_crossing_scale_TeV"]<a["fixed_zero_field_TeV"]
            assert a["coefficient_at_fixed_zero_field_TeV2"]>0
            with pytest.raises(ValueError):
                margins(row)
        else:
            assert min(direct)>0


def test_tree_orbit_bound_and_two_hessian_methods():
    for scale in (.98,1.,1.02):
        row = fit(parent_fit(),yt_scale=scale)
        grad,matrix = hessian(row)
        value = potential(row,background(row)[None,:])[0]
        result = margins(row)
        rational_envelope(row)
        assert abs(result["minimum_TeV4"]-value)<1e-13
        assert max(result["quark_schur_ratio"],result["lepton_schur_ratio"])<.4
        assert max(abs(grad))<1e-9
        eig = np.linalg.eigvalsh(matrix)
        assert max(abs(eig-analytic_masses(row)))<1e-9
        assert max(abs(eig[:3]))<1e-9<eig[3]
    with pytest.raises(ValueError):
        rational_envelope(fit(parent_fit(),loop=True))


def test_wide_field_inequality_on_arbitrary_complex_directions():
    rng = np.random.default_rng(150)
    row = fit(parent_fit())
    m = margins(row)
    p = rng.normal(size=(500,49))+1j*rng.normal(size=(500,49))
    p *= 10**rng.uniform(-2,2,(len(p),1))
    h2 = np.sum(abs(p[:,:2])**2,axis=1)
    d2 = np.sum(abs(p[:,2:4])**2,axis=1)
    v = potential(row,p)
    assert min(v)>m["minimum_TeV4"]
    assert np.all(v>=-m["A_TeV2"]*h2+m["D_TeV2"]*d2)
