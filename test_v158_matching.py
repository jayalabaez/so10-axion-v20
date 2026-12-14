import v158_matching as matching
from v158_spectrum import DEFAULT


def test_lift_and_operator_counterexamples():
    r = matching.selection()
    assert not any(r["integer_traces"].values())
    assert r["spurion_normal_squared"]==2
    for word in ("Y X C","Y P C","A Ee Lt Hd","P A A","X A A"):
        assert r["allowed"][word]==[0,2,0]
    assert r["blocked"]["B"]==[1,2,0]
    assert r["blocked"]["B C eta"]==[0,2,4]
    assert DEFAULT[0]>DEFAULT[1]
