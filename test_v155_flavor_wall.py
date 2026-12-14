from math import pi

import numpy as np
import pytest
from scipy.integrate import quad

from susy_v154_higgs_portal_audit import inputs
from v152_hot_messengers import Bath
from v155_flavor_wall import ledger, wall, widths


def test_sign_and_local_traces():
    assert ledger(False)["F2_normal"]==-8
    assert not any(ledger().values())
    w = wall()
    assert w["hessian_rank"]+1==w["real_curvature_rank"]==w["chiral_fields"]
    assert w["invariants"]["A Ee Lt Hd"]==[0,2]
    for term in ("X A","P A Hu Hd","B Hu Hd","B","Et Le Hd","Ee Lt Hd"):
        assert w["invariants"][term][0]%2==1


def test_phase_space_and_width_scaling():
    m = Bath(inputs()[1])
    massless = quad(lambda u:1-u,0,1)[0]/(256*pi**3)
    pair = quad(lambda u:u*(1-u),0,1)[0]/(256*pi**3)
    spin = quad(lambda u:(1-u)**2/2,0,1)[0]/(256*pi**3)
    assert 2*massless==pytest.approx(6*pair)
    assert 12*spin==pytest.approx(2/(256*pi**3))
    first = widths(m,1.e15)
    assert first[0]["mode"]=="odd"
    ratio = [a["width_GeV"]/b["width_GeV"] for a,b in zip(first,widths(m,2.e15))]
    np.testing.assert_allclose(ratio,4.)
