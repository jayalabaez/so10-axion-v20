import numpy as np
import pytest

from susy_v154_higgs_portal_audit import inputs
from v155_associated import density, kernel, nodes, rates
from v155_thresholds import Spectrum


def test_symmetry_positivity_and_massless_limit():
    v,w,_,_ = nodes(26)
    assert sum(w)==pytest.approx(1.)
    for channel in ("gg","ff","fg"):
        for g,q in ((.05,.1),(.95,.23),(.75,.94),(.47,.47)):
            value = kernel(channel,g,q,v)
            assert min(value)>-1.e-14
            if channel!="fg":
                np.testing.assert_allclose(value,kernel(channel,g,q,1-v),atol=1.e-14)
        # At fixed angle the kernels approach v²+(1-v)², 2v(1-v), v
        # times m_gaugino²/s, respectively.
        point = np.linspace(.05,.95,20)
        target = {"gg":point**2+(1-point)**2,"ff":2*point*(1-point),"fg":point}
        np.testing.assert_allclose(kernel(channel,1.e-11,2.e-11,point)/1.e-11,
                                   target[channel],rtol=1.e-7)
    with pytest.raises(ValueError):
        kernel("bad",.1,.2,.2)


def test_rates_and_high_energy_normalization():
    spec = Spectrum(inputs()[1])
    t = [500.,1000.,3000.,1.e4,2.e5]
    baseline = rates(spec,t)
    np.testing.assert_allclose(baseline,rates(spec,t,64),rtol=5.e-5,atol=0.)
    assert (baseline[:,0,0]==0.).all()
    # Constant high-s cross section gives gamma = sigma T^6 / pi^4
    # for massless distinguishable Maxwell-Boltzmann initial states.
    temp = 1.e7
    for channel,factor in zip(("gg","ff","fg"),(2/3,1/3,1/2)):
        result = density(channel,1.e3,1.e3,[temp],54)[0]
        assert result==pytest.approx(1.e6*temp**2*factor/(16*np.pi**5),rel=1.e-5)
