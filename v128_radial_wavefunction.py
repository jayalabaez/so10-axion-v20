"""Finite-interval Yukawa zero-mode shape on the canonical V116 vortex profiles."""

from math import ceil, log10, sqrt

import numpy as np
from scipy.integrate import simpson, solve_bvp, solve_ivp
from scipy.optimize import brentq

import v116_rigid_vortex as vortex


def vacuum_boundary_ratio(radius, vacuum_mass):
    """v/u on the decaying solution for exactly constant exterior a=1/2 and M."""
    return 1 + 1/(vacuum_mass*radius)


def canonical_background(vacuum, run):
    """Reconstruct the V116 solution on its original grid, retaining its interpolant."""
    inner, outer = run["inner_radius"], run["outer_radius"]
    orders = vortex.ORDERS
    gauge_limit = vortex.ASYMPTOTIC_GAUGES

    def boundary(left, right):
        return np.concatenate((inner*left[7:12]-orders*left[:5], inner*left[12:]-2*left[5:7],
                               right[:5]-vacuum, right[5:7]-gauge_limit))

    mesh = np.r_[np.geomspace(inner, 0.1, 70)[:-1], np.linspace(0.1, outer, 200)]
    core = mesh/np.sqrt(1+mesh**2)
    f = vacuum[:, None]*core**orders[:, None]
    gauge = gauge_limit[:, None]*core**2
    log_slope = 1/(mesh*(1+mesh**2))
    guess = np.vstack((f, gauge, f*orders[:, None]*log_slope, 2*gauge*log_slope))
    solution = solve_bvp(vortex.radial_equations, boundary, mesh, guess, tol=vortex.TOLERANCE, max_nodes=20000)
    if (not solution.success or max(solution.rms_residuals) > vortex.TOLERANCE
            or max(abs(boundary(solution.y[:, 0], solution.y[:, -1]))) >= 1e-8):
        raise ValueError("canonical vortex reconstruction missed the V116 solver tolerances")
    grid = np.r_[np.geomspace(inner, 0.1, 2000)[:-1], np.linspace(0.1, outer, 7000)]
    f, gauge, df, dgauge = np.split(solution.sol(grid), (5, 7, 12))
    angular = vortex.WINDINGS[:, None]-vortex.CHARGES@gauge
    potential, _ = vortex.potential_and_half_gradient(f)
    kinetic = np.sum(df**2+(angular*f/grid)**2, axis=0)
    magnetic = np.sum((dgauge/grid)**2, axis=0)/2
    tension = round(float(2*np.pi*simpson(grid*(kinetic+magnetic+potential), x=grid)), 5)
    if (tension != run["dimensionless_tension"] or round(float(f[3, 0]), 5) != run["X_at_inner_radius"]
            or round(float(f[4, 0]), 5) != run["Xbar_at_inner_radius"]):
        raise ValueError("reconstructed tension or core scalars disagree with V116")
    return solution.sol, grid, tension


def fermion_moments(profile, grid, outer_ratio):
    """Solve inward at u(R)=1 and evaluate unnormalized moments on the annulus."""
    def ode(r, state):
        f = profile(r)
        mass, a_over_r = f[1]*f[2], f[5]/r
        u, v = state
        return (a_over_r*u-mass*v, -3*a_over_r*v-mass*u)

    solution = solve_ivp(ode, (grid[-1], grid[0]), (1, outer_ratio), t_eval=grid[::-1],
                         method="DOP853", rtol=1e-10, atol=1e-12)
    if not solution.success:
        raise ValueError("the radial fermion solve failed")
    u, v = solution.y[:, ::-1]
    density = grid*(u**2+v**2)
    norm = simpson(density, x=grid)
    moment2 = simpson(grid**2*density, x=grid)
    if not (np.isfinite(moment2) and norm > 0 and abs(u[0]) > 0):
        raise ValueError("invalid radial norm or inner component")
    return norm, moment2, v[0]/u[0]


