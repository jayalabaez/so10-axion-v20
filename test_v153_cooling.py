from math import pi, sqrt

import pytest
from scipy.integrate import quad

from susy_v151_messenger_escape_audit import inputs
from v152_hot_messengers import Bath
from v152_thermal_history import GSTAR, MPL
from v153_cooling import late_check


def test_late_integral_and_initial_condition():
    m = Bath(inputs()[0])
    row = dict(outcome="inside",final=dict(x=.09,t=.08,total=.002))
    result = late_check(m,row)
    mass = result["mass_GeV"]
    def gain(z):
        t = mass/z
        s = 2*pi*pi*GSTAR*t**3/45
        h = sqrt(pi*pi*GSTAR/90)*t*t/MPL
        return s*16*sqrt(pi*z)/(mass**2*h*z)
    ref = quad(gain,result["z"],float("inf"))[0]
    assert result["max_inverse_yield_gain"]==pytest.approx(ref,rel=1.e-8)
    assert 1.e7<result["conditional_excess"]<2.e7
    row["final"]["total"] = 1.e-9
    assert late_check(m,row)["conditional_excess"]>1.e6
    row["outcome"] = "upper_exit"
    with pytest.raises(ValueError):
        late_check(m,row)
