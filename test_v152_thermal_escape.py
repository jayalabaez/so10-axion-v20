import json
from math import pi, sqrt

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.optimize import minimize_scalar

import susy_v150_visible_and_hidden_stability_audit as previous
from v152_hot_messengers import Bath
from v152_thermal_history import Plasma
from v152_thermal_escape import action, cold_window, drift


@pytest.fixture(scope="module")
def plasma():
    data = json.loads(previous.OUT_JSON.read_text(encoding="utf-8"))
    return Plasma(Bath(data),data)


def test_cold_annulus_direct_and_refined(plasma):
    m = plasma.m
    cold = cold_window(m)
    refined = cold_window(m,"1.035")
    assert refined["annulus_margin"]>cold["annulus_margin"]>2.e-5
    for t in (.01,.08):
        for coeff in (-.2,.2):
            def potential(r):
                return m.potential(r,t,log_coeff=coeff)
            result = minimize_scalar(potential,bounds=(0,1),method="bounded")
            assert .088<result.x<.091
            assert min(potential(np.geomspace(1,200,401)))-result.fun>cold["annulus_margin"]
    assert cold["curvature_floor"]>1.e-4
    assert cold["action_bounds"][1]["S3_over_T"]>1.e7


def test_three_dimensional_action_constant():
    # Cauchy equality profile v(r)=r/(1+r^3) with a=J/E=1.
    def v(r):
        return r/(1+r**3)
    norm = quad(v,0,np.inf)[0]
    j = quad(lambda r:(r*v(r))**2,0,np.inf)[0]
    e = quad(lambda r:2*v(r)**2/r,0,np.inf)[0]
    assert abs(j-e)<1.e-11
    assert abs(action(norm,e,1)-4*pi*j/3)<1.e-11
    assert action(2,100,.5)==pytest.approx(action(1,1,1)*16/sqrt(100))
    with pytest.raises(ValueError):
        action(1,0,1)


def test_drift_mesh_and_friction(plasma):
    a,b = drift(plasma,23),drift(plasma,60)
    assert abs(a["mesh_minimum"]/b["mesh_minimum"]-1)<.001
    assert [v["exit_if_floor_holds"] for v in b["friction"]]==[True,True,False]
    assert b["friction"][1]["comparison_distance"]>200
