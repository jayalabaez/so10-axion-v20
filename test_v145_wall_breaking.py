import mpmath as mp
import pytest

import v145_wall_breaking as wall


def test_tree_blocks_and_normal_index():
    op,fermions = wall.normal_weights()
    assert op == [2]*6 and sorted(fermions)==[-1,-1,1,1]
    for radius in (0,.2,1,10):
        for sign in (-1,0,1):
            a,b = wall.chiral_masses(radius,.6,2,sign)
            assert a*b == pytest.approx(4*(4+sign*.6))
            assert a+b == pytest.approx(8+.36*radius**2+sign*.6)
            assert a>0


def test_breaking_stationary_point_and_both_real_directions():
    data = {"messenger_GeV":4.e11,"gm_GeV":4.e5,"messenger_chiral_components":53}
    row = wall.breaking_certificate(data)
    assert row["messenger_fractional_split"] == pytest.approx(1.e-6)
    assert row["f_GeV2"] == pytest.approx(4.e18)
    with mp.workdps(45):
        x = mp.mpf(row["X_GeV"])/row["sqrt_f_GeV"]
        bare = mp.mpf(row["bare_mass_GeV"])/row["sqrt_f_GeV"]
        def energy(a,b):
            return wall.cw(a,b,bare,53,mp.mpf(".6"),mp.mpf(2),mp.mpf(".04"))
        step = mp.mpf("1e-5")
        for dx,dy in ((step,0),(-step,0),(0,step),(0,-step)):
            assert energy(x+dx,dy)>energy(x,0)
    with pytest.raises(ValueError):
        wall.breaking_certificate(data,mass_ratio="0.5")
