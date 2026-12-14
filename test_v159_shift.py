import mpmath as mp

from v159_shift import point,block,dressed,direct,threshold,X


def test_metric_by_independent_full_potential():
    with mp.workdps(88):
        model,y,p = point()
        m = model.m
        p.update(x=mp.sqrt(m.f)*y[X],F=m.planck,f=m.f)
        u = mp.mpf(10000)
        for xi in (0,1):
            q = dressed(p,xi)
            _,_,bosons = block(q,u/q["Z"],model.lam,model.kappa)
            assert direct(model,y,xi,[u,0,0,0],u)==0
            assert direct(model,y,xi,[-u,0,0,0],u)==0
            for axis,M in zip((1,mp.j),bosons):
                for direction in ([1,0,0,0],[1,2,3,4],[0,-1,0,1]):
                    eps = mp.mpf("1e-14")
                    def path(t):
                        z = [d*axis*t for d in direction]
                        z[0] += u
                        return direct(model,y,xi,z,u)
                    actual = (path(eps)+path(-eps))/(2*eps**2)
                    w = mp.matrix(direction)
                    expected = mp.fdot(w,M*w)*q["Z"]/p["r"]
                    assert abs(actual-expected)<mp.mpf("1e-21")


def test_supertrace_at_zero_common_term():
    with mp.workdps(75):
        p = dict(r=mp.mpf(1),b=mp.mpf(1),A=mp.mpf(".2"),R=mp.mpf("-.04"),S=mp.mpf("-.4"))
        out = threshold(p,mp.mpf(10000),mp.mpf(".3"),mp.mpf(".4"),mp.mpf(10000))
        # Even cancelling the off-diagonal term leaves the C projector.
        assert abs(out["supertrace2_GeV2"])<mp.mpf("1e-57")
        assert abs(out["supertrace4_GeV4"]-mp.mpf(".0032"))<mp.mpf("1e-55")
