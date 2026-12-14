import json

import mpmath as mp
import numpy as np
import pytest

from susy_v150_visible_and_hidden_stability_audit import OUT_JSON
from v145_wall_breaking import cw
from v149_hexagonal_sum import winding
from v151_messenger_escape import Escape


def model():
    return Escape(json.loads(OUT_JSON.read_text(encoding="utf-8")))


def test_origin_matching_and_euclidean_determinant():
    with mp.workdps(62):
        e = model()
        for r in map(mp.mpf,("0.1","175","850","2300")):
            direct = (1+cw(-r,0,e.b,e.n,e.h,e.m,e.k)
                      -e.alpha*winding((e.b-e.k*r)*e.length))
            assert mp.almosteq(e.origin(r),direct,abs_eps=mp.mpf("1e-43"))
        r = mp.mpf(5)
        def integrand(t):
            base = t+e.m**2
            a = (e.h/base)**2
            b = e.h**2*r*r*t/base**2
            return t*mp.log1p(a*b*(2+b)/((1+b)**2*(1-a)))
        determinant = mp.quad(integrand,[0,4,mp.inf])/(32*mp.pi**2)
        assert mp.almosteq(determinant,e.or_energy(r)-e.or_energy(0))
        with pytest.raises(ValueError):
            e.gauge_energy(mp.sqrt(e.k))


def test_messenger_minimum_and_phase_projection():
    with mp.workdps(60):
        e = model()
        rng = np.random.default_rng(151)
        for r in [0,173,839,e.zero-1,e.zero]:
            for frozen in (False,True):
                q = e.minimize_pair(r,frozen)
                fields = [1j*q/mp.sqrt(2)]+[0]*(e.n-1)
                assert mp.almosteq(e.general(-r,0,0,fields,frozen),e.valley(r,q,frozen))
                assert abs(mp.diff(lambda t:e.valley(r,t,frozen),q))<mp.mpf("1e-45")
                assert mp.diff(lambda t:e.valley(r,t,frozen),q,2)>0
            for _ in range(10):
                fields = list(.3*(rng.normal(size=e.n)+1j*rng.normal(size=e.n)))
                x = r*mp.exp(1j*rng.uniform(-3,3))
                projected = min(mp.sqrt(2*sum(abs(z)**2 for z in fields)),2/mp.sqrt(e.k))
                assert e.general(x,1+1j,2,fields)>=e.valley(r,projected)
        assert e.valley(e.zero,2/mp.sqrt(e.k),True)<0


def test_cutoff_is_c1_and_tree_mass_is_not_regulated():
    with mp.workdps(60):
        e = model()
        eps = mp.mpf("1e-15")
        for p in (e.guard,2*e.b):
            assert mp.almosteq(e.effective_mass(p),p)
            for sign in (1,-1):
                assert abs((e.effective_mass(p+sign*eps)-p)/(sign*eps)-1)<eps
        assert e.effective_mass(0)>mp.sqrt(e.k)
        assert mp.diff(lambda t:e.valley(e.zero,t),0,2)<0
        assert e.minimize_pair(e.valid)==0
