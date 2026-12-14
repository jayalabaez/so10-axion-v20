import mpmath as mp
import numpy as np

from test_v150_soft_flow import parent_fit
from v146_supergravity import N, X
from v149_corrected_vacuum import Corrected
from v150_soft_flow import fit
from v150_visible_vacuum import gauge_vevs
from v150_joint_response import HIGGS, breaking_inputs, visible, spurion


def test_all_broken_gauge_tangents_and_cross_blocks():
    for loop in (False,True):
        row = fit(parent_fit(),loop=loop)
        vis = visible(row)
        _,_,_,u,d = gauge_vevs(row)
        vectors = np.zeros((8,3))
        vectors[[0,3],0] = [u,-d]
        vectors[[4,7],1] = [u,d]
        vectors[[5,6],2] = [u,-d]
        assert np.linalg.norm(vis["matrix"][:,HIGGS]@vectors)<1e-9
        assert np.linalg.norm(vis["h"][8:,:8]@vectors)<1e-9
        ev = np.linalg.eigvalsh(vis["matrix"])
        assert np.max(abs(ev[:3]))<1e-8 and ev[3]>0


def test_spurion_real_and_imaginary_hessians():
    with mp.workdps(70):
        row = fit(parent_fit(),loop=True)
        m = Corrected(breaking_inputs(row))
        y = m.initial()
        ell,dd = spurion(m,y)
        for unit,sign in ((1,1),(mp.j,-1)):
            def path(t,v):
                n = y[N[0]]+unit*v
                return n/(m.bare+m.k*(y[X]+unit*t)*n)
            z0 = path(0,0)
            assert mp.almosteq(mp.diff(path,(0,0),(1,0))/z0,unit*ell[X])
            assert mp.almosteq(mp.diff(path,(0,0),(1,1))/z0,
                               sign*(dd[X,N[0]]+ell[X]*ell[N[0]]))
