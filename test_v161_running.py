import mpmath as mp
import pytest

import susy_v161_flavor_rotation_audit as audit
from v161_orbit import Rotation,setup
from v161_determinant import right
from v161_running import audit as flow, feedback,harmonics,tangent,local


@pytest.fixture
def p():
    with mp.workdps(108):
        yield setup(*audit.inputs()[1:])


def test_source_signs_and_history(p):
    data = audit.inputs()[-1]
    result = flow(p,data)
    h = result["history"]
    assert h["integrated_GeV2"]==pytest.approx(-203185.9144,abs=.01)
    assert 18948<h["local_difference_beta_GeV2"]<18949
    assert -.524<h["local_A_beta_GeV"]<-.523
    for row,limit in zip(result["rows"],[450374,49925,15261],strict=True):
        assert abs(row["necessary_right_GeV"]-limit)<1
        assert abs(row["central_difference_GeV4"])>=row["abs_beta_bound_10TeV_GeV4"]>0


def test_arbitrary_hermitian_and_flavor_universal_controls(p):
    R = mp.matrix([[10**8,4e7j,12],[-4e7j,10**8,34],[12,34,10**6]])
    eps = mp.mpf(".0001")
    for i in range(3):
        rot = Rotation(p,i)
        y = harmonics(p,rot,R,eps)
        assert y["beta_cos4_GeV4"]<0<y["required_beta_cos4_GeV4"]
        assert abs(y["initial_cos2_GeV4"])>mp.mpf("1e-18")
        y = harmonics(p,rot,mp.eye(3)*10**8,eps)
        assert abs(y["beta_cos4_GeV4"])<mp.mpf("1e-95")
        assert abs(y["initial_cos2_GeV4"])>mp.mpf("1e-18")
        y = harmonics(dict(p,b=p["a"],L=p["a"]*mp.eye(3)),rot,mp.eye(3),0)
        assert abs(y["initial_cos2_GeV4"])<mp.mpf("1e-95")
        assert y["required_beta_cos4_GeV4"]==0


def test_no_exclusion_if_mass_source_compensated(p):
    source = local(p,audit.inputs()[-1])
    # With a compensating hypothetical soft term the positive lower bound must fail.
    with pytest.raises(ArithmeticError,match="10 TeV"):
        tangent(p,Rotation(p,2),dict(source,sigma_GeV2=-p["b"],delta_beta=-2*p["b"]*source["eps"]))


def test_neutral_source_and_zero_at_the_critical_splitting(p):
    data = audit.inputs()[-1]
    source = local(p,data)
    rot = Rotation(p,2)
    R = mp.matrix([[10**8,4e7j,12],[-4e7j,10**8,34],[12,34,10**6]])
    assert feedback(p,rot,R,source,data)["numeric_cos4_GeV4"]>0
    y = feedback(p,rot,right(p),source,data)
    assert -5.29e-17<y["numeric_cos4_GeV4"]<-5.28e-17
    gap = y["required_gap_GeV2"]
    assert 115<gap<116
    b = p["a"]-gap
    model = dict(p,b=b,L=mp.diag([p["a"],p["a"],b]))
    soft = data["top_stop"]["soft_masses_squared_TeV2"]
    soft[3] = mp.mpf(str(soft[10]))-gap/10**6
    y = feedback(model,rot,right(model),local(model,data),data)
    assert abs(y["numeric_cos4_GeV4"])<mp.mpf("1e-80")
