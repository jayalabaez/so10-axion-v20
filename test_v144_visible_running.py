from math import log,pi

import numpy as np
import pytest

import v144_visible_running as rg


def test_one_loop_direct_linear_system():
    ref = rg.reference
    low,high = np.array(ref.B_SM,float),np.array(ref.B_MSSM,float)
    matrix = np.column_stack([low,high,np.ones(3)])
    rhs = rg.initial(rg.DEFAULT)+np.array(rg.heavy.logs()[:3])-np.array([0,2,3])/6
    x,y,z = np.linalg.solve(matrix,rhs)
    fit = rg.fit(scheme="one_loop")
    assert np.allclose([x,y,z],[log(fit["MS_GeV"]/ref.MZ),log(fit["M_GeV"]/fit["MS_GeV"]),
                                fit["visible_common_action"]],atol=1e-8,rtol=0)


def test_gauge_running_against_v66_inverse_alpha():
    ref = rg.reference
    ms,m = 3000.,1.e16
    state = ref._integrate_segment(np.array(ref.initial_inverse_couplings()),log(ms/ref.MZ),
                                   np.array(ref.B_SM,float),np.array(ref.SM_B_MATRIX,float))
    state -= np.array([0,2,3])/(12*pi)
    state = ref._integrate_segment(state,log(m/ms),np.array(ref.B_MSSM,float),
                                   np.array(ref.EXPECTED_MSSM_B_MATRIX,float))
    assert np.allclose(state*2*pi,rg.run_visible(ms,m,"two_gauge"),atol=1e-8,rtol=0)
    assert np.allclose(state*2*pi,rg.run_visible(ms,m,yt=0.),atol=1e-8,rtol=0)


def test_fits_are_intersections_and_no_extra_multiplets():
    for scheme in rg.SCHEMES:
        point = rg.fit(scheme=scheme)
        low = rg.run_visible(point["MS_GeV"],point["M_GeV"],scheme)
        assert np.ptp(low+point["log_C"][:3]) < 1e-7
        assert point["hidden2_light_action_no_new_terms"] > 150
    with pytest.raises(ValueError):
        rg.run_visible(1.e4,1.e3)
