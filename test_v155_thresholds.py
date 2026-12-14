from math import exp, pi, sqrt

import numpy as np
from scipy.integrate import quad

from susy_v154_higgs_portal_audit import inputs
from v155_thresholds import Bath, Spectrum, ideal


def test_particle_count_and_thermodynamics():
    spec = Spectrum(inputs()[1])
    assert sum(spec.dof[~spec.fermion])==94
    assert sum(spec.dof[spec.fermion])==32
    bath = Bath(spec)
    t = np.geomspace(80,1.e5,50)
    r,s,d = bath.eos(t)
    assert np.all(np.diff(r)>0) and np.all(np.diff(s)>0)
    assert 228.5<r[-1]*30/pi**2<228.75 and d.min()>.9999
    np.testing.assert_allclose(bath.inverse(4*np.log(t)+np.log(r)),np.log(t),atol=1.e-7)
    np.testing.assert_allclose(3*s*d,4*r+bath.density(np.log(t),1),rtol=4.e-5)


def test_quantum_integrals():
    for z in (.4,1.,5.,20.):
        for fermion in (True,False):
            def integral(k):
                def term(p):
                    e = sqrt(p*p+z*z)
                    return p*p*(p*p/(3*e),e,z/e)[k]/(exp(e)+(1 if fermion else -1))
                return quad(term,0,80,epsabs=1.e-16)[0]/(2*pi**2)
            ref = [integral(k) for k in range(3)]
            np.testing.assert_allclose(ideal(np.array(z),fermion,80),ref,rtol=1.e-9)


def test_fixed_bath_mb_limit_reproduces_v154():
    import json
    from scipy.integrate import simpson
    from susy_v154_higgs_portal_audit import OUT_JSON
    from v154_relic_transfer import ENTROPY, RAD
    from v155_thresholds import thermal
    parent = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    spec = Spectrum(inputs()[1])
    for row in parent["goldstino"]["decay_controls"][:2]:
        t = np.geomspace(10.,row["T_R_GeV"],700)
        d = thermal(spec,t,1)[2][:,:2]
        calc = simpson(d/(ENTROPY*RAD*t[:,None]),x=np.log(t),axis=0)
        np.testing.assert_allclose(calc,[row["gauginos"],row["sfermions"]],rtol=1.e-6,atol=0.)
