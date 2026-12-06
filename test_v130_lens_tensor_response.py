"""Independent chain and torsion checks for the smooth tensor witness."""

import json
from itertools import product
from pathlib import Path

import sympy as sp

from v130_lens_tensor_response import (
    build_lens_tensor_response, lens_family_check, mapping_torus_linking, source_projection,
)


def test_mapping_torus_bounds_twice_the_translation():
    j = sp.Matrix([[0, -1], [1, 0]])
    for monodromy in (j, j.inv()):
        result = mapping_torus_linking(monodromy)
        sweep = sp.Matrix(result["swept_integral_cycle"])
        assert (monodromy - sp.eye(2))*sweep == sp.Matrix([2, 0])
        assert result["translation_coinvariant_order"] == 2
        assert result["linking_turns"] == "1/2"


def test_integral_half_class_and_pushforward_for_each_sign_pattern():
    b, tau = [2, -1], [-60, -18]
    # The universal identity is evaluated integrally, before reduction mod 2.
    for n in product((0, 1), repeat=5):
        for k in (0, 1):
            h = sum(n)+2*k
            twice_ell = sum(i*i for i in n)-h*h
            assert twice_ell % 2 == 0
            direct = [(-bb*(twice_ell//2)+tt*h*h) % 2 for bb, tt in zip(b, tau)]
            assert source_projection(b, tau, sum(n)) == direct


def test_smooth_tensor_on_the_four_decorations():
    root = Path(__file__).resolve().parent
    payloads = [json.loads(next(root.glob(f"SUSY_V{n}_*.json")).read_text(encoding="utf-8"))
                for n in (119, 120, 129)]
    result = build_lens_tensor_response(*payloads)
    assert json.loads(json.dumps(result)) == result
    assert result["fiber_integrated_sources_in_units_of_4m"] == [0, 1]
    assert result["base_pairings_for_all_even_characteristics_mod_one"] == ["0"]*8
    assert list(result["ordinary_smooth_turns_by_sector"].values()) == ["0"]*4
    tadpole = result["integral_tadpole"]
    image = tadpole["pi_push_cY_lens_Z8"]
    charge = tadpole["required_pi_push_magnetic_current_lens_Z8"]
    assert image == [0, 4] and [(a+b) % 8 for a, b in zip(image, charge)] == [0, 0]
    assert tadpole["split_t0_atlas_pi_push_cY_lens_Z8"] == [0, 0]


def test_source_free_projection_removes_Q_on_lens_pullbacks():
    for k, j, flux in product(range(1, 16), range(8), (-3, 1, 2)):
        row = lens_family_check(k, j, flux)
        assert row["pi_push_second_source_lens_coefficient"] == (j % 2)*4*k
        assert row["Q_turns"] == ("1/2" if (k*j*flux) % 2 else "0")
        if row["pi_push_second_source_lens_coefficient"] == 0:
            assert row["Q_turns"] == "0"
    # Agreement of Q need not imply vanishing of the projected source.
    assert lens_family_check(2, 1)["pi_push_second_source_lens_coefficient"] == 8
    assert lens_family_check(2, 1)["Q_turns"] == "0"
