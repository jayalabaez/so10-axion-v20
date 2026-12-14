import sympy as sp

from v160_mediators import certificate


def test_weighted_charges_and_orientation():
    r = certificate(dict(background=dict(d0=-.12,rho=.18)))
    Y,K = sp.Matrix(r["cubics"]),sp.Matrix(r["basis"])
    assert Y*K==sp.zeros(2) and K.rank()==2
    assert all(t<0 for t in r["required_weighted_k"])
    assert r["neutral_f_dangerous_row"]==[1,1,2,-1]
    assert r["gram_checked"]
