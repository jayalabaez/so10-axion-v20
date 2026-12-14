import pytest

from susy_v155_cold_reheating_audit import inputs
from v156_consistency import neutral_pair, spurions
from v156_flavor import ETA, U


def test_stronger_selection_and_power_counting():
    M = 5.e15
    r = spurions(M)
    assert r["residues"]["eta C"]==2
    assert all(v==0 for k,v in r["residues"].items() if k!="eta C")
    assert r["holomorphic_t_B_GeV2"]==pytest.approx(ETA*U**3/M,rel=1.e-12,abs=0.)
    assert r["holomorphic_t_B_GeV2"]<1.e-7


def test_neutral_pair_changes_sign_and_is_suppressed_at_order_six():
    v154,_,data = inputs()
    for order in (4,6):
        positive = neutral_pair(data,v154,order)
        negative = neutral_pair(data,v154,order,-1)
        assert positive["power"]==order//2-1
        assert positive["product_shift_GeV2"]<0<negative["product_shift_GeV2"]
        for result in (positive,negative):
            leading = 2*data["top_stop_joint"]["f_GeV2"]*U**2*float(result["coupling"])
            measured = float(result["relaxed"]["vacuum_change_GeV4"])
            assert measured==pytest.approx(leading,rel=1.e-12,abs=0.)
            assert measured==float(result["analytic_change_GeV4"])
