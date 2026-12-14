import mpmath as mp
from test_v149_corrected_vacuum import example
from v149_matching import contact_control
from v149_hexagonal_sum import check_integral


def test_nonlocal_piece_has_input_and_matching_sensitivity():
    inp = example()
    result = check_integral(inp)
    assert 0<result["above_first_KK_fraction"]<.001
    assert .06<result["above_wall_fraction"]<.07
    assert .55<result["gauge_interpolation_ratio"]<.6
    assert result["split_tail_relative_bound"]<1.e-11
    control = contact_control(inp)
    assert not control["included_in_benchmark"]
    assert control["energy_per_unit_coefficient_GeV4"]>1.e33
    with mp.workdps(40):
        # A local soft insertion on each normalized invariant orbit is
        # three times the constant-mode insertion, canceling the quotient 1/3.
        side = control["reference_side_inverse_GeV"]
        quotient = mp.sqrt(3)*6*mp.zeta(2)*mp.dirichlet(2,[0,1,-1])/(48*mp.pi**3*side**2)
        assert abs(control["derivative_per_real_scalar_GeV2"]/(3*quotient)-1)<1.e-9
