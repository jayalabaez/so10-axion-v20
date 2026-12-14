from math import pi, sqrt

import numpy as np
import pytest
from scipy.special import kve

from susy_v151_messenger_escape_audit import inputs
from v152_hot_messengers import Bath
from v153_scalar_pairs import PairTable, average, vertices
from v153_kinetics import spectrum


@pytest.fixture(scope="module")
def bath():
    return Bath(inputs()[0])


def test_vertices_from_spectral_derivatives(bath):
    for x in (.01,1.,10.,60.,200.):
        mass,dm,frac = spectrum(bath,x)
        for j,v in enumerate(vertices(bath,x)):
            assert v["m2"]==pytest.approx(mass[j]**2,rel=1.e-9)
            assert v["contact"]==pytest.approx(bath.h**2*frac[j],rel=1.e-10)
            assert v["rr"][1][1-j%2]==pytest.approx(2*(mass[j]*dm[j])**2,rel=1.e-8)
            assert sum(v["ii"][1])==pytest.approx((bath.m*bath.h)**2/2)


def test_constant_matrix_element_and_angular_convergence(bath):
    for x in (.01,10.,80.,200.):
        for v in vertices(bath,x):
            z = sqrt(v["m2"])/.75
            ref = (v["contact"]*kve(1,z)/kve(2,z))**2/(32*pi*z*z)
            assert average(v,.75,contact_only=True)==pytest.approx(ref,rel=1.e-8,abs=1.e-28)
            assert average(v,.75)==pytest.approx(average(v,.75,72),rel=2.e-6,abs=1.e-28)


def test_positive_table_and_exchange_cancellation(bath):
    table = PairTable(bath)
    for x,t in ((.004,.8),(.1,.08),(1,.7),(10,.57),(50,.45),(182.,.81)):
        direct = [average(v,t,56) for v in vertices(bath,x)]
        np.testing.assert_allclose(table(x,t),direct,rtol=2.e-4,atol=0)
    assert all(200<q<260 for q in table(100,.75)[1::2]/table(200,.75)[1::2])
    with pytest.raises(ValueError):
        table(300,.75)
