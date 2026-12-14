"""Cross-check fixed-coefficient derivatives against the complex potential."""

import json
import mpmath as mp
import pytest

from susy_v147_kahler_symmetry_and_stability_audit import OUT_JSON
from test_v147_massive_flavors import raw_energy
from v146_supergravity import TUNE
from v147_wall_geometry import evaluate
from v147_massive_flavors import quadratic
from v148_fixed_vacuum import (Model, dual_solve, freeze, longitudinal, response,
                               solve, spectrum)


def example():
    return json.loads(OUT_JSON.read_text(encoding="utf-8"))["quark_threshold"]


def test_physical_mass_matrix_at_nonzero_uncompensated_energy():
    with mp.workdps(92):
        m = Model(example(),p=".5",extra=[("2","-100")])
        y,s,d,_,_ = solve(m,digits=60)
        assert y[TUNE]==mp.mpf(".5")
        assert abs(s["u"])>mp.mpf(".1")
        assert abs(m.physical(y,-d["value"]))<mp.mpf("1e-72")
        blocks = spectrum(m,y,s,d)
        for sign,unit,label in ((1,1,"real"),(-1,mp.j,"imag")):
            data = response(m,y,evaluate(m,y,sign),sign)
            vals,basis = mp.eigsy(longitudinal(m,y,data))
            for j in (0,1,4,16):
                direction = list(m.frame(y)*basis[:,j])+[0]
                def path(t):
                    z = [x+unit*t*v for x,v in zip(y,direction,strict=True)]
                    return m.physical(z,-d["value"])
                value = mp.diff(path,0,2)*(m.f/m.planck)**2/2
                assert mp.almosteq(vals[j],value,rel_eps=mp.mpf("1e-47"))
            # Raw SU(3) baryon calculation includes the entire complex
            # partner metric. The U-only transverse curvature is insufficient.
            z = 1+quadratic(m,y,1,True,1)[2]
            def test_path(t):
                _,k = m.logs(y,mp.sqrt(z)*t*unit)
                vacuum = -d["value"]*mp.exp(m.p*k)-100*mp.exp(2*k)
                return raw_energy(m,y,t*unit,1,True,1)+vacuum
            measure = z/s["logs"][m.site]
            v = mp.diff(test_path,0,2)*(m.f/m.planck)**2/(2*measure)
            assert mp.almosteq(v,blocks["baryon3_"+label][1][0],rel_eps=mp.mpf("1e-42"))
        y[TUNE] += 1
        with pytest.raises(ValueError):
            solve(m,y)


def test_two_volume_constraints_and_frozen_curvature_at_independent_ratio():
    with mp.workdps(93):
        m = Model(example())
        target = mp.mpf("1.000002")
        y,s,h,_,_ = dual_solve(m,target,digits=57)
        assert abs(mp.exp(s["k"]/2)-target)<mp.mpf("1e-56")
        model,wall,bulk = freeze(m,s,h,-10000,"1.5")
        assert abs(model.physical(y,wall))<mp.mpf("1e-75")
        assert abs(bulk)>1000
        d = response(model,y,s)
        direction = mp.matrix([1,-1]+[0]*(TUNE-2))
        path = lambda t:model.physical([y[0]+t,y[1]-t]+y[2:],wall)
        assert abs(mp.diff(path,0))<mp.mpf("1e-55")
        assert mp.almosteq(mp.diff(path,0,2),mp.fdot(direction,d["hessian"]*direction),
                           rel_eps=mp.mpf("1e-54"))
        with pytest.raises(ValueError):
            dual_solve(m,0)
        with pytest.raises(ValueError):
            freeze(model,s,h)
