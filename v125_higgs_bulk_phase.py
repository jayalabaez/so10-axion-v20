"""Compute the H267 eta invariant in a nowhere-zero charge-two Higgs background."""

from collections import Counter
from fractions import Fraction


def higgs_transgression(linear, cubic, contact_integral, gravity_integral):
    """Eta modulo one for X=integral(gamma dgamma²), Z=integral(gamma p1)."""
    return (Fraction(cubic, 6)*contact_integral - Fraction(linear, 24)*gravity_integral) % 1


def sign_reduced_multiplicities(weights):
    """Check the real and conjugate coefficient bundles when L is a flat sign."""
    counts = Counter()
    for row in weights:
        key = (row["L2_exponent"] % 2, row["rho_exponent_mod4"] % 4, row["sigma_exponent"] % 2)
        counts[key] += row["multiplicity"]
    if any(counts[k, -r % 4, p] != n for (k, r, p), n in counts.items()):
        raise ValueError("The sign-reduced spectrum has an unpaired complex character")
    real = sum(n for (_, r, _), n in counts.items() if r % 2 == 0)
    pairs = sum(n for (_, r, _), n in counts.items() if r == 1)
    return real, pairs


def build_higgs_bulk_phase(bulk, v122):
    """Trivialize L² by the unit Higgs and compare to its sign-flat connection."""
    rows = {}
    for sector in v122["projected_H267_spectra"]["spatial_sectors"]:
        name = f"A{sector['alpha']}_T{sector['tau']}"
        projected = bulk["four_sectors"][name]
        linear, cubic = projected["APS_linear_and_cubic_moments"]
        real, paired = sign_reduced_multiplicities(sector["H267_modes"])
        if (real+2*paired != projected["projected_H267_Weyls"]
                or [linear, cubic] != sector["L2_first_and_third_chiral_moments"]):
            raise ValueError("The sign-flat decomposition differs from the original census")
        rows[name] = {
            "real_lines_at_sign_flat_reference": real,
            "conjugate_pairs_at_sign_flat_reference": paired,
            "parallel_B0_H267_exponent_mod_one": "0",
            "coefficient_of_gamma_dgamma_squared": str(Fraction(cubic, 6)),
            "coefficient_of_gamma_p1": str(Fraction(-linear, 24)),
            "S5_contact_exponent_at_half_mod_one": str(higgs_transgression(linear, cubic, Fraction(1, 8), 0)),
            "S1_K3_flat_exponent_at_eighth_mod_one": str(higgs_transgression(linear, cubic, 0, -6)),
        }
    return {
        "four_sectors": rows,
        "sign_flat_reference": (
            "A nowhere-zero section B0 of L² fixes its unit section b0. Its local square "
            "roots in L form a C2 reduction with class b. The unique determinant connection "
            "nabla0 making b0 parallel is flat with sign holonomy. Relative to this "
            "reference gamma=(nablaL-nabla0)/(2 pi i) is a global real one-form, also "
            "(b0^-1 nablaL² b0)/(4 pi i). Gauge transformations of the Higgs and connection "
            "together preserve gamma. At nabla0 each actual H267 coefficient is a real "
            "sign line or occurs with its complex conjugate. The exponentiated reduced "
            "eta is exactly one in each sector for all horizontal rho,sigma. In particular "
            "this holds for a parallel nowhere-zero Higgs."
        ),
        "finite_signs_and_transgression": (
            "Let H=c1(L) mod 2=b². With T=beta4(a) mod 2 and A=a mod 2, A*b²*T="
            "Sq¹(A*b*T). Also b²*p³=Sq¹(b*p³)+Sq²(b*p²). Both pairings vanish by "
            "the oriented and spin Wu identities. The same conclusion follows from "
            "the conjugate-pair count at nabla0 and the common cylinder variation. "
            "With fixed base metric join nabla0 to nablaL along s*gamma. The normalized "
            "cylinder curvature is ds*gamma+s*d(gamma). Its cube integrates in s to "
            "gamma*d(gamma)² and its product with p1 to gamma*p1. APS gives the full "
            "eta modulo one as K3/6 integral(gamma*d(gamma)²) minus K1/24 integral(gamma*p1). "
            "Interpolation may be smoothed to product collars without changing these integrals."
        ),
        "independence_of_unit_Higgs_trivialization": (
            "Replacing the unit section by its product with a circle-valued function changes "
            "gamma by one half of a closed integral one-form w. The shift in its first "
            "integral vanishes since d(gamma) is exact. The signed shift of the gravitational "
            "term is an integer since integral(w*p1) on the spin five-manifold equals the "
            "Pontryagin number of a regular spin four-dimensional fibre dual to w, a multiple "
            "of 48 by the even complex spin Dirac index. Thus the eta phase is independent "
            "of this auxiliary trivialization."
        ),
        "S5_off_shell_contact_probe": (
            "On the round unit S5 orient the Hopf connection theta by integral_fibre(theta)=1 "
            "and integral_S5(theta*dtheta²)=1. L is the trivial line, B0 is its constant "
            "unit section and nablaL=d+2*pi*i*t*theta. On this round sphere the p1 form "
            "vanishes pointwise because each curvature matrix entry is proportional to "
            "a decomposable e_i wedge e_j. X=t³ and Z=0. At t=1/2 B0 is everywhere "
            "nonzero and nonparallel. Orientation is outgoing for the APS cylinder."
        ),
        "flat_connection_off_shell_probe": (
            "Use S1 x K3 with its product spin structure and the complex orientation of K3. "
            "Set gamma=t*dtheta for the circle one-form of period one, trivial L and constant "
            "unit B0. The connection is flat. The K3 Pontryagin number is -48, giving "
            "Z=-48t and X=0. At t=1/8 the holonomy of L² is nontrivial, so B0 is "
            "nonparallel even though the local determinant curvature vanishes."
        ),
        "domain": (
            "This formula uses the marked flat-product H267 projection and an everywhere "
            "nonvanishing Higgs. A negative copy of its five-dimensional response is "
            "well-defined on this restricted background space. A microscopic action through "
            "Higgs zeros, a four-dimensional boundary completion and the other fields require "
            "additional data. The off-shell samples are tests of this factor of the path integral."
        ),
        "source": "https://arxiv.org/abs/hep-th/9405012",
    }
