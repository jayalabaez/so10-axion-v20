import mpmath as mp

import v159_shift as old
import v160_pairing as pairs


def test_coupled_metric_and_mass_degeneracy():
    with mp.workdps(98):
        model,y,p = pairs.background()
        k,a,b = pairs.coefficients(p)
        assert k<0<a and b<0
        matched = [a,a,b,b]
        H,d,B,_ = pairs.blocks(p,matched,[k]*4)
        assert max(mp.norm(d),mp.norm(B))<mp.mpf("1e-82")
        assert mp.norm(H-old.block(p,10000,model.lam,model.kappa)[1])>0
        for slopes,ks in [(matched,[k]*4),([.23,.54,1.,-.4],[0,-1,2,.8])]:
            H,d,B,_ = pairs.blocks(p,slopes,ks)
            for axis,block in [(1,H+d+B),(mp.j,H+d-B)]:
                for z in ([1,0,0,0],[0,0,0,1],[1,2,3,4],[3,0,-2,1]):
                    eps = mp.mpf("1e-16")
                    def path(t):
                        fields = [j*t*axis for j in z]
                        fields[0] += 10000
                        return pairs.direct(model,y,p,slopes,ks,fields)
                    baseline = path(0)
                    assert abs(baseline)<mp.mpf("1e-55")
                    actual = (path(eps)+path(-eps)-2*baseline)/(2*eps**2)
                    expected = mp.fdot(mp.matrix(z),block*mp.matrix(z))/p["r"]
                    assert abs(actual-expected)<mp.mpf("1e-22")


def test_single_slope_limit():
    p = dict(A=.2,r=1.,b=1.,R=-.16,S=-.62,L=.3,d0=-.12,rho=.1,x=1,U=1,F=1000)
    H,d,B,_ = pairs.blocks(p,[0]*4,[0]*4)
    _,old_H,old_scalar = old.block(p,10000,.3,.4)
    assert mp.norm(H-old_H)<1.e-8
    assert mp.norm(H+d+B-old_scalar[0])<1.e-8
    assert mp.norm(H+d-B-old_scalar[1])<1.e-8
