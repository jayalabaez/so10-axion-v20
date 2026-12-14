import json
import mpmath as mp

from susy_v148_vacuum_energy_protection_audit import OUT_JSON
from test_v147_massive_flavors import raw_energy
from v146_supergravity import N, X
from v147_massive_flavors import quadratic
from v148_fixed_vacuum import longitudinal, response
from v149_corrected_vacuum import Corrected, evaluate, solve, spectrum
from v149_hexagonal_sum import winding


def example():
    return json.loads(OUT_JSON.read_text(encoding="utf8"))["refitted_inputs"]


def test_coupled_corrected_masses_and_X_N_mixing():
    with mp.workdps(89):
        m,y,s,d,w,b = solve(Corrected(example()),dual=True,digits=52)
        assert abs(m.physical(y,w))<mp.mpf("1e-61")
        assert abs(s["winding"])>mp.mpf(".1")
        for sign,unit in ((1,1),(-1,mp.j)):
            cp = response(m,y,evaluate(m,y,sign),sign)
            vals,basis = mp.eigsy(longitudinal(m,y,cp))
            for p in (0,4,16):
                change = list(m.frame(y)*basis[:,p])+[0]
                def path(t):
                    z = [a+t*unit*v for a,v in zip(y,change,strict=True)]
                    return m.physical(z,w)
                exact = mp.diff(path,0,2)*(m.f/m.planck)**2/2
                assert mp.almosteq(exact,vals[p],rel_eps=mp.mpf("1e-39"))
            def mixed(u,v):
                z = y.copy()
                z[X] += u*unit
                z[N[0]] += v*unit
                return m.physical(z,w)
            assert mp.almosteq(mp.diff(mixed,(0,0),(1,1)),cp["hessian"][X,N[0]],
                               rel_eps=mp.mpf("1e-44"))


def test_corrected_transverse_mass_directly():
    with mp.workdps(85):
        m,y,s,d,w,_ = solve(Corrected(example(),wall="-.2"))
        blocks = spectrum(m,y,s,d)
        z = 1+quadratic(m,y,1,True,1)[2]
        for unit,label in ((1,"real"),(mp.j,"imag")):
            def path(t):
                logs,k = m.logs(y,mp.sqrt(z)*unit*t)
                a,u = m.parts(y,logs)
                return raw_energy(m,y,t*unit,1,True,1)+(w+a*winding(u))*mp.exp(k)
            value = mp.diff(path,0,2)*s["logs"][0]*(m.f/m.planck)**2/(2*z)
            assert mp.almosteq(value,blocks["baryon3_"+label][1][0],rel_eps=mp.mpf("1e-38"))
