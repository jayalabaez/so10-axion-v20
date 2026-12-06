"""Exact compact kernels for an explicit smooth Higgs mass on the monopole sphere."""

from fractions import Fraction
from math import comb


def minor_diagonal_squared(flux):
    """Squared normalized entries of the first flux columns of the projected mass."""
    if flux <= 0:
        raise ValueError("the positive-flux family starts at degree one")
    # For v_i=x^(n-1-i)y^i and q_i=x^(3n-1-i)y^i, the only overlap of
    # Q v_i with B q_i is x^(4n)v_i. A degree-k monomial with i powers
    # of y has squared norm 1/[(k+1) binom(k,i)] in probability area.
    n = flux
    return [
        Fraction(3*n*n*comb(n-1, i)*comb(3*n-1, i), (5*n*comb(5*n-1, i))**2)
        for i in range(n)
    ]


def flux_example(flux, epsilon):
    """Certify the dimensions when the explicit Schur-complement estimate suffices."""
    if not 0 < epsilon < 1:
        raise ValueError("the complement norm estimate requires 0 < epsilon < 1")
    diagonal = minor_diagonal_squared(flux)
    remainder = epsilon/(1-epsilon)
    if min(diagonal) <= remainder**2:
        raise ValueError("the chosen estimate does not certify this coupling")
    return {
        "flux": flux,
        "epsilon": str(epsilon),
        "zero_divisor_orientations": {"positive_B": 2*flux, "negative_Q_dagger": 4*flux},
        "unperturbed_kernel_cokernel": [3*flux, flux],
        "minor_diagonal_squared": list(map(str, diagonal)),
        "schur_remainder_after_dividing_by_epsilon": str(remainder),
        "exact_kernel_cokernel": [2*flux, 0],
    }


def build_disjoint_profile():
    return {
        "round_background": (
            "Unit-radius CP1 with its spin structure, homogeneous monopole connections, "
            "Haar probability area for all L2 inner products, L=O(n), positive integer n."
        ),
        "profile": "B=x^(2n)+y^(2n), Q=x^(4n)+y^(4n), Phi_-=Q_dagger, s=epsilon B Q_dagger.",
        "transversality": (
            "In the affine chart each polynomial z^k+1 has nonzero derivative at every root. "
            "Neither vanishes at infinity. A B root has z^(2n)=-1 and hence Q=2. "
            "The Hermitian dual of Q reverses each local real orientation."
        ),
        "mass_operator_norm_bound": (
            "With |x|²+|y|²=1 the triangle inequality gives |B|,|Q| <= 1 for n>=1. "
            "The unscaled off-diagonal Yukawa operator has norm at most one."
        ),
        "compression": (
            "At zero mass, negative-weight harmonic spinors identify the kernel with the "
            "conjugate of H0(O(3n-1)), and the cokernel with the conjugate of H0(O(n-1)). "
            "The Hermitian matrix element of the unscaled mass between these spaces is "
            "<Q v_i,B q_j> up to conjugation, with v_i and q_j monomials in the two spaces. "
            "Order each basis by increasing exponent of y. In the first n columns, the "
            "exponents i and i+4n on the first side can coincide with j and j+2n on the "
            "second side only at i=j. Each diagonal overlap is the strictly positive "
            "squared norm of x^(4n) v_i. This gives a surjective compressed matrix for every n."
        ),
        "normalized_minor_diagonal_squared": (
            "3 n² binom(n-1,i) binom(3n-1,i) / [5 n binom(5n-1,i)]², 0 <= i < n"
        ),
        "gap_and_schur": (
            "The nonzero squared Dirac energies for monopole degree k are a(a+|k|), "
            "a=1,2,... . On both unperturbed complements the smallest singular value is "
            "at least one. For 0<epsilon<1 the inverse complementary block of the "
            "perturbed operator has norm at most 1/(1-epsilon). After dividing the "
            "finite Schur map by epsilon its correction has norm at most epsilon/(1-epsilon). "
            "If this is below the least diagonal entry of the normalized minor, that minor "
            "remains invertible. Surjectivity removes the cokernel and leaves 2n complex "
            "kernel dimensions by index. Every positive n admits a sufficiently small "
            "nonzero epsilon; the explicit uniform coupling below is tested at n=1,2."
        ),
        "flux_examples": {str(n): flux_example(n, Fraction(1, 16)) for n in (1, 2)},
        "primary_source_sphere_spectrum": "https://arxiv.org/pdf/hep-th/0304037#page=8",
        "scope": (
            "Smooth off-shell compact product profile for the specified Yukawa block. "
            "The kernel count is global on the sphere. No localization at every simple "
            "zero or solution of the Higgs field equations is inferred."
        ),
    }
