import mpmath as mp

from v147_massive_flavors import transverse as old_transverse
from v148_fixed_vacuum import response
from v158_vacuum import Model
from v158_spectrum import transverse,DEFAULT


def test_all_thirty_spectators_at_old_point():
    with mp.workdps(92):
        model = Model()
        m = model.m
        model.u = 0
        y = model.y+[mp.mpf(0)]*6
        original = model.y+[m.fixed]
        s = model.reference
        shift = response(m,original,s)["transverse_shift"]
        expected = []
        for i in range(2):
            for baryon in (False,True):
                for sign in (1,-1):
                    value = old_transverse(m,original,s,i,baryon,1,sign)+shift
                    expected.extend([value]*(2 if baryon else (i+2)**2-1))
        actual = transverse(model,y,DEFAULT)
        assert len(actual)==len(expected)==30
        assert max(abs(x/y-1) for x,y in zip(actual,expected))<mp.mpf("1e-54")
