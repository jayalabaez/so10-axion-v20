import sympy as sp

import v138_hexagonal_index as audit


def spectrum():
    v137 = audit.geometric
    return v137.common.load_bound(v137.ROOT/"SUSY_V134_UNTWISTED_GAUGE_HEXAGONAL_VACUUM_AUDIT.json",
                                  v137.SPECTRUM_CORE)["bulk_local_index"]


def test_cubic_kernel_by_independent_cyclotomic_recurrence():
    # Multiply series by the Dirac denominator, instead of first summing
    # the rational functions. Keep the R and normal characters inside.
    z = sp.Symbol("z")
    cyclotomic = z**2+z+1
    def reduce_z(value):
        return sp.rem(value,cyclotomic,z,domain=sp.QQ)

    sums = [0,0,0]
    for k in (1,2):
        a,b = z**(-k%3),z**k
        denominator = [(a-(-1)**j*b)/sp.factorial(j) for j in range(4)]
        inv = sp.invert(denominator[0],cyclotomic,z)
        coeff = [inv]
        for j in range(1,4):
            coeff.append(reduce_z(-inv*sum(denominator[i]*coeff[j-i] for i in range(1,j+1))))
        series = sum(c*audit.s**j for j,c in enumerate(coeff))
        normal = sum((a*a+(-1)**j*b*b)*(2*audit.s)**j/sp.factorial(j) for j in range(4))
        for j,weight in enumerate([1,(a+b)/2,(a+b)*normal/2]):
            sums[j] += reduce_z(sp.expand(series*weight).coeff(audit.s,3))/3
    assert sums == [row.coeff(audit.s,3) for row in audit.fixed_kernel()]


def test_pair_scan_and_failed_single_switch():
    bulk = spectrum()
    options = audit.phase_search(bulk["singlet_hyper_counts"])
    assert options[0] == (2,5,(1,1,0,0))
    assert all(count >= 2 for count,_,_ in options)
    for q in range(1,5):
        residue = audit.fixed_polynomial(bulk,(q,),6).coeff(audit.s).coeff(audit.h,2)
        assert residue.q == 3


def test_charge_pair_change_by_direct_chern_character():
    h,t = audit.h,audit.t
    power_difference = sum((q*h+t)**4+(q*h-t)**4-2*(q*h)**4-2*t**4 for q in (1,2))
    assert sp.expand(power_difference/24) == 5*h*h*t*t/2
    result = audit.smooth_certificate()
    assert result["beta_and_gamma_mod_three"] == [[2,2,1,1]]
    assert result["lens_turns_matter_old_tensor_new_tensor"] == ["1/3","2/3","1/3"]
