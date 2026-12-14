import mpmath as mp
import pytest

from test_v147_wall_geometry import example
from v147_massive_flavors import no_scale_base, spectrum, eigenvalues, inertia
from v147_vacuum_checks import no_scale_excess, no_scale_trial, mixing_scan
from v147_wall_geometry import WallModel, solve


def test_no_scale_identity_breaking_and_metric():
    with mp.workdps(70):
        for point in (0,mp.mpc(".1",".21"),mp.mpc("-.12",".04")):
            assert abs(no_scale_excess(point,0))<mp.mpf("1e-65")
        for eps in (mp.mpf("1e-6"),mp.mpf("-.003")):
            assert mp.almosteq(no_scale_excess(0,1,eps),-3*eps/(1+eps),abs_eps=mp.mpf("1e-65"))
        with pytest.raises(ValueError):
            no_scale_excess(0,1,-1)
        m,y,s = no_scale_base(example())
        vals = eigenvalues(spectrum(m,y,s,1,no_scale=True))
        assert inertia(vals)==[62,0,0]
        assert max(map(abs,s["af"]))<mp.mpf("1e-50")
        r = no_scale_trial(example())
        assert r["quartic_positive_zero_negative"]==[64,0,0]
        assert r["neutral_mass_squared_over_gravitino_squared"]==[36,36]
        assert r["rigid_loop_gradient_at_origin_GeV3"]>1e20
        assert min(r["rigid_loop_curvatures_GeV2"])>0
        assert r["rigid_loop_at_origin_GeV4"]>r["rigid_loop_at_stationary_GeV4"]>1e34


def test_partner_mixing_does_not_change_the_background():
    with mp.workdps(84):
        m = WallModel(example())
        y,s,_,_ = solve(m,digits=50)
        rows = mixing_scan(m,y,s)
        lo,hi = rows["crossings_over_v3"]
        assert 0.004<lo<0.005<hi<0.006
        assert [r["negative_real_modes"] for r in rows["samples"]]==[4,4,2,0,0,0,0]
        control = spectrum(m,y,s,0)
        lifted = spectrum(m,y,s,1)
        for key in control:
            if not key.startswith("baryon3"):
                assert control[key]==lifted[key]
        assert inertia(eigenvalues(control))==[60,0,4]
        assert inertia(eigenvalues(lifted))==[64,0,0]
