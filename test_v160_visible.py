import mpmath as mp

from v160_visible import compare


def test_positive_difference_without_mixing():
    with mp.workdps(92):
        L = mp.diag([4,5,7])
        even,odd = mp.eye(3),mp.matrix(3)
        odd[0,2] = mp.j/10
        odd[2,1] = -mp.mpf(".2")
        q = compare(L,(even,odd),2,0)
        exact = 4*((4+4)*mp.mpf(".01")+(7+4)*mp.mpf(".04"))
        assert abs(q["st4_difference_GeV4"]-exact)<mp.mpf("1e-70")
        assert abs(compare(mp.matrix(3),(even,odd),0,0)["thresholds_GeV4"][1])<mp.mpf("1e-65")
