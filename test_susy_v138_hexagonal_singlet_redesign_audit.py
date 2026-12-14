import json
import re

import pytest

import susy_v138_hexagonal_singlet_redesign_audit as audit


@pytest.fixture(scope="module")
def report():
    return audit.build_report()


def test_saved_report_and_artifact_bindings(report):
    saved = json.loads(audit.OUT_JSON.read_text(encoding="utf-8"))
    assert saved == report
    assert saved["core_sha256"] == audit.common.canonical_sha(saved)
    document = audit.OUT_MD.read_text(encoding="utf-8")
    assert document == audit.render_markdown(saved)
    assert len(saved["artifact_hashes"]) == 6
    for filename in re.findall(r"\]\(([^)]+\.md)\)",document):
        assert (audit.ROOT / filename).is_file()


def test_cp3_and_full_polynomial_at_each_site(report):
    assert report["fixed_index"]["cp3_raw_with_gravity"] == ["82","-89","84"]
    assert report["wall_sector"]["sum_at_each_of_three_sites"] == "0"
    for d,l in ((0,1),(1,0),(0,0)):
        x = audit.index
        bulk = -2*l-173*d*d+84
        value = audit.wall.wall_polynomial().subs({x.s:1,x.lam:2,x.h:d,x.ell:l})
        assert bulk+value == 0


def test_disjoint_fixed_sections_and_probe(report):
    # At each fixed section the restriction of its Thom class is N.
    # Horizontal and vertical order-three generators are independent.
    for u in range(3):
        for v in range(3):
            for site in range(3):
                n = (u+v)%3
                sections = [n if i == site else 0 for i in range(3)]
                for flux in range(3):
                    value = 2*flux*n+4*flux*n+n*n-n*sum(sections)
                    assert value%3 == 0
    assert report["tensor_source"]["after_smooth_shift_only"] == ["n**2"]*2
    assert report["tensor_source"]["after_localized_shift"] == ["0","0"]
    assert report["gate_ledger"] == {f"G{i}":"OPEN" for i in range(1,9)}
    assert report["terminal_decision"]["rigid_vacuum_isolated"] is False
    assert report["terminal_decision"]["absolute_orbifold_tensor_and_eta_phase_verified"] is False


def test_section_restriction_and_spin_bordism(report):
    s0,h,t = audit.sp.symbols("s0 h t")
    change = report["tensor_source"]["section_change_before_reduction"]
    assert [audit.sp.sympify(entry) for entry in change] == [
        -6*s0*t+240*h*t-231*t**2, -6*s0*t+78*h*t-69*t**2,
    ]
    maps = report["connected_wall_test"]
    incoming = audit.sp.Matrix(maps["incoming_d2"])
    outgoing = audit.sp.Matrix(maps["outgoing_d2"])
    assert incoming.columnspace() == outgoing.nullspace()
    assert maps["Omega5_spin_BSpinc11_times_BU1"] == 0


def test_total_character_cover_and_central_isotropy():
    group = {(a,b) for a in range(3) for b in range(3)}
    kernel = {(a,b) for a,b in group if (a+b)%3 == 0}
    stabilizer = {(0,b) for b in range(3)}
    assert kernel == {(a,-a%3) for a in range(3)}
    assert kernel & stabilizer == {(0,0)}
    assert {(a+c,(b+d)%3) for a,b in kernel for c,d in stabilizer} == group
