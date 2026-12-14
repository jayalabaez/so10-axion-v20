import mpmath as mp
import pytest

import susy_v161_flavor_rotation_audit as audit
from v161_orbit import Rotation,setup,project,matrix_exp
from v161_symmetry import invariant,matching


@pytest.fixture
def p():
    with mp.workdps(108):
        yield setup(*audit.inputs()[1:])


def test_joint_basis_change_preserves_invariant(p):
    r = Rotation(p,1)
    G = matrix_exp(r.J,r.theta)
    P = project()
    assert invariant(p["endpoint"],P)>mp.mpf("1e-42")
    assert invariant(p["endpoint"],G*P*G.H)<mp.mpf("1e-160")
    assert invariant(r.initial,P)<mp.mpf("1e-160")


def test_metric_response(p):
    parent = audit.inputs()[0]
    data = matching(p,parent["pairing"]["background"])
    assert 1260<data[0]["chi"]<data[1]["chi"]<1267
    assert 1.e14<data[1]["scale_GeV"]<data[0]["scale_GeV"]<1.5e14
