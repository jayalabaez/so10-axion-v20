from math import sqrt

import numpy as np
import pytest

import v156_inflation as inf


def test_end_and_attractor():
    m = inf.Shelf(.334715,.00593836)
    phi,w,end,h,_,_,_ = m.pivot(32.5686)
    assert 1.8<phi<1.9 and .34<w<.36
    assert .80<end/inf.V<.82 and abs(h/inf.H0-1)<1.e-8
    assert abs(m.shape(1.)[0])<1.e-15
    assert sqrt(2*inf.V0)*abs(m.shape(1.)[1])/inf.V==pytest.approx(inf.MASS)
    # Independent Hamilton-Jacobi test along the numerical background.
    *_,table,n = m.pivot(32.5686)
    z = np.arcsinh(phi)
    def values(u):
        x,speed = np.sinh(u),np.exp(table.sol(u)[1])
        return x,speed,inf.MPL**2*m.shape(x/inf.V)[1]*(-2)/(inf.V*m.shape(x/inf.V)[0])
    x,speed,grad = values(z)
    eps = 1.e-4
    diff = (values(z+eps)[1]-values(z-eps)[1])/(2*eps*np.cosh(z))
    assert diff*speed==pytest.approx(3*(grad-speed),abs=1.e-8)


def test_mode_refinement_and_normalization():
    m = inf.Shelf(.33471496398,.00593836116)
    a = m.spectrum(32.5685968)
    b = m.spectrum(32.5685968,depth=6.,stop=8.,start=-11.)
    assert abs(a["As"]/inf.AS-1)<1.e-5
    assert abs(a["As"]/b["As"]-1)<1.e-5
    assert abs(b["ns"]-inf.NS)<1.e-5
    assert -.009<b["running"]<-.007
    sr = (inf.H0/(2*np.pi*a["velocity_GeV"]))**2
    assert abs(sr/a["As"]-1)<.05
