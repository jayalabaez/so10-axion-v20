from itertools import product

from v133_c3_local_anomaly import fixed_point_index, local_moments


def test_torus_orbit_weight_and_fixed_site_obstruction():
    for m in range(3):
        assert 3*fixed_point_index(m)-int(m == 0) == -fixed_point_index(1)*3*(-1)
    assert [local_moments(k) for k in (1,2,0)] == [[-2,2,-16],[2,-2,16],[0,0,0]]


def test_independence_from_vector_hyper_flavor():
    for phases in product(range(3),repeat=3):
        assert [local_moments(k,phases)[2] for k in (1,2,0)] == [-16,16,0]
