import mpmath as mp

from susy_v150_visible_and_hidden_stability_audit import inputs
from v151_supergravity_path import Path
from v148_fixed_vacuum import response
from v146_supergravity import X, real
from v150_joint_response import spurion


def test_stationary_saddle_and_frozen_path():
    with mp.workdps(92):
        path = Path(inputs()["refitted_inputs"])
        y,s,v = path.relax(173,True)
        ell,_ = spurion(path.m,y)
        d = response(path.m,y,s)
        grad = d["grad"]+path.eta*real(v["dz"])*path.raw(y)/path.ref*ell
        assert max(map(abs,grad))<mp.mpf("1e-21")
        assert path.curvature(y,s,v,True)[0]==[158,3,1]
        # Independent CP gradient along the unstable hidden direction
        # with visible fields held fixed for the hidden potential alone.
        def hidden(r):
            trial = y.copy()
            trial[X] = r
            return path.m.physical(trial)
        assert mp.almosteq(mp.diff(hidden,y[X]),d["grad"][X],abs_eps=mp.mpf("1e-63"))
        assert mp.diff(hidden,y[X],2)<0
        assert path.fixed(830)>0>path.fixed(850)>path.fixed(2300)
        assert abs(path.fixed(-path.y[X]))<mp.mpf("1e-31")
