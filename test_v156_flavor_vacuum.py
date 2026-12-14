import mpmath as mp

from susy_v155_cold_reheating_audit import inputs
from v156_flavor_vacuum import Local


def test_hessian_from_direct_complex_potential():
    parent,_,data = inputs()
    with mp.workdps(85):
        m = Local(data,parent)
        z,summary = m.solve()
        assert summary["inertia"]==[19,1,0]
        _,h,k,q,_,_ = m.matrices(z)
        assert mp.norm(k*q)<mp.mpf("1e-12")
        for idx in ([0,1,3,4,6],[3,4,7,8,9],[5,6,7]):
            v = mp.matrix([i+1 if i in idx else 0 for i in range(10)])
            for s,mat in [(1,h),(mp.j,k)]:
                def scalar(t):
                    return m.energy(z+s*v*t/mp.sqrt(2))
                assert abs(mp.diff(scalar,0,2)/mp.fdot(v,mat*v)-1)<mp.mpf("1e-32")
        assert abs(summary["shift_C_plus_GeV"])<.01
        assert summary["vacuum_change_GeV4"]>mp.mpf("1e19")
