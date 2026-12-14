import numpy as np
import pytest

from susy_v155_cold_reheating_audit import inputs
import v156_flavor as flavor


def test_selection_and_pmns():
    proof = flavor.charges()
    assert all(v==[0,2,1] for v in proof["no_eta"].values())
    assert not any(proof["traces"].values())
    _,_,data = inputs()
    r = flavor.dirac(data)
    assert r["delta_recovered_degrees"]==pytest.approx(177.)
    assert r["jarlskog"]>0
    m = np.zeros((3,3),complex)
    for case in r["entries"]:
        i,j = case["i"],case["j"]
        coef = complex(case["real"],case["imag"])
        factor = r["eta"] if "eta" in case["dressing"] else r["breaking_GeV"]/data["top_stop"]["M_GeV"]
        m[i,j] = coef*factor*r["vu_GeV"]*1.e9
        signs = {"eta":0,"S+":2,"S-":-2,"C+":1,"C-":-1}
        f = [1,-1,0]
        assert f[i]-f[j]+sum(signs[k] for k in case["dressing"].split())==0
    np.testing.assert_allclose(flavor.pmns().T@m,np.diag(r["masses_eV"]),atol=1.e-14)
    assert r["sum_eV"]<.061