def exterior_moments(radius, mass):
    """Analytic vacuum wave with u(radius)=1, integrated from the boundary to infinity."""
    # With z=r-R the radial density is R exp(-2Mz)[2+2/(Mr)+1/(M²r²)].
    # The last two terms combine to -d[exp(-2Mz)/(M²r)]/dz.
    norm = radius/mass + 1/mass**2
    moment2 = radius*(radius**2/mass + 2*radius/mass**2 + 3/(2*mass**3))
    return norm, moment2


def sensitivity_bound(change):
    """Report a conservative order of magnitude, suppressing solver-level noise."""
    return 10.0**ceil(log10(max(float(change), 1e-9)))


def build_radial_wavefunction(v116):
    data = v116["rigid_vortex_numerical_witness"]
    if (data["field_order"] != ["Phi_plus", "Phi_minus", "B0", "X", "Xbar"]
            or data["asymptotic_angular_gauge_fields"] != [0.5, -1.5]
            or data["charge_matrix"] != vortex.CHARGES.tolist() or data["winding_vector"] != vortex.WINDINGS.tolist()):
        raise ValueError("the V116 charge or profile convention changed")
    minus = brentq(lambda m: m**4-m/2-1, 0.01, 4)
    vacuum = np.array((1/minus, minus, 1/sqrt(minus), 1., 1.))
    if [round(float(f), 8) for f in vacuum] != data["asymptotic_scalar_magnitudes"]:
        raise ValueError("the V116 vacuum magnitudes changed")
    vacuum_mass = vacuum[1]*vacuum[2]
    rows = []
    for run in data["runs"]:
        profile, grid, tension = canonical_background(vacuum, run)
        ratio = vacuum_boundary_ratio(grid[-1], vacuum_mass)
        norm, moment2, core_ratio = fermion_moments(profile, grid, ratio)
        tail_norm, tail_moment2 = exterior_moments(grid[-1], vacuum_mass)
        rms = sqrt(moment2/norm)
        perturbed = []
        for factor in (0.9, 1.1):
            trial_norm, trial_moment2, trial_core = fermion_moments(profile, grid, factor*ratio)
            perturbed.append((abs(sqrt(trial_moment2/trial_norm)-rms), abs(trial_core-core_ratio)))
        rows.append({
            "inner_radius": run["inner_radius"], "outer_radius": run["outer_radius"],
            "reconstructed_dimensionless_tension": tension,
            "rms_radius_on_annulus": round(rms, 7),
            "rms_radius_with_vacuum_exterior": round(sqrt((moment2+tail_moment2)/(norm+tail_norm)), 7),
            "inner_component_ratio_v_over_u": round(float(core_ratio), 7),
            "vacuum_tail_probability": float(format(tail_norm/(norm+tail_norm), ".4g")),
            "rms_change_under_outer_ratio_perturbation_upper_bound": sensitivity_bound(max(x[0] for x in perturbed)),
            "core_ratio_change_under_outer_ratio_perturbation_upper_bound": sensitivity_bound(max(x[1] for x in perturbed)),
        })
    return {
        "yukawa_coupling": 1,
        "charge_two_external_angular_gauge": "a is the first V116 gauge coordinate",
        "canonical_radial_equations": "u'=a u/r-M v; v'=-3a v/r-M u; M=f_minus f_B0",
        "normalization": "rms²=int r³(u²+v²) dr / int r(u²+v²) dr; common 2 pi cancels",
        "finite_outer_boundary": "u(R)=1, v(R)=1+1/(M_inf R); vacuum field continuation beyond R has u proportional to exp(-M_inf r)/sqrt(r)",
        "outer_ratio_perturbation_factors": [0.9, 1.1],
        "vacuum_mass": round(float(vacuum_mass), 8),
        "vacuum_amplitude_decay_length": round(float(1/vacuum_mass), 8),
        "runs": rows,
        "scope": "Dimensionless normalized V116 rigid couplings and annuli. The exterior continuation freezes its fields at the vacuum. The inner disk is omitted. Cutoff comparisons diagnose numerical sensitivity without establishing an infinite-domain solution or a six-dimensional action.",
    }
