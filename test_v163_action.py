import numpy as np
import pytest

from v163_action import audit,principal


def test_symbolic_current_and_two_scalar_matrices():
    assert all(all(t.values()) for t in audit().values())


def test_direct_diagonalization_including_matter():
    from scipy.linalg import eigvalsh
    z,l,Y,b,g,T,c2 = .7,.25,.08,2.45,1.52,3.,1/3
    q = principal(z,l,Y,b,g,T)
    assert q["healthy"]
    t = 1/(1-z/2)
    cross = -(Y+l*z)*t
    K = np.array([[6+(-6+3*z+l*z*Y+b+Y*Y+T/c2)*t*t,cross,-t*T/c2],
                  [cross,1,0],[-t*T/c2,0,T/c2]])
    F = np.array([[2*((1+g)*t+.5*z*(g+l*Y)*t*t-1),cross,-t*T],
                  [cross,1,0],[-t*T,0,T]])
    assert np.min(np.linalg.eigvalsh(K))>0
    assert eigvalsh(F,K)==pytest.approx(sorted((1,c2,q["speed_squared"])))


def test_stability_is_a_two_mode_condition():
    # A positive coefficient before solving for the second field need not suffice.
    q = principal(1.,1.,0.,3.,0.,0.)
    assert q["kinetic"]>0 and q["gradient"]<0
    assert not q["healthy"]
