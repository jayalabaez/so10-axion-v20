import json
import numpy as np

from susy_v149_kk_and_flux_relaxation_audit import OUT_JSON
from v150_soft_flow import (ACTIVE, COUNTS, S_VECTOR, fit, integrate, mediate, rhs,
                            threshold, gauge, initial, beta)


def parent_fit():
    return json.loads(OUT_JSON.read_text(encoding="utf8"))["refitted_inputs"]["fit"]


def test_identical_running_content_different_soft_boundary():
    high = integrate(beta,initial(10),15)
    old,new = mediate(high,COUNTS),mediate(high,ACTIVE)
    assert np.max(abs(old[:6]-new[:6]))==0
    assert np.all(old[6:9]>new[6:9])
    assert np.all(old[9:13]==new[9:13])
    assert np.all(new[18:]==0)
    assert abs(new[6:18]@S_VECTOR)<1e-10
    assert abs(rhs(new,ACTIVE)[6:18]@S_VECTOR)<1e-10
    n0,_,d0 = gauge.messenger_data(COUNTS)
    n1,_,d1 = gauge.messenger_data(ACTIVE)
    assert list(n0-n1)==[0,0,3]
    assert (d0,d1)==(53,45)


def test_joint_matching_and_thresholds():
    for loop in (False,True):
        row = fit(parent_fit(),loop=loop)
        x,ew = row["x"],row["ew"]
        for scale in np.linspace(-row["span"],0,15):
            assert abs(row["run"](scale)[6:18]@S_VECTOR)<1e-7
        assert max(abs(x[:3]-initial(ew["tan_beta"])[:3]-threshold(x,ew)))<1.e-7
        assert max(abs(row["err"]))<1.e-7
        assert 6<row["ratio"]<30
        assert 10<ew["tan_beta"]<12 and -5<ew["mu"]<-4
        assert abs(ew["generated_b"]-ew["b"])<1.e-8
        assert np.allclose(row["up"][:3]+gauge.LOG_C[:3]
                           -(gauge.DIFFERENCE+gauge.messenger_data(COUNTS)[0])*np.log(row["ratio"]),48)
