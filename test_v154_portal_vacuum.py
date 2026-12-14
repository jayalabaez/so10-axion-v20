import numpy as np
import pytest

from susy_v152_thermal_selection_audit import inputs
from v152_hot_messengers import Bath
from v150_higgs_response import spectral_loop
from v150_visible_vacuum import gauge_vevs
import v154_portal_vacuum as vacuum


@pytest.fixture(scope="module")
def ref():
    _,data = inputs()
    return Bath(data),data["top_stop"]


def test_recover_v150_and_top_curvature(ref):
    m,fit = ref
    row = vacuum.visible_row(fit,True)
    _,_,_,u,d = gauge_vevs(row)
    g,k = vacuum.top_block(row,u,d,row["ew"]["mu"])
    _,grad,mat = spectral_loop(row)
    np.testing.assert_allclose(g[:8],grad[:8],atol=1.e-10)
    np.testing.assert_allclose(k[:8,:8],mat[:8,:8],atol=1.e-10)
    zero = vacuum.vacuum(m,fit,0.)
    assert abs(zero["v_GeV"]-174)<1.e-4
    assert abs(zero["first_schur_GeV"]-fit["first_positive_visible_GeV"])<1.e-4


def test_heavy_tadpoles_and_shifted_x(ref):
    m,fit = ref
    lam = 1.e-7
    row = vacuum.vacuum(m,fit,lam)
    assert row["inertia"]==[99,3,0] and 173.9<row["v_GeV"]<174
    assert row["residual_TeV3"]<1.e-9
    b = m.m*m.scale
    hx = -m.h*m.scale*m.landmarks["false_r"]
    dot = -row["v_GeV"]**2*row["tan_beta"]/(1+row["tan_beta"]**2)
    fa = hx*row["A_GeV"]+b*row["B_GeV"]+lam*dot
    assert abs(b*fa+row["linear_B_GeV3"])<1.e-5
    check = vacuum.x_response(m,lam,row["v_GeV"])
    assert min(check["odd_GeV2"],check["even_GeV2"])>6.e13
    assert float(check["threshold_GeV2"])==pytest.approx(row["threshold_GeV2"])
    assert check["schur_norm_GeV2"]<1.e-20


def test_elimination_is_a_completed_square(ref):
    m,_ = ref
    a,b,x,c = .1+.3j,-2.+.5j,-.3j,.17j
    tau = .22
    g = m.h*x*a+m.m*b
    full = abs(g+c)**2+2*tau*g.real
    optimum = -(m.h*x*a+c+tau)/m.m
    reduced = -(2*tau*c.real+tau**2)
    assert full-reduced==pytest.approx(m.m**2*abs(b-optimum)**2)
