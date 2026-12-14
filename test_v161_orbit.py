import mpmath as mp
import pytest

import susy_v161_flavor_rotation_audit as audit
from v161_orbit import Rotation,setup,project


@pytest.fixture
def p():
    with mp.workdps(108):
        yield setup(*audit.inputs()[1:])


def test_complex_extension_respects_parity_and_is_holomorphic(p):
    P = 2*project()-mp.eye(3)
    for j in range(3):
        r = Rotation(p,j)
        c = mp.mpc(".4",".3")
        h = mp.mpf("1e-26")
        assert mp.norm(P*r.mass(c)*P-r.mass(-c))<mp.mpf("1e-86")
        assert mp.norm(r.mass(c)-r.mass(c).H)>mp.mpf("1e-14")
        derivative = (r.mass(c+mp.j*h)-r.mass(c-mp.j*h))/(2*mp.j*h)
        rhs = r.theta*(r.J*r.mass(c)-r.mass(c)*r.J)
        assert mp.norm(derivative-rhs)<mp.mpf("1e-60")


def test_pmns_convention_and_exponential(p):
    assert p["gram_error"]<mp.mpf("2e-10")
    for j in range(3):
        r = Rotation(p,j)
        u = mp.expm(r.theta*r.J)
        assert mp.norm(u*r.initial*u.H-p["endpoint"])<mp.mpf("1e-95")
        assert abs(r.initial[2,2]-p["masses"][j])<mp.mpf("1e-94")
        assert abs(sum(r.weights(1))-1)<mp.mpf("1e-88")
    with pytest.raises(ValueError):
        Rotation(p,3)
