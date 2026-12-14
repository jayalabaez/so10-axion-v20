from itertools import product
from math import exp,log,pi

import pytest

import v144_vacuum_response as vac
import v144_visible_running as rg


def test_weak_hidden_bound_over_box_corners():
    verdict = vac.reference_verdict([48,80],rg.fit())
    corner = []
    for ms,m,p,q,r in product((1.e3,1.e5),(1.e15,1.e17),*([(1/3,3)]*3)):
        weak = rg.run_visible(ms,m,"one_loop")[1]
        logs = rg.heavy.logs({"Phi":p,"H2_mirror_0":q,"H2_mirror_1":r})
        corner.append(weak+logs[1]-logs[3])
    assert verdict["one_loop_bounded_hidden2_action"] == pytest.approx([min(corner),max(corner)])
    assert min(corner)>150
    assert not verdict["original_survives_minimal_matching"]


def test_critical_curvature_and_scale_dependence():
    args = [6.e15,1.e4,48,80,48,80]
    trial = vac.soft_test(*args)
    low,high = trial["static_curvature_scales_GeV"]
    assert 0 < low < args[1] < high
    assert trial["critical_negative_mass_squared_in_MS_units"] == pytest.approx((low/args[1])**2)
    twice = vac.soft_test(2*args[0],*args[1:])
    assert twice["static_curvature_scales_GeV"] == pytest.approx([4*low,4*high])
    with pytest.raises(ValueError):
        vac.hierarchy(*args[:4],160,80)


def test_hidden_scale_matching_is_reference_independent():
    # Lambda^(2N) = M^(2N) exp(-S_eff(M)) below all extra masses.
    fit = rg.fit()
    m = fit["M_GeV"]
    s = fit["hidden2_light_action_no_new_terms"]
    new_m = m/30
    new_s = s+4*log(new_m/m)
    assert new_m*exp(-new_s/4) == pytest.approx(m*exp(-s/4))
    assert vac.hierarchy(m,fit["MS_GeV"],48,80,48,80)["area"] == pytest.approx(16/pi)


def test_visible_gaugino_gradient_and_curvature():
    ms,v = 1.e4,4.e10
    loop = vac.gaugino_loop(ms,v)
    s = list(map(float,loop["visible_actions_at_MS"]))
    scale = (ms/v)**4/(32*pi**2)
    gradient = 4*scale*sum(n/t for n,t in zip([1,3,8],s,strict=True))
    curvature = 12*scale*sum(n/t**2 for n,t in zip([1,3,8],s,strict=True))
    assert float(loop["delta_S_b"]) == pytest.approx(gradient,rel=1e-8,abs=0)
    assert float(loop["curvature_change_fraction"]) == pytest.approx(curvature,rel=1e-8,abs=0)
    with pytest.raises(ValueError):
        vac.gaugino_loop(ms,1)
