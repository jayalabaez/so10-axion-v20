import mpmath as mp
import pytest

import susy_v161_flavor_rotation_audit as audit
from v161_orbit import Rotation,setup
from v161_determinant import difference,integral,right,ratio_minus_one,tolerance


@pytest.fixture
def p():
    with mp.workdps(108):
        yield setup(*audit.inputs()[1:])


def test_determinant_identity_in_flavor_basis(p):
    def det(m,x,z):
        B = mp.eye(6)*x
        B[:3,:3] += p["L"]+m*m.H
        B[3:,3:] += right(p)+m.H*m
        B[:3,3:],B[3:,:3] = z*m,z*m.H
        return mp.det(B)
    for j in range(3):
        r = Rotation(p,j)
        for x,z in ((0,0),(p["a"],p["z"]),(p["b"]/3,mp.mpf("1e-10"))):
            c = mp.mpf(".61")
            raw = det(r.mass(c),x,z)/det(r.initial,x,z)-1
            reduced = ratio_minus_one(x,p,r.weights(c),z)
            assert abs(raw/reduced-1)<mp.mpf("1e-35")


def test_constant_spectrum_limits(p):
    r = Rotation(p,0)
    point = dict(p,b=p["a"])
    assert ratio_minus_one(0,point,r.weights(1),1)==0
    point = dict(p,masses=[p["masses"][2]]*3)
    assert ratio_minus_one(1,point,r.weights(1),2)==0
    assert abs(ratio_minus_one(0,p,r.weights(0),0))<mp.mpf("1e-190")
    for z in (0,p["z"]):
        E = integral(p,r.weights(1),z,40)
        tab = difference(p,r,right(p),z)
        assert max(abs(v/E-1) for v in tab["finite"])<mp.mpf("1e-34")


def test_bracket_and_mismatch_sensitivity(p):
    target = mp.mpf("2.518604614e-47")
    r = Rotation(p,2)
    t = tolerance(p,r,target)
    z = mp.mpf(t["z_limit_eV"])*mp.mpf("1e-9")
    assert 1.8e-9<z<1.82e-9
    assert abs(integral(p,r.weights(1),z)/target+1)<mp.mpf("1e-13")
    shift = t["local_relative_R_for_one_reference"]*p["a"]
    response = (difference(p,r,right(p,shift),0)["finite"][1]-
                difference(p,r,right(p,-shift),0)["finite"][1])/2
    assert abs(abs(response)/target-1)<mp.mpf("1e-16")
