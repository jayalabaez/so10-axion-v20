import json
import mpmath as mp

from v146_vacuum_checks import check_solution
from v146_supergravity import Model,TUNE
from susy_v145_radiative_wall_and_breaking_audit import OUT_JSON


def test_negative_control_cannot_be_claimed_within_its_domain():
    data = json.loads(OUT_JSON.read_text(encoding="utf8"))["solution"]
    baseline = check_solution(data,0)
    assert baseline["positive_zero_negative"] == [94,0,0]
    assert baseline["driver_abs_over_M"][1] > 1
    assert baseline["driver_abs_over_strong_scales"][1] > 1.e5
    assert not baseline["both_driver_masses_below_strong_scales"]


def test_energy_sign_change_and_multiplicities():
    data = json.loads(OUT_JSON.read_text(encoding="utf8"))["solution"]
    selected = check_solution(data,1)
    lower,upper = selected["relative_detuning_1e_minus_90_energy_GeV4"]
    assert lower > 0 > upper
    blocks = selected["spectrum_GeV2"]
    assert sum(r["multiplicity"]*len(r["eigenvalues"]) for r in blocks.values()) == 94
    assert min(min(r["eigenvalues"]) for r in blocks.values()) > 8.e4
    assert selected["driver_abs_over_strong_scales"][1] < 1.e-5
    with mp.workdps(135):
        m = Model(data,1)
        y = list(map(mp.mpf,selected["coordinates_z_offsets_D2_D3_X_P_N_Y_S"]))
        y.append(mp.mpf(selected["c_tadpole"]))
        assert abs(m.energy(y)*m.f**2) < mp.mpf("1e-50")
        # A low precision display value does not reproduce a tuned vacuum.
        y[TUNE] = mp.mpf(mp.nstr(y[TUNE],16))
        assert abs(m.energy(y)*m.f**2) > 1
