from itertools import combinations
import json

import pytest
import sympy as sp

import v143_bulk_redesign as bulk
import susy_v143_two_hidden_sector_stabilization_audit as audit


def inputs():
    def load(name):
        return json.loads((audit.ROOT/name).read_text(encoding="utf-8"))
    return (load("SUSY_V134_UNTWISTED_GAUGE_HEXAGONAL_VACUUM_AUDIT.json")["bulk_local_index"],
            load("SUSY_V138_HEXAGONAL_SINGLET_REDESIGN_AUDIT.json")["wall_sector"]["per_site_representations"])


def test_independent_cartan_trace_on_mixed_backgrounds():
    spectrum = bulk.redesign_counts(inputs()[0])
    for planes,triple,x,gravity in [
            ([1,2,3,4,5,6,7],[3,-2,-1],2,-11),
            ([0]*7,[1,-1,0],0,6),
            ([-1,0,1,0,2,0,1],[0,0,0],-3,4),
            ([2]*7,[1,1,-2],1,0)]:
        vector = planes+[-i for i in planes]
        adj = [x+y for x,y in combinations(vector,2)]
        octet = [a-b for i,a in enumerate(triple) for j,b in enumerate(triple) if i!=j]+[0,0]
        hypers = [w+q*x for w in vector for q in bulk.SO_VECTORS]
        hypers += [w+q*x for w in triple for q in bulk.TRIPLETS]
        for q,n in enumerate(spectrum["singlets_at_0_2_4_6_8"]):
            hypers += [2*q*x]*n
        gauge = adj+octet+[0]
        assert [len(hypers),len(gauge),1] == spectrum["H_V_T"]
        def polynomial(ws):
            return sum(sp.Rational(w**4-gravity*w*w,24) for w in ws)
        one_loop = gravity**2+polynomial(hypers)-polynomial(gauge)
        probed = {bulk.lam:gravity,bulk.ell:sp.Rational(sum(i*i for i in planes)-4*x*x,2),
                  bulk.h:2*x,bulk.u:sp.Rational(sum(i*i for i in triple),2)}
        assert one_loop == sp.prod(y.subs(probed) for y in bulk.sources())


def test_anomaly_detects_wrong_charge_embedding(monkeypatch):
    spectrum = bulk.redesign_counts(inputs()[0])
    assert bulk.continuous(spectrum)["lattice_gram"] == [[-4,0],[0,4]]
    # Same squared charges, broken SU(3)^3 U(1) cancellation.
    monkeypatch.setattr(bulk,"TRIPLETS",tuple(abs(q) for q in bulk.TRIPLETS))
    with pytest.raises(ValueError):
        bulk.continuous(spectrum)


def test_mixed_site_and_smooth_differences():
    baseline,packet = inputs()
    spec = bulk.redesign_counts(baseline)
    proof = bulk.finite_and_sites(spec,baseline,packet)
    assert proof["sum_at_three_sites"] == ["0"]*3
    expected = bulk.s*(-4*bulk.ell-165*bulk.h**2-10*bulk.u
                       +sp.Rational(61,12)*bulk.lam+sp.Rational(443,6)*bulk.s**2)
    assert proof["fixed_bulk_per_site"] == str(sp.expand(expected))
    assert proof["fixed_wall_per_site"] == str(sp.expand(-expected))
    assert spec["remaining_unswitched_neutrals"] == 14
    # Varying the new triplet flux on the horizontal probe must still
    # give a multiple of three in the cleared anomaly difference.
    assert "- 120*a*u" in proof["twice_horizontal_difference"]
