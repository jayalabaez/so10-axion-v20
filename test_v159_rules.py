from v159_rules import ledger


def test_holomorphic_sources_and_t_number():
    table = ledger()
    assert table["current"]==[0,0,0,0]
    assert table["blocked"]["D T T"]==[0,2,0,2]
    assert table["blocked"]["E C eta"]==[0,2,0,-1]
    assert table["blocked"]["X C C"]==[0,2,4,0]
    for word in ("zeta X C C","zeta zeta D","zeta eta B C"):
        assert table["allowed"][word]==[0,2,0,0]
