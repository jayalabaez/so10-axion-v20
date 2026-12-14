from collections import Counter
from itertools import product
import json

import v141_fibre_trial as fibre
import susy_v141_dynamical_string_and_vacuum_audit as audit


def test_explicit_free_fibre_and_modular_control():
    v132 = audit.common.load_bound(audit.ROOT/"SUSY_V132_BULK_SIGN_AND_FIBRE_VIABILITY_AUDIT.json",
                                   audit.FIBRE_CORE)
    sources = json.loads(audit.previous.previous.OUT_JSON.read_text(encoding="utf-8"))
    data = fibre.fibre_trial(v132["bulk_and_fibre"],sources["branched_descent"]["coarse_sources"])
    assert data["relative_lens_turns"] == ["0","1/3","1/3"]
    assert data["central_charges"] == [24,12]
    assert data["periodic_invariant_left_right"] == [4,2]
    assert data["independent_internal_orbifold_T_cubed_turns"] == "1/3"
    assert data["residual"] == "-3*tau**2"


def test_brute_force_even_lifts_and_projection():
    q = [3,3,3,2,2,1,1,0,0,0]
    counts = Counter()
    for signs in product((-1,0,1),repeat=10):
        if sum(a*b for a,b in zip(q,signs,strict=True)):
            continue
        lifted = list(signs)
        if sum(signs)%2:
            lifted[-1] += 3
        norm = sum(x*x for x in lifted)
        if (norm-2-8)%6 == 0:
            survivors = sum(x%3 != 0 for x in lifted)
            assert (survivors-2-8)%3 == 0
            assert (norm-2)%6 != 0
            counts[str(survivors)] += 1
    assert fibre.shift_census(q) == counts == {"1":6,"4":328,"7":1148}
