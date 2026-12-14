import mpmath as mp
from types import SimpleNamespace

from v158_jet import Jet
from v158_threshold import trace_kernel,correction


def test_threshold_through_an_exact_degeneracy():
    with mp.workdps(72):
        z = Jet(mp.mpf(0),{0:1})
        H = [[9+z,z*2],[z*2,9-z]]
        jet = trace_kernel(H,0,mp.mpf(2))
        def direct(t):
            def term(x):
                return x*x*(mp.log(x/4)-mp.mpf("1.5"))
            return term(9+t*mp.sqrt(5))+term(9-t*mp.sqrt(5))
        assert jet.g[0]==0
        assert abs(jet.h[0,0]-mp.diff(direct,0,2))<mp.mpf("1e-54")


def test_two_cp_blocks_against_direct_real_masses():
    with mp.workdps(70):
        m = SimpleNamespace(m=SimpleNamespace(f=mp.mpf("1e18"),M=mp.mpf("5e15")),
                            t=1420,u=10000,lam=mp.mpf(".3"),kappa=mp.mpf(".4"))
        contact = (-.75,-1,-1,-1)
        a,b = m.lam,m.kappa
        z = mp.matrix([9879,-1413,mp.mpf("-.35"),mp.mpf(".0002")])
        v = mp.matrix([1,2,-3,4])
        Q = mp.mpf(10000)
        def direct(t):
            c,x,d,e = z+t*v
            J = mp.matrix([[2*a*d,b*e,2*a*c,b*(x+m.t)],
                           [b*e,2*a*d,2*a*x,b*c],[2*a*c,2*a*x,0,0],[b*(x+m.t),b*c,0,0]])
            fc,ft = 2*a*d*c+b*e*(x+m.t),2*a*d*x+b*e*c
            fd,fe = a*(c*c+x*x-m.u**2),b*c*(x+m.t)
            B = mp.matrix([[2*a*fd,b*fe,2*a*fc,b*ft],[b*fe,2*a*fd,2*a*ft,b*fc],
                           [2*a*fc,2*a*ft,0,0],[b*ft,b*fc,0,0]])
            R = J.H*J
            L = R-mp.diag(contact)*(m.m.f/m.m.M)**2
            def trace(H):
                return sum(w*w*(mp.log(w/Q**2)-mp.mpf("1.5")) for w in mp.eighe(H,eigvals_only=True))
            # B above uses F, so the holomorphic second derivative is B*.
            return (trace(mp.matrix([[L[i,j] if i<4 and j<4 else
                       mp.conj(L[i-4,j-4]) if i>=4 and j>=4 else
                       mp.conj(B[i-4,j]) if i>=4 else B[i,j-4] for j in range(8)]
                       for i in range(8)]))-2*trace(R))/(64*mp.pi**2)
        for axis in (1,mp.j):
            fields = [Jet(x,{i:axis}) for i,x in enumerate(z)]+[Jet(0),Jet(0)]
            test = correction(m,fields,contact,Q)
            h = test.blocks(4)[1]
            eps = mp.mpf("1e-7")
            second = (direct(axis*eps)+direct(-axis*eps)-2*direct(0))/eps**2
            assert abs(mp.fdot(v,h*v)/second-1)<mp.mpf("1e-17")
