import json
from fractions import Fraction
from itertools import product

import mpmath as mp
import pytest

import v140_tensor_flux as flux
from susy_v139_branched_tensor_response_audit import OUT_JSON


def test_harmonic_measure_and_asymmetric_poisson_exchange():
    assert flux.measure_certificate()["measure_squared"] == "K**4*g2/beta**4"
    with mp.workdps(45):
        lengths = tuple(map(mp.mpf,("0.8","1.1","1.4")))
        area,beta,k = map(mp.mpf,("0.53","1.23","0.31"))
        g2,g3 = flux.spatial_grams(lengths,area)
        assert all(mp.almosteq(a*b,1) for a,b in zip(g2,g3,strict=True))
        canonical,error = flux.flux_log_trace(lengths,area,k,beta,24)
        winding,second_error = flux.flux_log_trace(lengths,area,k,beta,24,winding=True)
        dual,_ = flux.flux_log_trace(lengths,area,1/k,beta,24)
        assert abs(canonical-winding) < error+second_error+mp.mpf("1e-40")
        assert abs(dual-canonical) < mp.mpf("1e-40")
        assert error+second_error < mp.mpf("1e-35")
    with pytest.raises(ValueError):
        flux.spatial_grams((1,0,1),1)
    with pytest.raises(ValueError):
        flux.theta_sum(0,8)


def test_half_characteristic_zero_and_harmonic_exchange():
    with mp.workdps(45):
        half = mp.mpf("0.5")
        assert abs(flux.source_section(half,half,half)) < mp.mpf("1e-40")
        u,v,k = mp.mpf(1)/5,mp.mpf(1)/3,mp.mpf(2)/5
        lhs = flux.source_section(u,v,k)
        rhs = mp.exp(2*mp.pi*mp.j*u*v)*flux.source_section(v,-u,1/k)/mp.sqrt(k)
        assert abs(lhs-rhs) < mp.mpf("1e-40")
        assert flux.response_certificate()["inverse_holonomy_turns"] == ["2/3","1/5"]


def test_exact_source_gaussian_against_quadrature():
    flux.gaussian_source_certificate()
    with mp.workdps(35):
        k,e,w,v = map(mp.mpf,("0.4","0.2","0.3","0.7"))
        def integrand(x):
            return mp.exp(-mp.pi*k*((x+e)**2+w*w)-2*mp.pi*mp.j*x*v)
        value = mp.quad(integrand,[-mp.inf,0,mp.inf])*mp.sqrt(k)
        expected = mp.exp(-mp.pi*(k*w*w+v*v/k)+2*mp.pi*mp.j*e*v)
        assert abs(value-expected) < mp.mpf("1e-28")


def test_torsion_character_sum_and_clock_algebra():
    for j,w in product(range(3),repeat=2):
        row = flux.gauss_sector(j,w)
        assert row["electric_projector"] == int(j == w)
        assert row["passes_charge_constraints"] == (j == w)
    control = flux.torsion_heisenberg()
    assert control["states"] == control["distinct_clocks"] == 9


def test_bulk_probe_periods_by_exhaustion():
    sources = json.loads(OUT_JSON.read_text(encoding="utf-8"))["branched_descent"]["coarse_sources"]
    result = flux.compact_scalar_certificate(sources)
    assert result["absolute_minors"] == [192,72,1872]
    # The two gauge columns already restrict denominators to divisors of 192.
    shifts = {(Fraction(i,192),Fraction(j,192)) for i,j in product(range(192),repeat=2)
              if (-i+2*j)%192 == 0 and (38*i+116*j)%192 == 0 and 24*(i+j)%192 == 0}
    assert shifts == {(Fraction(2*n,24)%1,Fraction(n,24)) for n in range(24)}
