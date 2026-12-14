import numpy as np
import pytest

from v159_heat import transition


def test_curvature_from_unreduced_potential():
    v = dict(lam=.3,kappa=.4,u_GeV=10000,M_GeV=5.e15,f_GeV2=1.e18,
             eta=3.e-13,central=dict(contact=[-.75,-1,-1,-1]))
    result = transition(dict(vacuum=v))
    a,k = v["lam"],v["kappa"]
    b = v["eta"]*v["M_GeV"]
    m = (v["f_GeV2"]/v["M_GeV"])**2
    for row in result["points"]:
        theta,t = row["temperature_GeV"],row["old_T_GeV"]
        def energy(c,x):
            R = a*a*(c*c+x*x-1.e8)**2+k*k*c*c*(x+b)**2+m*(.75*c*c+x*x)
            M = np.array([[2*a*c,2*a*x],[k*(x+b),k*c]])
            return R+theta**2*np.sum(M*M)/4
        # The combination is exact for quartics.
        def curvature(t):
            dx = 100.
            return (16*energy(dx,t)-energy(2*dx,t)-15*energy(0.,t))/(12*dx**2)
        assert curvature(t)==pytest.approx(row["old_mass2_GeV2"],rel=1.e-9)
        assert abs(energy(1,t+1)-energy(1,t-1))<1.e6
    assert result["minimum_mass2_GeV2"]>2.e6
    assert result["critical_GeV"]==pytest.approx(11766.9681)
