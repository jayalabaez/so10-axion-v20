from itertools import product
from math import log,pi

import pytest
import sympy as sp

import v143_hidden_reduction as reduction
import v143_quantum_constraints as vac


def test_interior_chamber_and_counterexamples():
    for area,t in [(5,2),(2,1.125),(7,9.5),(0.2,3)]:
        actions = (2*pi*area*(t-1/t),2*pi*area*(t+1/t))
        assert vac.solve_real(*actions) == pytest.approx((area,t))
    for invalid in [(0,3),(3,3),(4,3),(-1,4)]:
        with pytest.raises(ValueError):
            vac.solve_real(*invalid)
    assert vac.benchmark()["dimensionless_area"] == pytest.approx(16/pi)


def test_independent_threshold_and_target_variations():
    example = vac.benchmark()
    ranges = vac.sensitivity(example)
    samples = [vac.solve_real(48+log(c2/v2**4),80+log(c3/v3**6))
               for v2,v3,c2,c3 in product((0.5,2),repeat=4)]
    for col,key in enumerate(("area_range","t_range")):
        values = [x[col] for x in samples]
        assert ranges[key] == pytest.approx([min(values),max(values)])
    with pytest.raises(ValueError):
        vac.sensitivity(example,20)


def test_dependent_angles_fail_and_all_periods_are_accounted_for():
    cert = vac.charge_certificate()
    q = vac.angle_matrix()
    assert cert["old_null_shift_pairings"] == [0,-4]
    reps = cert["angle_representatives_at_positive_prefactors"]
    assert len(reps) == abs(q.det()) == 4
    for pair in reps:
        assert all(z.is_integer for z in q*sp.Matrix([sp.Rational(x) for x in pair]))
    for check in (vac.constraint_check,vac.angle_solutions):
        with pytest.raises(ValueError):
            check(sp.Matrix([[-1,2],[-2,4]]))


def test_eliminate_composites_non_linearly():
    # Solve for v12 and m0 explicitly and differentiate the resulting
    # nonlinear chart independently of the linear constraint construction.
    polys,coords,point = vac.composite_polynomials()
    z1,z2 = sp.symbols("z1 z2")
    solved = {}
    for i,pivot in enumerate((coords[0],coords[6])):
        rhs = sp.exp(-z1+(2 if i==0 else -2)*z2)
        solved[pivot] = (rhs-polys[i].subs(pivot,0))/sp.diff(polys[i],pivot)
        assert sp.simplify(polys[i].subs(solved)-rhs) == 0
    tangent = [x for x in coords if x not in solved]+[z1,z2]
    j = sp.Matrix(coords).subs(solved).jacobian(tangent).subs(point).subs({z1:0,z2:0})
    assert j.rank() == 17 and abs(j.det()) == 4
    assert (j.T*j).is_positive_definite
    flat_test = vac.constraint_check()
    assert flat_test["normalized_holomorphic_determinant"] == -16
    assert flat_test["diagnostic_relaxed_determinant"] == "8/3"


def test_wall_fluctuations_and_singular_control():
    thresholds = reduction.threshold_charges()
    proof = vac.combined_wall_check(thresholds)
    assert proof["rank"] == 46
    assert proof["normalized_holomorphic_determinant"] == -1296
    thresholds["mass_powers_Xminus_Xplus"][0][0] -= 1
    with pytest.raises(ValueError):
        vac.combined_wall_check(thresholds)
