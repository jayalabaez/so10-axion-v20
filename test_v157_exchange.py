import pytest
from scipy.integrate import quad
from math import exp,pi,sqrt

from v157_exchange import green


def test_positive_sums_and_independent_heat_kernel():
    for ratio in (.25,.5,1.):
        row = green(ratio)
        assert row["three_images"]<row["sum"]
        assert row["tail_bound"]<1.e-14
        dist = row["minimum_distance_times_mu"]
        integral = quad(lambda s:exp(-s-dist**2/(4*s))/s,0.,float("inf"),epsabs=1.e-14)[0]
        assert 9*integral/(4*pi)==pytest.approx(row["three_images"],rel=1.e-10)
        partial = green(ratio,4)
        assert 0<row["sum"]-partial["sum"]<partial["tail_bound"]
    with pytest.raises(ValueError):
        green(0.)
