from fractions import Fraction
from itertools import product

import mpmath as mp
import pytest
import sympy as sp

import v140_tensor_spectrum as spectrum


def test_projection_by_rotation_and_divisor_count():
    rotation = sp.Matrix([[0,-1],[1,-1]])
    metric = sp.Matrix([[2,-1],[-1,2]])
    assert rotation.T*metric*rotation == metric
    assert rotation**3 == sp.eye(2)
    for m,n in product(range(-3,4),repeat=2):
        assert rotation.inv().T*sp.Matrix([m,n]) == sp.Matrix(spectrum.momentum_rotate(m,n))
    shells = spectrum.hex_shells(75)
    for q in range(1,76):
        expected = 2*sum({0:0,1:1,2:-1}[d%3] for d in sp.divisors(q))
        assert shells.get(q,0) == expected
    assert spectrum.hex_shells(0) == {}
    with pytest.raises(ValueError):
        spectrum.hex_shells(-1)


def test_transverse_and_gauge_traces():
    result = spectrum.oscillator_certificate()
    assert result["little_group_two_form_traces"] == [6,0,0]
    assert result["ranks_0_1_2_zero_internal_momentum"] == [1,4,7]
    assert result["physical_modes_zero_and_per_nonzero_orbit"] == [2,6]
    assert result["shells"][0] == {"norm":1,"orbits":2,"physical_oscillators":12}


def test_winding_energy_against_eisenstein_series():
    with mp.workdps(35):
        result = spectrum.casimir_certificate()
        l_function = (mp.zeta(3,mp.mpf(1)/3)-mp.zeta(3,mp.mpf(2)/3))/27
        comparison = -6*mp.sqrt(3)*mp.zeta(3)*l_function/mp.pi**3
        assert abs(comparison+8*mp.zeta(3)/27) < mp.mpf("1e-30")
        assert abs(mp.mpf(result["direct_sum"])-comparison) < mp.mpf(result["absolute_tail_less_than"])


def test_projected_oscillators_with_independent_norm_cutoff():
    with mp.workdps(35):
        value,error = spectrum.thermal_log_oscillators(8)
        refined,refined_error = spectrum.thermal_log_oscillators(11)
        assert 0 < refined-value < error
        assert refined_error < error
        # Explicit C3 orbit projection. Norm <= 24 and |p_i| <= 4 lie
        # entirely inside the max-norm 8 box used by the cover trace.
        projected = mp.mpf(0)
        for q,count in {0:2,**{k:6*v for k,v in spectrum.hex_shells(24).items()}}.items():
            for p in product(range(-4,5),repeat=3):
                squared = sum(i*i for i in p)+Fraction(4*q,3)
                if squared:
                    omega = 2*mp.pi*mp.sqrt(mp.mpf(squared.numerator)/squared.denominator)
                    projected -= count*mp.log1p(-mp.exp(-omega))
        assert 0 < value-projected < mp.mpf("1e-9")
