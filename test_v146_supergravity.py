import json

import mpmath as mp
import pytest

from v146_supergravity import Model,P,TUNE,X,derivatives
from v146_minkowski import evaluate,solve
from susy_v145_radiative_wall_and_breaking_audit import OUT_JSON


def data():
    return json.loads(OUT_JSON.read_text(encoding="utf8"))["solution"]


def test_centering_preserves_metric_but_changes_gradient():
    with mp.workdps(60):
        plain,center = Model(data(),0),Model(data(),1)
        y = plain.start()
        a,b = plain.geometry(y),center.geometry(y)
        assert a[2] == b[2] and a[0] == b[0]
        assert b[1][:2] == [0,0] and all(v<0 for v in a[1][:2])
        assert plain.terms == center.terms
        with pytest.raises(ValueError):
            Model(data(),1,mediator_ratio=.5)


def test_wall_tadpole_and_frozen_energy_are_different():
    with mp.workdps(65):
        m = Model(data(),1)
        y = m.start()
        w,d,h,_ = derivatives(m.terms,y)
        assert mp.almosteq(w,y[TUNE]+m.a*y[X])
        assert d[TUNE] == y[P[0]]
        assert h[TUNE,P[0]] == 1
        # Starting with the usual constant estimate and fixing the wall
        # at its old solution leaves a large uncanceled F term.
        assert m.energy(y)>1000
        point,state,_,err = solve(m,digits=24)
        assert err<mp.mpf("1e-24") and abs(m.energy(point))<mp.mpf("1e-23")
        assert state["f"][X] != 0


def test_energy_and_full_gradient_away_from_cancellation():
    with mp.workdps(76):
        m = Model(data(),"0.99999995")
        y = m.start()
        y[0] -= mp.mpf(".003")
        y[3] += mp.mpf("1e-7")
        y[8] += mp.mpf("1e-10")
        st = evaluate(m,y)
        assert mp.almosteq(st["u"]*mp.exp(st["k"]),m.energy(y),rel_eps=mp.mpf("1e-53"))
        for i in (0,2,4,5,8,11,15,TUNE):
            def direct(x):
                y1 = y.copy()
                y1[i] += x
                return m.energy(y1)*mp.exp(-m.geometry(y1)[0])
            assert mp.almosteq(mp.diff(direct,0),st["du"][i],
                               rel_eps=mp.mpf("1e-48"),abs_eps=mp.mpf("1e-49"))
