import numpy as np
import pytest
from scipy.integrate import simpson

from susy_v154_higgs_portal_audit import inputs
from v155_thresholds import Bath, Spectrum
from v155_reheating import history, Production, yields, slepton, prehistory


@pytest.fixture(scope="module")
def package():
    return Production(Bath(Spectrum(inputs()[1])))


def test_background_and_normalization(package):
    bath = package.bath
    path = history(bath,1000.)
    n,t,h,frac,peak,direct,idx,src = path
    assert 46000<peak<48000 and 100<t[idx]<120
    assert np.min(np.diff(frac))>-1.e-6
    assert simpson(src,x=n)==pytest.approx(direct,rel=2.e-5)
    assert h[-1]==pytest.approx(bath.hubble(t[-1]))
    # Check energy conservation without using the integrated radiation derivative.
    p = bath.pressure(np.log(t[1:]))*t[1:]**4
    from v152_thermal_history import MPL
    rho = 3*(MPL*h[1:])**2
    derivative = np.gradient(np.log(rho),n[1:])
    np.testing.assert_allclose(derivative[2:-2],(-3*(1+p/rho))[2:-2],atol=.002)
    with pytest.raises(ValueError):
        prehistory(bath,1000.,1.e-16)


def test_radiation_integral_and_refinement(package):
    bath = package.bath
    T = np.geomspace(5.,3000.,700)
    _,s,d = bath.eos(T)
    direct = simpson(package.sources(T).sum(axis=1)*d/(s*T**3*bath.hubble(T)),x=np.log(T))
    rad = yields(package,3000.,True)
    assert direct==pytest.approx(rad["decay_total"]+rad["scatter_total"],rel=1.e-6,abs=0)
    for tr in (1000.,3000.):
        v = yields(package,tr)
        w = yields(package,tr,steps=1000)
        assert v["total"]==pytest.approx(w["total"],rel=1.e-5,abs=0)
        assert sum(v["scatter_by_group"])==pytest.approx(sum(v["scatter_by_channel"]),abs=1.e-29)
        assert v["nlsp"]["chemical_over_H_start"]>1.e5
        assert v["nlsp"]["late_yield"]<slepton(bath,history(bath,tr),"gauge")["late_yield"]
