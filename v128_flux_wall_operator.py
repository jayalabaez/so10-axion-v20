"""Actual transverse fermion kernels for a smooth locked wall mass on the sphere."""

from fractions import Fraction

from v121_wall_topological_lifts import square_root_sum
from v125_round_bulk_eta import round_product_xi


def chiral_sphere_kernel(degree):
    """(ker D+, ker D-) with spin root O(-1) and monopole line O(degree)."""
    return max(degree, 0), max(-degree, 0)


def sphere_operator(flux, weights):
    """F is the first Weyl line and G is the dual of the second Weyl line."""
    if flux <= 0:
        raise ValueError("the locked holomorphic vortex section requires positive flux")
    k1, k2 = weights
    if k1+k2 != 2:
        raise ValueError("the given Weyl lines do not admit the L^-2 mass")
    f_degree, g_degree = flux*k1, -flux*k2
    f_plus, f_minus = chiral_sphere_kernel(f_degree)
    g_plus, g_minus = chiral_sphere_kernel(g_degree)
    kernel, cokernel = f_plus+g_minus, f_minus+g_plus
    index = kernel-cokernel
    return {
        "flux": flux, "degrees_F_G": [f_degree, g_degree],
        "D_zero_ker_coker": [kernel, cokernel], "complex_index": index,
        # For t>0 the adjoint vanishing identity in build_flux_wall_operator
        # forces its kernel to vanish. Consequently the index is the nullity.
        "locked_positive_scale_ker_coker": [index, 0],
    }


def boundary_kernel(flux, index):
    """Compare physical torus momenta at the same effective parity."""
    finite = square_root_sum((1, 2), bool(flux % 2), False)
    rows = []
    for sign in ((0, 0), (1, 0)):
        boundary_bits = [1 ^ sign[0], sign[1]]
        periodic = boundary_bits == [0, 0]
        modes = index*int(periodic)
        rows.append({"comparison_bits": list(sign), "torus_spin_bits_with_sign": boundary_bits,
                     "complex_zero_modes_of_chiral_wall_operator": modes,
                     "free_fermion_partition_vanishes": modes != 0,
                     "V121_finite_root_sum": str(finite)})
    return rows


