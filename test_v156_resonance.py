from v156_inflation import Shelf
from v156_resonance import crossing_test


def test_breakdown_survives_metric_control():
    m = Shelf(.33471496398,.00593836116)
    result = crossing_test(m,32.5685968,bins=257,gravity=False)
    a,b,c = result["crossings"]
    assert a["linear_energy_ratio"]<1.e-5 and b["linear_energy_ratio"]<1.e-5
    assert 55<c["linear_energy_ratio"]<75
    assert 0<a["loss_over_V0"]<b["loss_over_V0"]<c["loss_over_V0"]<1.e-7
    assert 0<c["expansion_efolds"]<1.e-5
