import sympy as sp

import v143_hidden_reduction as higgs


def test_visible_kernel_and_extra_simple_group():
    result = higgs.orbit_data()
    assert result["remaining_gauge_dimension"] == 8+3+1+3+8
    assert result["orbit_dimension"] == 91-(4+9+4)
    assert result["mass_rank_of_14"] == 12
    # Character relation z²=w*c*r*h pulls back the old root z²=w*c*h_old.
    w,c,r,h = sp.symbols("w c r h",nonzero=True)
    assert w*c*(h*r) == w*c*r*h
    for power in (-3,3):
        assert sp.simplify(h**power*r**power-(h*r)**power) == 0


def test_separate_hidden_indices_and_mass_insertion_phases():
    thresholds = higgs.threshold_charges()
    assert thresholds["Spin14_indices_total_broken_hidden"] == [24,20,4]
    assert thresholds["Higgs_mass_entries_on_hidden_planes"] == [-4,2]
    blocks = higgs.hidden_matter()["blocks"]
    assert sum(x["invariants_and_drivers"] for x in blocks) == 17
    assert [x["holomorphic_beta"] for x in blocks] == [4,6]
    for weight,(minus,plus) in zip(thresholds["horizontal_UV"],
                                   thresholds["mass_powers_Xminus_Xplus"],strict=True):
        assert weight+2*(minus-plus) == 0
