import json

import mpmath as mp
import numpy as np
import pytest
from scipy.optimize import brentq

import susy_v150_visible_and_hidden_stability_audit as previous
from v152_hot_messengers import Bath
from v152_thermal_functions import gas


@pytest.fixture(scope="module")
def bath():
    return Bath(json.loads(previous.OUT_JSON.read_text(encoding="utf-8")))


def test_cold_interpolant(bath):
    with mp.workdps(50):
        for x in [0.,.08,.67,10.,63.,85.,171.,200.]:
            value = bath.original.origin(mp.mpf(x))
            slope = mp.diff(bath.original.origin,mp.mpf(x))
            assert abs(bath.potential(x,0)-float(value))<3.e-11
            assert abs(bath.potential(x,0,True)-float(slope))<5.e-12


def test_matrix_spectrum_and_derivative(bath):
    for x,t in [(0.,.75),(.7,.83),(63.,.7),(171.,1.)]:
        a,b = bath.h*x,bath.m
        result = 0.
        for shift,count in [(bath.h,1),(-bath.h,1),(0,2)]:
            masses = np.linalg.eigvalsh([[a*a+b*b+shift,a*b],[a*b,b*b]])
            result += count*t**4*sum(gas(masses/t**2,count==2))
        assert abs(bath.singlets(x,t)-result)<2.e-13
        if x:
            eps = 1.e-4
            for screen in (0,1):
                def value(r,force=False):
                    return bath.potential(r,t,force,log_coeff=.11,screen=screen)
                assert abs((value(x+eps)-value(x-eps))/(2*eps)-value(x,True))<2.e-10


def test_collisionless_matching_and_quadrature(bath):
    for xd in (1.,10.,20.):
        for heavy in (False,True):
            v = bath.free_streaming(xd,.8,xd,.8,heavy)
            assert abs(v-bath.singlets(xd,.8,True))<1.e-11
            x = np.array([20.,70.,180.])
            np.testing.assert_allclose(bath.free_streaming(x,.75,xd,.8,heavy),
                                       bath.free_streaming(x,.75,xd,.8,heavy,240),atol=1.e-10)


def test_high_temperature_limit_and_threshold_rejection(bath):
    x = brentq(lambda r:bath.potential(r,1.e9,True),0,bath.zero)
    target = bath.n*bath.b*bath.k/(bath.h**2+bath.n*bath.k**2)
    assert abs(x/target-1)<2.e-7
    for r,t in [(-.1,1),(1,-.1),(bath.zero,1),(1,100)]:
        with pytest.raises(ValueError):
            bath.potential(r,t,log_coeff=.1)
