import numpy as np

from susy_v150_visible_and_hidden_stability_audit import inputs
from v150_soft_flow import fit
from v150_joint_response import visible
from v151_visible_path import visible_slice, restoration_probe, symmetric_curvature, neutral


def test_visible_response_recovers_parent_and_gauge_orbits():
    row = fit(inputs()["refitted_inputs"]["fit"],loop=True)
    old = visible(row)
    new = visible_slice(row,1.)
    assert abs(new["value"]-float(old["value"]))<1.e-9
    assert abs(new["dz"]-float(old["dz"]))<1.e-9
    assert np.linalg.norm(new["matrix"]-old["matrix"])<1.e-8
    zcrit = restoration_probe(row)
    assert 8<zcrit<9
    for z in (1.07,1.5,4.,7.7,11.):
        result = visible_slice(row,z)
        ev = np.linalg.eigvalsh(result["matrix"])
        if z<zcrit:
            assert symmetric_curvature(row,z)<0
            assert max(abs(ev[:3]))<1.e-7<ev[3]
            assert result["value"]<neutral(row,z,0,0)[0]
        else:
            assert result["vev_TeV"]==0
            assert min(ev)>0
        def energy(q):
            return neutral(row,q,result["u"],result["d"])[0]
        step = 1.e-5
        direct = (energy(z+step)-energy(z-step))/(2*step)
        assert np.isclose(direct,result["dz"],rtol=1.e-7)
