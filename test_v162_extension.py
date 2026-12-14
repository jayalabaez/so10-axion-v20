import pytest

from v162_extension import example,identities,shift_box,width


def test_connected_bound_and_looser_controls():
    assert all(identities().values())
    w = width()
    assert w["path_box"]==[-11,15]
    assert w["epoch_box"]==[-6,5]
    assert w["maximum_span"]==41
    assert width(2.5,5,10)["maximum_span"]==pytest.approx(62.75)
    assert width(3,10,10)["maximum_span"]==209
    with pytest.raises(ValueError):
        width(2,4,10)


def test_interval_extrema_and_interior_values():
    for lo,hi,a,b in ((0,4,0,10),(3,4,10,10),(0,1.2,4,8),(0,.6,0,2)):
        low,high = shift_box(lo,hi,a,b)
        for i in range(51):
            u = lo+(hi-lo)*i/50
            for beta in (0,.13,.5,.78,1):
                for density in (a,(a+b)/2,b):
                    y = u*u-1-density-2*beta*(u-1)
                    assert low-1.e-12<=y<=high+1.e-12


def test_exponential_tradeoff():
    for n in (.01,.2,.5,.5001,1,2):
        q = example(n)
        if q["maximum_late_span"]>=4:
            assert q["supremum_kinetic_at_epoch"]<=0
        if q["supremum_kinetic_at_epoch"]>0:
            assert q["maximum_late_span"]<4
