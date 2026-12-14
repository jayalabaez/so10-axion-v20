from itertools import combinations
import json

import pytest
import sympy as sp

import v142_wall_instantons as modes
import susy_v142_wrapped_wall_instanton_audit as audit


def test_subgroup_index_using_real_plane_generators():
    # Direct adjoint action in the defining 11, independent of the weights.
    j = sp.Matrix([[0,-1],[1,0]])
    h = sp.diag(j,j,2*j,2*j,2*j,0)
    basis = list(combinations(range(11),2))
    def adjoint(generator):
        columns = []
        for i,r in basis:
            x = sp.zeros(11)
            x[i,r],x[r,i] = 1,-1
            y = generator*x-x*generator
            columns.append(sp.Matrix([y[a,b] for a,b in basis]))
        return sp.Matrix.hstack(*columns)
    stabilizer = sp.Matrix.hstack(*adjoint(h).nullspace())
    proj = stabilizer*(stabilizer.T*stabilizer).inv()*stabilizer.T
    for group,t in (("color",sp.diag(sp.zeros(4),j,-j,sp.zeros(3))),
                    ("weak",sp.diag(j,-j,sp.zeros(7)))):
        data = modes.gauge_restriction(group)
        assert h*t == t*h
        a = adjoint(t)
        assert -sp.trace(t*t)/2 == data["vector"]
        assert -sp.trace(a*a)/2 == data["adjoint"]
        assert -sp.trace(proj*a*a)/2 == data["unbroken"]
        assert -sp.trace((sp.eye(55)-proj)*a*a)/2 == data["broken"]
        light = sp.Matrix.hstack(*(h-sp.I*sp.eye(11)).nullspace())
        projector = light*(light.H*light).inv()*light.H
        assert -sp.trace(projector*t*t)/2 == data["Higgs_pair_mass_eigenvalues_in_iv_units"].count(0)
    with pytest.raises(ValueError):
        modes.gauge_restriction("unknown")


def test_mass_insertions_track_removed_horizontal_weight():
    for name,sector in audit.build_report()["wall"].items():
        if name not in ("color","weak"):
            continue
        data = sector["rows_UV_IR_horizontal"]
        removed = sum((u-v)*q for u,v,q in data.values())
        power = sum(sector["Xminus_powers_at_Higgs_and_other_sites"])-sector["Xplus_power_at_Higgs_site"]
        assert removed+2*power == 0
        assert sector["horizontal_UV_IR"][0] == -20
        assert sector["number_absorbed_by_bilinears"] == (58 if name=="color" else 50)
        assert sector["light_Higgs_modes"]+sector["gaugino_modes"]+sector["family_modes"] == 18


def test_spurions_and_family_counts():
    family = json.loads((audit.ROOT/"SUSY_V134_UNTWISTED_GAUGE_HEXAGONAL_VACUUM_AUDIT.json").read_text(
        encoding="utf-8"))["chiral_wall_sector"]["light_chiral_matter_color_weak_sixY_per_family"]
    data = modes.selection_rules(family)
    assert data["theta_spurions_3R_3B_A"] == {"color":[0,0,12],"weak":[0,9,8]}
    assert data["solution"] == {"kc":"1/3","kw":"0","p":"1"}
    with pytest.raises(ValueError):
        modes.selection_rules([rep for rep in family if abs(rep[0]) != 3])


def test_non_diagonal_yukawas_and_singular_limit():
    hu,hd,ku,kd = sp.symbols("hu hd ku kd")
    yu = sp.Matrix([[2,0,1],[1,3,2],[0,1,4]])
    yd = sp.Matrix([[1,2,0],[4,1,0],[1,1,3]])
    m = sp.Matrix.vstack((hu*yu).row_join(hd*yd),(ku*yu).row_join(kd*yd))
    assert sp.expand(m.det()-yu.det()*yd.det()*(hu*kd-hd*ku)**3) == 0
    assert m.subs({hu:1,hd:2,ku:1,kd:2}).rank() == 3
    assert m.subs({hu:0,hd:0,ku:0,kd:0}).rank() == 0
    assert m.subs({hu:1,hd:0,ku:0,kd:1}).rank() == 6
    assert modes.massive_color_branch()["dW_dT_at_fixed_X"] == "-C*X*exp(-T/3)/3"
