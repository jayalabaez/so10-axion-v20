from math import log

import numpy as np
import pytest

import v150_soft_flow as rg
import v153_plasma as p
from v152_thermal_history import DIM, TRACE
from v152_hot_messengers import Bath
from susy_v151_messenger_escape_audit import inputs


@pytest.fixture(scope="module")
def response():
    data,_ = inputs()
    return p.Response(Bath(data),data)


def test_beta_anchor_and_active_indices(response):
    data,_ = inputs()
    low = data["top_stop"]
    z = np.r_[low["gauge_actions"],low["third_family_yukawas"]]
    np.testing.assert_allclose(rg.integrate(rg.beta,z,log(response.mass/rg.PIVOT)),
                               response.start,rtol=2.e-9)
    np.testing.assert_allclose(p.MULT@rg.CAS/DIM,TRACE)
    np.testing.assert_allclose(p.MULT@p.YCOUNT,3*np.array([6,6,2]))
    np.testing.assert_allclose(p.INDICES,[8.4,10,6])
    np.testing.assert_allclose(rg.INDICES-p.INDICES,[0,0,3])


def test_pressure_tangent_against_finite_displacement(response):
    for t in (.08,.75,.85):
        step = .002
        def val(k):
            return response.displaced(t,-k*step)
        direct = (3*val(0)-4*val(1)+val(2))/(2*step)
        row = response.at(t)
        np.testing.assert_allclose(direct,[row[k] for k in ("gauge","yukawa","electric","scalar")],
                                   rtol=2.e-6,atol=2.e-10)
    with pytest.raises(ValueError):
        response.displaced(.75,.01)


def test_all_scale_choices_disagree_by_order(response):
    for scale in (.5,1.,2.,2*np.pi):
        row = response.at(.75,scale)
        assert row["screened"]<-.04<0<row["yukawa"]<.004<.11<row["hard"]
