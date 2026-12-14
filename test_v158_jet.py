import mpmath as mp

from v158_jet import Jet


def test_real_paths_and_mixed_partials():
    with mp.workdps(62):
        def scalar(x,y):
            z = 2+x+mp.j*y
            return mp.log(1+abs(z)**2)/mp.sqrt(3+x*y)
        a,b = mp.mpf(".4"),mp.mpf("-.25")
        x,y = Jet(a,{0:1}),Jet(b,{1:1})
        value = (1+(2+x+mp.j*y).square()).log()/(3+x*y).sqrt()
        g,h = value.blocks(2)
        for found,k in [(g[0],(1,0)),(g[1],(0,1)),(h[0,1],(1,1)),(h[1,1],(0,2)),(h[0,0],(2,0))]:
            assert abs(found-mp.diff(scalar,(a,b),k))<mp.mpf("1e-50")
