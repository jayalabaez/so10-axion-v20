import sympy as sp

import v138_hexagonal_wall as wall


def test_wall_moments_from_individual_weights():
    roots = sp.symbols("x0:5")
    weights = [wall.s+x for x in [0,*roots,*[-r for r in roots]]]
    weights += [r*wall.s for r in wall.HIGGS_FERMIONS]
    for r,q,n in wall.SINGLET_ROWS:
        weights += [r*wall.s+charge*wall.h for charge in {q,-q} for _ in range(n)]
    assert len(weights) == 37
    assert sp.expand(sum(weights)) == 61*wall.s
    # The wall fermions must have the opposite cubic moment to the bulk.
    target = -443*wall.s**3+6*wall.s*(sum(x*x for x in roots)+172*wall.h**2)
    assert sp.expand(sum(w**3 for w in weights)-target) == 0


def test_mass_powers_and_finite_characters():
    data = wall.mass_checks()
    assert data["massive_spectator_components_per_site"] == 34
    assert data["extra_rigid_flat_chiral_directions_on_three_sites"] == 3
    for row in data["bilinears_last_row_is_11"]:
        r,q = row["fermion_weight"],row["det_power"]
        weights = [(r+1,2*q),(r+1,-2*q)]
        weights += [(2,0)]*row["X_plus_power"]+[(-2,0)]*row["X_minus_power"]
        assert sum(w+p for w,p in weights)%3 == 2
        assert sum(p for _,p in weights) == 0
    assert wall.higgs_site()["added_dual_components"] == 48
