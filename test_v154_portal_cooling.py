import numpy as np
import pytest

from susy_v153_coupled_cooling_audit import inputs
from v152_hot_messengers import Bath
from v153_kinetics import spectrum
from v153_plasma import Response
from v153_scalar_pairs import PairTable
from v154_higgs_portal import widths
from v154_portal_cooling import portal_rates, trajectory


def test_decay_projection_and_scaling():
    _,data = inputs()
    m = Bath(data)
    mu = data["top_stop"]["mu_TeV"]*1000
    mass,_,p = spectrum(m,m.landmarks["false_r"])
    rate = portal_rates(m,mass,p,mu,1.e-7)
    direct = widths(m,mu,1.e-7)
    assert direct[0]["mode"]=="odd" and direct[0]["A_probability"]>.96
    np.testing.assert_allclose((m.scale*rate)[np.argsort(mass)],
                               [q["width_GeV"] for q in direct],rtol=1.e-12)
    np.testing.assert_allclose(portal_rates(m,mass,p,mu,3.e-7),9*rate,atol=0)
    assert direct[0]["higgsinos_GeV"]/direct[0]["width_GeV"]>.97


def test_zero_portal_against_parent():
    parent,data = inputs()
    m = Bath(data)
    result = trajectory(Response(m,data),PairTable(m),-4333.,0.,"screened")
    assert result["x"]==pytest.approx(.0897187,abs=1.e-6)
    assert result["t"]==pytest.approx(.08)
    assert parent["version"]=="V152"
