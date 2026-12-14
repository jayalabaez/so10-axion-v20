import numpy as np

from test_v150_soft_flow import parent_fit
from v150_soft_flow import fit, top_tadpoles, PIVOT
from v150_visible_vacuum import gauge_vevs
from v150_higgs_response import matrices, spectral_loop


def test_tadpoles_and_divided_differences():
    row = fit(parent_fit(),loop=True)
    value,grad,hess = spectral_loop(row)
    _,_,_,u,d = gauge_vevs(row)
    sigma = top_tadpoles(row["x"],row["ew"]["tan_beta"],row["ew"]["mu"])
    assert np.allclose(grad[1:3],np.sqrt(2)*sigma*[u,d],atol=1e-10)

    def direct(x):
        stops,top = matrices(row,x)
        def term(mat):
            lam = np.linalg.eigvalsh(mat)
            return sum(lam**2*(np.log(lam/(PIVOT/1000)**2)-1.5))
        return 3*(term(stops)-2*term(top))/(32*np.pi**2)
    assert abs(direct(np.zeros(10))-value)<1e-10
    rng = np.random.default_rng(13)
    for direction in rng.normal(size=(8,10)):
        direction /= np.linalg.norm(direction)
        eps = .003
        def path(j):
            return direct(j*eps*direction)
        dv = (8*(path(1)-path(-1))-path(2)+path(-2))/(12*eps)
        ddv = (16*(path(1)+path(-1)-2*value)-path(2)-path(-2)+2*value)/(12*eps**2)
        assert abs(dv-direction@grad)<2e-7
        assert abs(ddv-direction@hess@direction)<1e-6
