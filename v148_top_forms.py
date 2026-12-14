"""V148. Global constraints, quantization and finite tower sensitivity."""

from fractions import Fraction

import mpmath as mp

from v146_supergravity import real
from v146_vacuum_checks import fmt
from v147_massive_flavors import eigenvalues, inertia
from v148_fixed_vacuum import (freeze, log_derivatives, longitudinal, response,
                               spectrum)


def topology():
    # Integral normalized Euler forms on a product. The three ramification
    # points contribute the deficit only in passing to the underlying surface.
    order,sites = 3,3
    orbifold = Fraction(0,order)
    coarse = orbifold+sites*Fraction(order-1,order)
    if coarse!=2:
        raise ValueError("invalid Euler descent")
    return dict(cover_Euler=0,orbifold_Euler=int(orbifold),deficit_per_site="2/3",
                coarse_Euler=int(coarse),sphere_product_coefficient=int(coarse),
                independent_volume_profiles=["exp(k/2)","exp(k)"],
                normalized_flux_ratio_definition="wall / bulk = exp(k/2) = A_ref / A")


def compact_step(depth):
    """Smallest last-coordinate step of the triangular compact model.

    With angular holonomies of period 2 pi the momenta are integers.
    p_0=3 l_0 and p_j=3 l_j-l_(j-1) for j>0. Unit momentum at
    j=0 attains the minimal positive step of the end coordinate.
    """
    if not isinstance(depth,int) or depth<1:
        raise ValueError("a chain needs at least one form")
    l = Fraction(0)
    for j in range(depth):
        l = (l+int(j==0))/3
    return l


def quantum_test(m,wall,bulk,relative_loop_shift):
    """A fixed-momentum sector and the distinct fixed-winding calculation."""
    energy = m.f**2
    tol = real("1e-47")
    # Independent nearest-grid rounding of both constants at ratio one.
    # Their two worst-case half steps add. No selection rule is assumed.
    depth = 1
    while energy>tol*3**depth:
        depth += 1
    step = compact_step(depth)
    spacing = energy*step.numerator/step.denominator
    ordinary = [mp.nint(x) for x in (wall,bulk)]
    discrete = sum((n-x) for n,x in zip(ordinary,(wall,bulk),strict=True))*energy
    # A uniform loop shift on the wall requires changing the end coordinate
    # by its negative. The SAME momentum cannot make that change.
    shift = abs(relative_loop_shift)*energy
    if not (spacing<=tol<3*spacing and shift>tol and abs(discrete)>tol):
        raise ValueError("unexpected compact screening result")
    return dict(assumed_volume_unit_GeV4=fmt(energy),
                ordinary_nearest_momenta=list(map(int,ordinary)),
                ordinary_rounding_error_at_original_point_GeV4=fmt(discrete),
                shift_at_fixed_momentum_GeV4=fmt(shift),
                sufficient_chain_length_per_volume=depth,
                independent_rounding_bound_GeV4=fmt(spacing),
                number_of_end_steps_for_shift=fmt(shift/spacing),
                fixed_winding_shift_only_boundary_phase=True,
                momentum_selection_derived=False)


def critical_amplitude(m,y,s,data,q):
    """Threshold for adding f² D exp(q k) in the two-volume solution."""
    q = real(q)
    factor = (q-1)*(q-real(".5"))*mp.exp(q*s["k"])
    if not factor:
        raise ValueError("the two volume terms have no finite crossing")
    g,_ = log_derivatives(m,y,s,1)
    susceptibility = mp.fdot(g,mp.lu_solve(data["hessian"],g))
    if susceptibility<=0:
        raise ValueError("the baseline must be positive")
    return -1/(factor*susceptibility)


def power_scan(m,y,s,h,data):
    """Hold the geometric flux ratio fixed, then freeze the solved constants."""
    rows = []
    for q in ("2","1.5"):
        critical = critical_amplitude(m,y,s,data,q)
        checks = []
        for scale in ("0.99","1.01"):
            frozen,wall,_ = freeze(m,s,h,real(scale)*critical,q)
            case = response(frozen,y,s)
            values = eigenvalues(spectrum(frozen,y,s,case))
            if (max(map(abs,case["grad"]))>real("1e-38")
                    or abs(frozen.physical(y,wall))>real("1e-38")):
                raise ValueError("failed to cancel and extremize")
            checks.append(dict(fraction=float(scale),positive_zero_negative=inertia(values),
                               min_mass_squared_GeV2=fmt(min(values))))
        if [case["positive_zero_negative"] for case in checks]!=[[64,0,0],[63,0,1]]:
            raise ValueError("unexpected curvature crossing")
        rows.append(dict(power=float(q),critical_D=fmt(critical),
                         critical_coefficient_GeV4=fmt(m.f**2*critical),checks=checks))
    return rows


def tower_test(m,y,s,h,data):
    """Winding-only Casimir term and a small uniform proper-mass diagnostic."""
    kk = 30*m.M
    length = 4*mp.pi/(mp.sqrt(3)*kk)
    tensor = -8*mp.zeta(3)/(27*length**4*m.f**2)
    z2 = 6*mp.zeta(2)*mp.dirichlet(2,[0,1,-1])
    coeff = mp.sqrt(3)*z2/(48*mp.pi**3)
    degrees = 4*(344+100+1)+12
    critical = critical_amplitude(m,y,s,data,"1.5")
    splitting = mp.sqrt(-critical*length**2*m.f**2/(coeff*degrees))
    tensor_limit = critical_amplitude(m,y,s,data,2)
    probes = []
    for mass in (20000,21000):
        d = -coeff*degrees*mass**2/(length*m.f)**2
        model,_,_ = freeze(m,s,h,d,"1.5")
        point = response(model,y,s)
        ev = mp.eigsy(longitudinal(model,y,point),eigvals_only=True)
        probes.append(dict(uniform_fermion_mass_GeV=mass,coefficient_D=fmt(d),
                           min_real_coupled_mass_squared_GeV2=fmt(ev[0])))
    return dict(KK_GeV=fmt(kk),reference_side_inverse_GeV=fmt(length),
                tensor_only_D=fmt(tensor),maximum_fraction_of_negative_tensor=fmt(tensor_limit/tensor),
                real_polarizations_per_statistics=degrees,hexagonal_sum_at_two=fmt(z2),
                coefficient_per_quotient_polarization=fmt(coeff),
                critical_rms_for_negative_supertrace_GeV=fmt(splitting),
                uniform_adverse_probes=probes,actual_KK_supertrace_known=False)
