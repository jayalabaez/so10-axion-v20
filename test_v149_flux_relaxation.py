import mpmath as mp
import pytest

from v149_flux_relaxation import bounce


def test_signed_caps_and_israel_junction():
    with mp.workdps(85):
        f = mp.mpf("3.7")
        gap = mp.mpf(".08")
        for s in map(mp.mpf,(".02","1","4")):
            tension = 2*f*mp.sqrt(s*gap/3)
            for x in map(mp.mpf,(".3","1.6")):
                outside = x*gap
                trial = bounce(outside,gap,tension,f)
                r = trial["radius"]
                left,right = trial["inner"],trial["outer"]
                assert mp.almosteq(left-right,r*tension/(2*f**2))
                assert mp.almosteq(left**2,1-(outside-gap)*r*r/(3*f**2))
                assert mp.almosteq(right**2,1-outside*r*r/(3*f**2))
                direct = 2*mp.pi**2*r**3*tension+12*mp.pi**2*f**4*(
                    (left**3-1)/(outside-gap)-(right**3-1)/outside)
                assert mp.almosteq(direct,trial["B"],rel_eps=mp.mpf("1e-70"))


def test_flat_limit_and_gravitational_suppression():
    with mp.workdps(80):
        f = mp.mpf("2.435e18")
        gap = mp.mpf("7e-48")
        flat = bounce(2*gap,gap,gap**mp.mpf(".75"),f)
        assert mp.almosteq(flat["B"],27*mp.pi**2/2,rel_eps=mp.mpf("1e-55"))
        for s in map(mp.mpf,("1e-50",".1","1","5","1e6")):
            for x in (1,mp.mpf("1.5"),2):
                b = bounce(x*gap,gap,2*f*mp.sqrt(s*gap/3),f)
                assert b["B"]>=mp.pi**2*f**4*min(s**2,1)/gap
        with pytest.raises(ValueError):
            bounce(0,gap,1,f)
