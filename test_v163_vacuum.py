from math import pi

import pytest

from v163_vacuum import linear,loop


def test_particular_fluid_response():
    assert linear()==pytest.approx([0,-2/19])


def test_threshold_scales_and_sign():
    h = 1.19e-42
    q = loop(10000,h)
    assert q["correction_per_coupling_GeV2"]==pytest.approx(-1.e8/(16*pi*pi))
    assert 6.e-90<q["equal_size_coupling"]<7.e-90
    assert loop(20000,h)["equal_size_coupling"]/q["equal_size_coupling"]==pytest.approx(.25)
