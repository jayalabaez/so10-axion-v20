from math import pi

import mpmath as mp
import numpy as np
import pytest

import v154_higgs_portal as portal
from susy_v152_thermal_selection_audit import inputs
from v152_hot_messengers import Bath


@pytest.fixture(scope="module")
def ref():
    _,data = inputs()
    return Bath(data),data["top_stop"]


def test_selection_and_projection():
    check = portal.selection()
    ops = check["terms"]
    assert check["old_overlap_rank"]==0 and check["identity_overlap_rank"]==2
    assert not ops["A Hu Hd"]["allowed"]
    assert all(ops[q]["allowed"] and ops[q]["character"]==2
               for q in ("B","P A Hu Hd","B Hu Hd","X A","A psi psi"))


def test_spurion_obstruction_including_order_two_charges():
    assert portal.source_identity()["targets"]==["lambda_B","lambda_XA"]
    for n in range(2,12):
        for w in range(n):
            for a in range(n):
                if (2*a)%n:
                    continue
                x,b,spurion = w,w-a,-a
                assert (b+spurion-w)%n==0
                assert (x+a+spurion-w)%n==0


def test_threshold_against_three_state_determinant(ref):
    # A background phi=Hu modifies the full A,B,Hd spectrum. No use of
    # the two-by-two spectral projectors in the numerical derivative.
    m,_ = ref
    x = -m.landmarks["false_r"]
    with mp.workdps(60):
        h,b = map(mp.mpf,(m.h,m.m))
        def tr(z,split):
            w = mp.matrix([[h*x,b,z],[b,0,0],[z,0,0]])
            block = w*w+mp.diag([split*h,0,0])
            return sum(r*r*(mp.log(abs(r)/4)-mp.mpf("1.5")) for r in
                       mp.eigsy(block,eigvals_only=True) if abs(r)>mp.mpf("1e-50"))
        def potential(z):
            return (tr(z,1)+tr(z,-1)-2*tr(z,0))/(64*mp.pi**2)
        eps = mp.mpf("1e-7")
        ratio = (potential(eps)-potential(0))/eps**2
        assert portal.threshold(m,1.e-7)==pytest.approx(float(ratio*m.f*1.e-14),rel=1.e-9)
    assert portal.threshold(m,1.e-7,.7)==pytest.approx(portal.threshold(m,1.e-7,9.))
    assert portal.threshold(m,1.e-7,x=0)==pytest.approx(
        m.f*1.e-14*m.m**2*((1+.15)*np.log1p(.15)+(1-.15)*np.log1p(-.15))/(32*pi**2))


def test_alternative_cancels_F_terms(ref):
    m,fit = ref
    lam = 1.e-7
    case = portal.b_channel(m,fit,lam)
    a,b,r = [case[k]/m.scale for k in ("A_imag_GeV","B_imag_GeV","H_GeV")]
    x = -m.landmarks["false_r"]
    assert max(abs(1-m.h*a*a/2),abs(m.h*x*a+m.m*b),abs(m.m*a-lam*r*r))<1.e-12
    assert case["relative_to_origin_over_f2"]<-.99
    assert portal.matching_stress(m,fit,lam)["induced_f_shift_over_f"]>1.e10
