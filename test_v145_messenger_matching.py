from math import log,pi

import numpy as np
import pytest

import v145_messenger_matching as gauge


def test_indices_threshold_inventory_and_beta_functions():
    n,b,dim = gauge.messenger_data()
    assert dim == 14+15+24
    assert np.allclose(n,[2*7*3/5,2*5,3*3])
    assert np.allclose(b,np.diag([4*.6*8.4,120.,162.]))
    assert np.allclose(gauge.ABOVE,[58/5,-2,2,-4,0])
    assert np.allclose(gauge.GAUGINO_B+gauge.SCALAR_B.sum(axis=0)+gauge.HIGGS_B,
                       gauge.BM-np.array(gauge.rg.reference.B_SM,float))
    with pytest.raises(ValueError):
        gauge.messenger_data((0,2,1))


def test_single_counted_messenger_log_and_one_loop_control():
    state = np.array([310.,180.,100.,.9])
    span = log(1.e7)
    extra = gauge.above_messengers(state,span,loops=1)
    reference = gauge.rg.run_segment(state,span,True,"one_loop")
    assert np.allclose(reference[:3]-extra[:3],gauge.messenger_data()[0]*span)


def test_independent_high_to_low_action_and_soft_relation():
    fit = gauge.fit()
    n = gauge.messenger_data()[0]
    uv = fit["wall_common_S"]
    pred = uv+(gauge.ABOVE[:3]+n)*log(fit["wall_over_M"])-gauge.LOG_C[:3]
    assert np.allclose(pred,fit["S_M_light"],rtol=0,atol=1e-6)
    assert 6 < fit["wall_over_M"] < 30
    low,high,g,s = gauge.spectrum(fit["messenger_GeV"])
    assert np.allclose(2*g*low[:3],gauge.GM*n)
    assert np.all(s>0) and min(high[:3])>0
    assert max(8*pi*pi/low[:3])<2.
    with pytest.raises(ValueError):
        gauge.spectrum(gauge.GM)
