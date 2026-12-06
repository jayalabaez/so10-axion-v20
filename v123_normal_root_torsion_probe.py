"""Spin-five torsion tests for parity-triggered normal-charged Weyl repairs."""

from fractions import Fraction
from itertools import product


def build_normal_root_torsion_probe():
    """Compare ordinary spin curvature matching with the finite normal-root eta."""
    # The line bundle over the spin four-dimensional base has Euler class 8b,
    # b=u+v, b²[base]=2. For a flat boundary connection on the pulled-back
    # line of class b, the relative curvature class is one eighth of the Thom class.
    b_cubed = Fraction(2, 8)
    p1_b = Fraction(8**2*2, 8)

    def relative_index(normal_power):
        return (Fraction(normal_power**3, 6)*b_cubed
                - Fraction(normal_power, 24)*p1_b)

    disk_rows = []
    for nu, r in product(range(8), range(4)):
        n = nu+2*r
        parity_exponent = (relative_index(n+4)-relative_index(n)) % 1
        if parity_exponent != Fraction(nu % 2, 2):
            raise ValueError("An even horizontal rho power changes the torsion diagnostic")
        disk_rows.append({
            "normal_power_mod8": nu,
            "rho_power_mod4": r,
            "parity_exponent_mod1": str(parity_exponent),
        })
    product_exponent = (relative_index(5)-relative_index(4)-relative_index(1)) % 1
    if product_exponent != Fraction(1, 2) or relative_index(4) % 1:
        raise ValueError("The disk probe has a different relative parity eta")

    # A left Weyl of normal-root charge nu adds -nu*u*p1/24.
    # These are the three physical residuals after the determinant packet.
    residual_u_p1 = {"z00": Fraction(1, 8), "z11": Fraction(1, 4), "z2": Fraction(0)}
    normal_sums = {corner: int(24*amount) for corner, amount in residual_u_p1.items()}
    sector_rows = []
    for alpha, tau in product(range(2), repeat=2):
        active = {"z00": alpha, "z11": alpha ^ tau, "z2": tau}
        moment = sum(normal_sums[name] for name, is_active in active.items() if is_active)
        sector_rows.append({
            "alpha": alpha,
            "tau": tau,
            "active_normal_linear_moment": moment,
            "independent_root_L3_times_S2_exponent_mod1": str(Fraction(moment, 4) % 1),
            "common_C8_root_disk_exponent_mod1": str(Fraction(moment, 2) % 1),
        })
    if [row["common_C8_root_disk_exponent_mod1"] for row in sector_rows] != ["0", "0", "1/2", "1/2"]:
        raise ValueError("The marked torsion signs changed")

    # V103's literal geometric kernel ties the tangent and normal 2pi signs.
    # When that full kernel is retained, every genuine left Weyl has odd nu.
    # The continuous inverse moments below are for the raw defect before
    # the provisional normal-neutral determinant packets.
    odd_normal_moments = {
        "z00": (10, 58, 10, -30, 3, -33),
        "z11": (8, 50, 32, -24, 6, -66),
        "z2": (10, 58, 0, -10, 0, 0),
    }
    odd_normal_rows = {}
    for name, moments in odd_normal_moments.items():
        k, _, k2nu, knu2, nu, nu3 = moments
        odd_normal_rows[name] = {
            "required_moments": list(moments),
            "k2nu_minus_k_mod2": (k2nu-k) % 2,
            "knu2_minus_k_mod8": (knu2-k) % 8,
            "nu3_minus_nu_mod24": (nu3-nu) % 24,
        }
    if ([v["knu2_minus_k_mod8"] for v in odd_normal_rows.values()] != [0, 0, 4]
            or [v["nu3_minus_nu_mod24"] for v in odd_normal_rows.values()] != [12, 0, 0]):
        raise ValueError("The genuine odd-normal Weyl congruence test changed")

    return {
        "normal_root_C8_spin_disk": {
            "geometry": (
                "Take the oriented boundary of the disk bundle of a line of Euler "
                "class 8b over the product-spin S²xS², where b is the sum of the "
                "two sphere generators. The disk bundle is spin and the boundary "
                "has fundamental group C8. The pulled-back line M of class b has "
                "a primitive C8 flat boundary connection. It can be the normal "
                "Spin(2) root since its square has C4 quarter-turn holonomy."
            ),
            "horizontal_finite_lines_on_probe": "sigma=M^4 and rho=M^2; rho can also be trivial.",
            "relative_integrals_b_cubed_and_p1_b": [str(b_cubed), str(p1_b)],
            "rank_zero_APS_formula": "xi(M^n-1)=(n^3-16*n)/24 mod 1",
            "one_Weyl_toggle": (
                "At fixed rho, toggling sigma changes n=nu+2*r to n+4. The difference "
                "of indices is n²/2+2*n, hence nu/2 modulo one. This test is unaffected "
                "by any even rho power. One may also reverse the toggle when the "
                "compensated reference includes sigma; the sign is the same."
            ),
            "xi_of_flat_product_(sigma-1)(M-1)": str(product_exponent),
            "finite_residue_rows": disk_rows,
        },
        "extra_triggered_Weyl_obstruction": {
            "assumptions": (
                "The only variable normal-curvature repair consists of additional "
                "ordinary Weyl lines activated or removed by the same local P sign "
                "projection. Every varying line then has P odd. Counts may be signed "
                "for disappearing fields. Keep the ordinary normal background and "
                "hold all other parity-dependent responses fixed."
            ),
            "fixed_linear_normal_moments": normal_sums,
            "reason": (
                "At trivial determinant and rho, the V122 spin-five formula with M "
                "as the continuous line says the relative parity-normal coordinate "
                "is the linear moment modulo four times xi((sigma-1)(M-1)). Cross "
                "terms with the determinant or rho are absent. Curvature cancellation "
                "fixes the indicated moment through the mixed gravitational density."
            ),
            "independent_honest_root_witness": (
                "On RP³xS² use primitive sigma on RP³ and normal root M of degree "
                "one on S². The basis eta is 1/4 for the induced spin lens choice."
            ),
            "common_marked_root_sector_witnesses": sector_rows,
            "cannot_be_torsion_neutral_in_all_sectors": True,
            "scope": (
                "This excludes the stated Weyl-only mechanism with an unchanged "
                "finite response. It leaves independent finite responses and absolute "
                "spin-index terms triggered by the isotropy label open. A reduction "
                "which trivializes the normal differential line excludes the C8 "
                "test; bounding real curvature alone does not trivialize its flat "
                "holonomy. The calculation does not construct arbitrary Gamma gluing."
            ),
        },
        "literal_geometric_kernel_check": {
            "hypothesis": (
                "Keep the V103 kernel D_geom identifying tangent and normal central "
                "signs with no internal entry. A genuine tangent Weyl has odd normal "
                "root charge nu, so a normal-neutral individual packet only belongs "
                "to the independent marked product reduction."
            ),
            "order_of_required_moments": ["sum k", "sum k^3", "sum k^2 nu",
                                         "sum k nu^2", "sum nu", "sum nu^3"],
            "necessary_congruences": (
                "For odd nu, nu²=1 mod 8, nu³=nu mod 24, and k²=k mod 2. "
                "These identities survive signed sums and restriction of any "
                "genuine representation to the two commuting line weights."
            ),
            "corners": odd_normal_rows,
            "excludes_genuine_odd_normal_Weyl_only_raw_inverse_at": ["z00", "z2"],
        },
    }
