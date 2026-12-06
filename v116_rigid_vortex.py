"""Finite-interval numerical witness for the canonical rigid winding sector."""

from __future__ import annotations

import numpy as np
from scipy.integrate import simpson, solve_bvp
from scipy.optimize import brentq


# Gauge coordinates are charge-two external and the determinant X character.
CHARGES = np.array(((4, 0), (-4, 0), (2, 0), (3, 1), (-3, -1)))
WINDINGS = np.array((2, -2, 1, 0, 0))
ORDERS = np.abs(WINDINGS)
ASYMPTOTIC_GAUGES = np.array((0.5, -1.5))
TOLERANCE = 1e-7


def potential_and_half_gradient(f):
    """Return the driver-plus-D potential and half its radial gradient."""
    plus, minus, b0, x, xbar = f
    f8 = plus * minus - 1
    fb = minus * b0**2 - 1
    fx = x * xbar - 1
    d = CHARGES.T @ (f**2)
    half_gradient = np.array((f8 * minus, f8 * plus + fb * b0**2,
                              2 * fb * minus * b0, fx * xbar, fx * x))
    return f8**2 + fb**2 + fx**2 + np.sum(d**2, axis=0)/2, half_gradient + f * (CHARGES @ d)


def radial_equations(r, y):
    f, gauge, df, dgauge = y[:5], y[5:7], y[7:12], y[12:]
    angular = WINDINGS[:, None] - CHARGES @ gauge
    _, force = potential_and_half_gradient(f)
    return np.vstack((df, dgauge, -df/r + (angular/r)**2 * f + force,
                      dgauge/r - 2 * CHARGES.T @ (angular * f**2)))


def solve_interval(vacuum, inner, outer):
    # Robin data impose the leading smooth-core powers at the inner cutoff.
    # Dirichlet data fix the exact rigid vacuum at the outer cutoff.
    def boundary(left, right):
        return np.concatenate((
            inner * left[7:12] - ORDERS * left[:5],
            inner * left[12:] - 2 * left[5:7],
            right[:5] - vacuum,
            right[5:7] - ASYMPTOTIC_GAUGES,
        ))

    mesh = np.concatenate((np.geomspace(inner, 0.1, 70)[:-1], np.linspace(0.1, outer, 200)))
    radius = mesh / np.sqrt(1 + mesh**2)
    f = vacuum[:, None] * radius**ORDERS[:, None]
    gauge = ASYMPTOTIC_GAUGES[:, None] * radius**2
    log_slope = 1 / (mesh * (1 + mesh**2))
    guess = np.vstack((f, gauge, f * ORDERS[:, None] * log_slope, 2 * gauge * log_slope))
    solution = solve_bvp(radial_equations, boundary, mesh, guess, tol=TOLERANCE, max_nodes=20000)
    maximum_residual = np.max(solution.rms_residuals)
    boundary_error = np.max(np.abs(boundary(solution.y[:, 0], solution.y[:, -1])))
    if not (solution.success and maximum_residual <= TOLERANCE and boundary_error < 1e-8):
        raise RuntimeError("the rigid vortex solve missed its collocation or boundary tolerance")

    r = np.concatenate((np.geomspace(inner, 0.1, 2000)[:-1], np.linspace(0.1, outer, 7000)))
    f, gauge, df, dgauge = np.split(solution.sol(r), (5, 7, 12))
    angular = WINDINGS[:, None] - CHARGES @ gauge
    kinetic = np.sum(df**2 + (angular/r)**2 * f**2, axis=0)
    magnetic = np.sum((dgauge/r)**2, axis=0)/2
    potential, _ = potential_and_half_gradient(f)
    tension = 2 * np.pi * simpson(r * (kinetic + magnetic + potential), x=r)
    virial_error = 2 * np.pi * abs(simpson(r * (magnetic - potential), x=r))
    if not (np.isfinite(tension) and tension > 0 and virial_error < 1e-4):
        raise RuntimeError("the rigid vortex profiles missed the tension or scale-balance check")
    return {
        "inner_radius": inner,
        "outer_radius": outer,
        "converged": True,
        "collocation_relative_rms_upper_bound": TOLERANCE,
        "boundary_residual_upper_bound": 1e-8,
        "magnetic_potential_energy_balance_error_upper_bound": 1e-4,
        "dimensionless_tension": round(float(tension), 5),
        "X_at_inner_radius": round(float(f[3, 0]), 5),
        "Xbar_at_inner_radius": round(float(f[4, 0]), 5),
    }


def build_rigid_vortex():
    """Solve and refine an explicit sample with fixed dimensionless couplings."""
    minus = brentq(lambda m: m**4 - m/2 - 1, 0.01, 4)
    vacuum = np.array((1/minus, minus, 1/np.sqrt(minus), 1., 1.))
    energy, force = potential_and_half_gradient(vacuum)
    if energy >= 1e-20 or np.max(np.abs(force)) >= 1e-10:
        raise RuntimeError("the asymptotic fields miss the rigid F- and D-flat vacuum")
    if not np.array_equal(CHARGES @ ASYMPTOTIC_GAUGES, WINDINGS):
        raise RuntimeError("the angular gauge boundary data mismatch the winding")

    runs = [solve_interval(vacuum, inner, outer) for inner, outer in
            ((1e-4, 8.), (1e-4, 12.), (1e-5, 16.))]
    tensions = [run["dimensionless_tension"] for run in runs]
    if max(tensions) - min(tensions) > 1e-4:
        raise RuntimeError("the rigid tension failed the cutoff refinement check")
    return {
        "field_order": ["Phi_plus", "Phi_minus", "B0", "X", "Xbar"],
        "charge_matrix": CHARGES.tolist(),
        "winding_vector": WINDINGS.tolist(),
        "asymptotic_angular_gauge_fields": ASYMPTOTIC_GAUGES.tolist(),
        "asymptotic_scalar_magnitudes": [round(float(value), 8) for value in vacuum],
        "couplings": "Canonical diagonal scalar kinetic terms, unit diagonal Abelian kinetic matrix in the displayed charge coordinates, unit driver couplings, Mstar=1 and v8^2=vB^2=vX^2=1.",
        "boundary_conditions": "Leading regular-core powers at a positive inner cutoff and exact vacuum magnitudes and angular gauges at a finite outer cutoff.",
        "runs": runs,
        "scope": "Classical numerical stationary profiles in the normalized radial rigid model. Stability, an exact infinite-domain existence theorem and the six-dimensional couplings are unestablished.",
    }
