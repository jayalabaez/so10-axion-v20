from math import exp,log

import numpy as np
import pytest

import v145_shifted_vacuum as vac


M,F = 4.543882957e15,4.313730556e18


def test_rematched_scale_and_stability_controls():
    v3 = M*exp(-40/3)
    old = vac.local_test(M,F)
    assert old["negative_real_directions_in_composite_and_moduli_block"] == 2
    new = vac.local_test(M,F,20*v3)
    assert new["strict_local_minimum_on_reduced_block"]
    assert new["bulk_actions_pre_shift"][1] == pytest.approx(80+2*log(20*v3/M))
    assert new["epsilon3"] == pytest.approx(1/400)
    assert not vac.local_test(M,F,100*v3)["strict_local_minimum_on_reduced_block"]
    with pytest.raises(ValueError):
        vac.local_test(M,F,M)


def test_no_uplift_restores_original_solution():
    zero = vac.local_test(M,0)
    assert zero["delta_actions"] == [0,0]
    assert zero["t"] == 2
    assert zero["strict_local_minimum_on_reduced_block"]


def full_chart_spectrum(mb):
    # Independent local parametrization. Eliminate one diagonal entry
    # per determinant and numerically differentiate all 34 real directions.
    v,s0,m = vac.unpack(M,mb)
    data = vac.local_test(M,F,mb)
    base = np.array(data["delta_actions"])
    radii = np.exp(-base/np.array([2.,3.]))
    point = np.zeros(17,dtype=complex)
    point[:2] = base
    for n,i,r in ((2,2,radii[0]),(3,7,radii[1])):
        point[i:i+n*n-1] = (r*np.eye(n)).ravel()[:-1]
    def energy(x):
        z = point+x[:17]+1j*x[17:]
        b,h = s0+z[:2].real
        u = (F/v[1]**2)**2
        for n,i,c,eps in ((2,2,(v[0]/v[1])**4,1.),(3,7,1.,(v[1]/m)**2)):
            mat = np.zeros((n,n),complex)
            mat.ravel()[:-1] = z[i:i+n*n-1]
            a,d = z[i+n*n-1:i+n*n+1]
            mat[-1,-1] = (np.exp(-z[n-2])+a*d-np.linalg.det(mat))/np.linalg.det(mat[:-1,:-1])
            u += c*(np.sum(abs(mat-np.eye(n))**2)+eps*(abs(a)**2+abs(d)**2))
        return (s0[1]**2-s0[0]**2)*u/(h*h-b*b)
    step = 1.e-5
    basis = np.eye(34)*step
    matrix = np.zeros((34,34))
    for i,x in enumerate(basis):
        for j,y in enumerate(basis[:i+1]):
            matrix[i,j] = matrix[j,i] = (energy(x+y)-energy(x-y)-energy(y-x)+energy(-x-y))/(4*step**2)
    return np.linalg.eigvalsh(matrix)


def test_independent_full_real_chart():
    original = full_chart_spectrum(None)
    repaired = full_chart_spectrum(20*M*exp(-40/3))
    assert np.count_nonzero(original < -1.e-5) == 2
    assert min(repaired) > 1.e-4
