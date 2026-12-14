import numpy as np
import pytest

from susy_v151_messenger_escape_audit import inputs
from v152_hot_messengers import Bath
from v153_plasma import Response
from v153_kinetics import decays, equilibrium, evolve, mb_slope, spectrum
from v153_scalar_pairs import PairTable


@pytest.fixture(scope="module")
def model():
    data,_ = inputs()
    m = Bath(data)
    return Response(m,data),PairTable(m)


def test_detailed_balance_and_number_conservation(model):
    m = model[0].m
    for x,t in [(.1,.85),(1.,.2),(55.,.75),(199.,.08)]:
        mass,_,p = spectrum(m,x)
        eq,d = equilibrium(mass,t)
        def rhs(y):
            return decays(m,mass,p,eq,d,y,t)
        assert max(abs(rhs(eq)))<1.e-16
        assert max(abs(rhs(.31*eq)))<1.e-16
        dy = rhs(np.arange(6)*.1)
        assert abs(sum(dy))<1.e-16
        assert sum(abs(dy))>0


def test_equilibrium_pressure_derivative(model):
    m = model[0].m
    t,c = .75,.12
    def value(x):
        eq,_ = equilibrium(spectrum(m,x)[0],t)
        return m.baseline(x)+t**4*(c*np.log1p(-x/m.zero)-sum(eq))
    eps = 2.e-5
    for x in (.01,1.,15.,100.):
        assert abs((value(x+eps)-value(x-eps))/(2*eps)-mb_slope(m,x,t,c))<1.e-10


@pytest.mark.parametrize("order",["hard","screened"])
def test_two_stiff_solvers(model,order):
    kwargs = dict(order=order,start=.85,x0=.1,end=.08)
    a = evolve(*model,**kwargs)
    b = evolve(*model,**kwargs,method="BDF",tol=2.e-6)
    assert a["outcome"]==b["outcome"]
    for k in ("x","t","total"):
        assert a["final"][k]==pytest.approx(b["final"][k],rel=5.e-5)
    assert a["peak_x"]==pytest.approx(b["peak_x"],rel=.001)
    assert all(min(s["yields"])>=0 for s in a["samples"])


def test_domain_rejection(model):
    for opts in (dict(start=.9),dict(fraction=-1),dict(order="unknown"),
                 dict(mode="equilibrium",fraction=.5)):
        with pytest.raises(ValueError):
            evolve(*model,**opts)
