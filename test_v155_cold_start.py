import json

from susy_v154_higgs_portal_audit import inputs, OUT_JSON
from v155_thresholds import Bath, Spectrum
from v155_cold_start import displacement


def test_displacement_and_cold_hierarchy():
    parent = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    bath = Bath(Spectrum(inputs()[1]))
    for hi in (1.e-6,1.e-4,1.e-3):
        a = displacement(parent,bath,1000.,hi)
        assert a["normalized_displacement_upper"]<.001
        assert 0<a["initial_shift_GeV"]<a["canonical_amplitude_upper_GeV"]
        assert a["T_peak_GeV"]<.02*a["mass_GeV"]
        assert a["epsilon"]<1.e-4