def build_flux_wall_operator(v127, v126):
    packet = v127["tagged_wall_pair"]
    pair = packet["pairs"]["z11"]["weights_k_r_p"]
    if pair != [[-1, 1, 1], [3, 3, 1]] or ["z11"] not in packet["solutions"]:
        raise ValueError("the selected z11 pair or its finite lift assignment changed")
    if (packet["determinant_exponents_of_coefficient"] != [-4, 2] or
            packet["unit_vortex_winding_of_coefficient"] != -1):
        raise ValueError("the composite mass degrees or joint vortex winding changed")
    weights = [k for k, _, _ in pair]
    sphere1, sphere2 = (sphere_operator(n, weights) for n in (1, 2))
    comparison = v126["Higgs_defect_fermion_phase"]["comparison_sign"]
    old_sheet = Fraction(comparison["two_vortex_test"]["one_sheet_eta_relative_mod_one"])
    relative = round_product_xi(sphere1["complex_index"], 1) - round_product_xi(sphere1["complex_index"], 0)
    if relative % 1 != (2*old_sheet) % 1 or old_sheet != Fraction(1, 4):
        raise ValueError("the product massive-operator sign differs from the V126 normalized lens eta")
    sectors = {}
    for sector, activation in comparison["sector_coefficients"].items():
        active = int("z11" in packet["active_packets"][sector])
        if active != activation["z11_activation"]:
            raise ValueError("the V123 projection differs from the V126 activated defect")
        sectors[sector] = str((active*relative) % 1)
    torus = boundary_kernel(sphere2["flux"], sphere2["locked_positive_scale_ker_coker"][0])
    old_rows = v126["dynamical_surface_pair_test"]["comparison_trivial_then_primitive"]
    if [r["V121_finite_root_sum"] for r in torus] != [r["unchanged_finite_wall_sum"] for r in old_rows]:
        raise ValueError("the even-flux comparison no longer has the V126 finite endpoint weights")
    return {
        "assumptions": (
            "Reduced z11 Weyl pair only, sign on both coefficients, product spin with trivial other "
            "finite holonomies, hermitian Chern line L=O(n) on CP1, n>0; fixed background quadratic "
            "fermion operator. VEV magnitudes and an overall phase can be absorbed into t."
        ),
        "locked_profile": {
            "B0": "B a nonzero holomorphic section of L^2 with simple zeros",
            "Phi_minus": "(B†)^2", "mass": "s=t |B|² B† : F -> G, t>0",
            "local_windings_B0_Phi_minus_s": [1, -2, -1],
            "unit_flux_joint_cores": 2, "mass_vanishes_to_radial_order": 3,
            "dynamical_background_proved": False,
        },
        "operator_and_index": (
            "F=L^-1, G=L^-3 with common rho sigma after conjugating the second Weyl. "
            "Domain S+F ⊕ S-G and target S-F ⊕ S+G. T_s has diagonal D_F^+, -D_G^- and "
            "upper-right s†, lower-left s. Its compact index is deg F - deg G = 2n; a smooth "
            "order-zero mass preserves its symbol. This counts complex chiral modes in a single "
            "Dirac description, without a second copy for its conjugate."
        ),
        "adjoint_vanishing_at_every_positive_scale": (
            "Write s†=fB with f=t|B|². A cokernel vector (u,v) obeys D_F^-u=-fBv and "
            "D_G^+v=f B†u. Holomorphicity implies D_F^+(Bv)=B D_G^+v. Pair the first equation "
            "with Bv and integrate by parts on the closed sphere. This gives the sum of "
            "integrals of f|B†u|² and f|Bv|² equal to zero. Both spinors vanish on the "
            "dense open where B is nonzero and hence everywhere. Exactly 2n chiral zero "
            "modes survive for any t>0."
        ),
        "sphere_unit_flux": sphere1, "sphere_even_flux": sphere2,
        "large_mass_localization": (
            "Write s=t s0 and form the selfadjoint doubled H_t with off-diagonal T_t and T_t†. "
            "H_t²=H_0²+t W+t²|s0|², where W is a bounded zeroth-order endomorphism of the "
            "covariant first derivatives of s0; the opposite Dirac signs cancel the first-order "
            "parts. For a normalized zero mode, integral |s0|² |psi|² <= ||W||∞/t. Outside "
            "any neighborhood U of the union of the zeros the norm squared there is <= "
            "||W||∞/(t inf_complement(U)|s0|²). This bounds concentration on the union, "
            "without assigning a separate eigenfunction to each core."
        ),
        "flat_single_core": {
            "operator": "D+=2 d/dzbar, D-=-2 d/dz, s=g |z|² zbar on the plane, g>0",
            "normalizable_zero_spinor": "(1,1) exp(-g r^4/4)",
            "rms_radius": "(2/(pi g))^(1/4)",
            "scope": "Exact flat model with polynomial mass; no compact gauge connection or finite-energy vortex equation.",
        },
        "closed_product_eta": {
            "geometry": "round RP³ with trivial or primitive sign x sphere at unit flux",
            "relative_eta_mod_one_at_every_scale": str(relative % 1),
            "activated_sector_exponents": sectors,
            "proof": (
                "The product extension is D_RP3 tensor transverse grading + H_t. Every nonzero "
                "transverse singular value pairs into eigenvalues of opposite signs. The round "
                "lens Dirac is invertible for each flat sign, so the reduced eta left by the "
                "kernel is the transverse index times the lens reduced eta."
            ),
        },
        "even_flux_torus_rows": torus,
        "boundary_diagnostic_scope": (
            "On T² x S² with degree L=2, take the first circle antiperiodic and the second "
            "periodic. At fixed effective parity zero an extra temporal comparison sign "
            "makes both periodic. On this product the chiral operator squared in norm splits "
            "into squared torus momentum and a nonnegative transverse square. Only zero "
            "momentum in a transverse zero channel contributes. The zero/nonzero unsaturated "
            "free fermion determinant is a test at fixed spectators and supplies no full "
            "interacting partition function."
        ),
    }
