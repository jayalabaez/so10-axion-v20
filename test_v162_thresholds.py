import mpmath as mp
import pytest

from v162_thresholds import gaussian,response,top


def test_unrounded_large_constant_and_rescaling():
    with mp.workdps(152):
        b = mp.mpf(".5")
        target = mp.mpf("2.518604614e-47")
        for v in (mp.mpf("2.18e35"),mp.mpf("-8.27e35")):
            row = response("trial",v,target,b)
            logx = row["log10_speed"]*mp.log(10)
            assert abs(v/target+2*b*logx-1)<mp.mpf("1e-60")
            e = row["epsilon_positive_for_unit_response"]
            new_u2 = (b-e*row["ratio"])/(b-e)
            assert abs(abs(new_u2-1)-1)<mp.mpf("1e-70")
            # Verify the uneliminated Friedmann and current constraints at half the offset.
            e /= 2
            speed = (mp.sqrt((b-e*row["ratio"])/(b-e))-1)/e
            assert abs((1+e*speed)**2-v/target-2*b*(speed+e*speed**2/2))<mp.mpf("1e-57")


def test_measure_dependence():
    for n in (1,6,15):
        for s in (-.7,1.3):
            d = gaussian(n,s)
            assert d["flat_log_action"]==pytest.approx(-n*s)
            assert abs(d["weighted_log_action"])<1.e-11


def test_visible_threshold():
    with mp.workdps(108):
        q = top()
        assert q["scales_GeV"]==[5000,10000,20000]
        assert abs(q["values_GeV4"][1]/mp.mpf("-6.4430614066322e14")-1)<mp.mpf("1e-12")
        assert q["values_GeV4"][0]>0>q["values_GeV4"][2]
