import json
from math import exp

import numpy as np
import pytest
from scipy.fft import rfftn

from v156_inflation import P,V,MASS
from v157_lattice import Box,remesh
from v157_simulate import inputs,trial,TRACE,window


def test_common_gaussians_and_vacuum_normalization():
    parent = inputs()
    a,b = Box(parent,16),Box(parent,24)
    y = a.initial()
    z = b.initial()
    np.testing.assert_allclose(remesh(y,24),z,atol=1.e-15,rtol=0)
    with pytest.raises(ValueError):
        a.initial(hi=.016)
    # Compare the discrete ensemble prediction with a frozen realization.
    u,v = a.fields(y)
    mask = (a.q2>0)&(a.q2<=.012**2+1.e-14)
    q = np.sqrt(a.q2[mask])
    pref = .5*(MASS/V)**2*(a.b/(2*np.pi))**3
    mult = np.broadcast_to(a.mult,a.q2.shape)[mask]
    assert np.var(u)==pytest.approx(pref*sum(mult/q),rel=.2,abs=0.)
    assert np.var(v)==pytest.approx(pref*sum(mult*q),rel=.2,abs=0.)
    assert np.max(abs(rfftn(u-u.mean())[a.q2>.012**2+1.e-14]))<1.e-13


def test_continuity_including_fluid_and_expansion():
    a = Box(inputs(),8)
    a.hard_comoving = .017
    rng = np.random.default_rng(121)
    y = np.r_[rng.uniform(.3,.98,512),rng.normal(0,.02,512),.09,.12,0.,0.]
    u,v = a.fields(y)
    dy = a.rhs(0,y)
    du,dv = a.fields(dy)
    N,R,_,_ = y[-4:]
    h,dR,loss,_ = dy[-4:]
    W,D,_ = a.model.shape(u)
    # Independent Fourier gradient derivative with the rFFT multiplicities.
    Gp = 2*P**2*exp(-2*N)*np.sum(a.mult*a.q2*(rfftn(u).conj()*rfftn(du)).real)/u.size**2
    m = a.measure(0,y)
    eprime = np.mean(2*P**2*v*dv+2*W*D*du)+Gp-2*h*m["G"]+dR-4*h*m["hard"]
    assert eprime==pytest.approx(-loss,abs=1.e-16,rel=0.)
    assert loss==pytest.approx(3*h*(m["energy"]+m["pressure"]),abs=1.e-23)
    assert window(dict(efolds=0,loss=0,energy=1,s=0,radiation=0),
                  dict(efolds=.03,loss=1-exp(-.09),s=1,radiation=0),1.)["w"]==pytest.approx(0.)


def test_nonlinear_replay_and_energy_transfer():
    parent = inputs()
    expected = json.loads(TRACE.read_text(encoding="utf-8"))["runs"]
    for name in ("coarse","proxy20"):
        row = expected[name]
        got,_ = trial(parent,extra=row["extra"],at=row["match_u"])
        assert got["drift"]<2.e-11
        assert got["leg"]["duration"]==pytest.approx(row["leg"]["duration"],rel=2.e-4)
        assert got["deficit"]==pytest.approx(row["deficit"],rel=.001,abs=0.)
    with pytest.raises(ValueError):
        trial(parent,extra=.001)
