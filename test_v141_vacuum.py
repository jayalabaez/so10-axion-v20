from fractions import Fraction

import pytest
import sympy as sp

import v141_vacuum as vacuum


def test_periodic_bulk_supertrace_and_angular_null_vector():
    result = vacuum.bulk_supertrace(300,56,1,30)
    assert result["totals"] == [1440,1440,178,178]
    assert result["net_nonlocal_L_minus_four_coefficient"] == 0
    with pytest.raises(ValueError):
        vacuum.bulk_supertrace(300,56,1,22)
    angular = vacuum.charge_rank([[-1,-38,24],[2,-116,24]])
    v = sp.Matrix(angular["primitive_null_shift"])
    x,y = sp.symbols("x y")
    potential = sum(sp.cos(n*(2*y-x)+n**2) for n in range(1,5))
    assert sp.hessian(potential,(x,y))*v == sp.zeros(2,1)
    assert angular["conditional_two_charge_determinant"] == 1
    assert angular["conditional_real_jacobian"] == "-A/t"


def test_separated_kernel_nonzero_odd_and_periodic():
    for n in (6,8,12):
        cert = vacuum.separated_kernel_certificate(n)
        assert 3*Fraction(cert["imaginary_partial_over_sqrt3"])**2 > Fraction(
            cert["tail_upper_before_2_over_pi"])**2
    direct = vacuum.fourier_kernel()
    assert abs(direct+9.11958899992j) < 1e-9
    assert abs(vacuum.fourier_kernel(site=2)+direct) < 1e-9
    assert abs(vacuum.fourier_kernel(site=4)-direct) < 1e-9
    assert abs(vacuum.fourier_kernel(site=0)) < 1e-9
    with pytest.raises(ValueError):
        vacuum.separated_kernel_certificate(1)


def test_fixed_geometry_vs_relaxed_radius():
    for length in (sp.Rational(1,2),1,3):
        w,fields,point = vacuum.wall_action(length)
        assert w.subs(point) == 0
        assert all(sp.diff(w,f).subs(point) == 0 for f in fields)
        matrix = sp.hessian(w,fields).subs(point)
        assert matrix.rank() == 12
        assert (matrix.T*matrix).is_positive_definite
    assert vacuum.length_check()["F_term_null_tangent_at_unit_length"] == [1]*3+[-1]*3+[0]*6+[1]


def test_all_nine_roots_and_nonuniform_wall_parameters():
    w,fields,_ = vacuum.wall_action()
    x,y,z = fields[:3]
    # Eliminate the three unit-ratio conditions independently.
    basis = sp.groebner([x*y**2-1,y*z**2-1,z*x**2-1],x,y,z)
    assert [p.as_expr() for p in basis.polys] == [x-z**4,y-z**7,z**9-1]
    # Different nonzero coefficients, product scales and spectator masses.
    p,m,d,s = [fields[i:i+3] for i in range(0,12,3)]
    vacuum_p = [2,3,-1]
    vacuum_m = [1,-2,4]
    point = dict(zip(fields,vacuum_p+vacuum_m+[0]*6,strict=True))
    full_w = 0
    for i in range(3):
        j = (i+1)%3
        a = vacuum_p[i]*vacuum_p[j]**2*(i+2)
        full_w += d[i]*(p[i]*m[i]-vacuum_p[i]*vacuum_m[i])
        full_w += a*s[i]*p[i]-(i+2)*s[i]*p[i]**2*p[j]**2+(i+1)*p[i]*s[i]**2
    assert all(sp.diff(full_w,f).subs(point) == 0 for f in fields)
    assert sp.hessian(full_w,fields).subs(point).rank() == 12


def test_wall_lift_requires_available_messengers_and_spectators():
    packet = {"singlets_weight_det_power_copies":[[-1,0,1]],"X_plus_X_minus_Z_fermion_weights":[1,-3,1]}
    with pytest.raises(ValueError):
        vacuum.wall_certificate(packet,2)
    with pytest.raises(ValueError):
        vacuum.wall_certificate(dict(packet,singlets_weight_det_power_copies=[]),140)
