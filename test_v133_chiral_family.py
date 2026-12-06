from collections import Counter
from itertools import combinations

import sympy as sp

from v133_chiral_family import FAMILY, build_chiral_family
from v133_vacuum_alternative import higgs_sector


def result():
    return build_chiral_family({"rigid_higgs":higgs_sector()})


def test_charge_descent_and_local_connected_anomalies():
    anomaly = result()["per_family_continuous_anomalies"]
    assert anomaly.pop("Sp2_fundamentals") == 4
    assert set(anomaly.values()) == {0}
    b, p, x, y, t1, t2 = sp.symbols("b p x y t1 t2")
    color3 = [t1, t2, -t1-t2]
    c1 = c3 = 0
    for _, spin, color, k, copies in FAMILY:
        weak_weights = [-x,-y,x,y] if spin == 4 else [0]
        color_weights = {1:[0], 3:color3, -3:[-value for value in color3]}[color]
        for a in weak_weights:
            for c in color_weights:
                weight = a+c+k*(b+p)
                c1 += copies*weight
                c3 += copies*weight**3
    assert sp.expand(c1) == sp.expand(c3) == 0


def test_group_character_and_spin_bordism():
    data = result()["connected_global_anomaly"]
    x,y,l,t = sp.symbols("x y l t")
    c = sp.Poly((1+t*x)*(1+t*(l-x))*(1+t*y)*(1+t*(l-y)),t)
    assert sp.expand(c.nth(3)-l*c.nth(2)+l**3) == 0
    a, b = map(sp.Matrix, (data["incoming_d2"],data["outgoing_d2"]))
    assert b*a == sp.zeros(1,4)
    assert a.rank()+b.rank() == 3
    for _, spin, color, k, _ in FAMILY:
        assert (k + (spin == 4)) % 2 == 0
        assert (k - {1:0,-3:-1,3:1}[color]) % 3 == 0
        assert (k+2*k) % 3 == 0


def test_chiral_branching_and_electroweak_clifford_coupling():
    light = result()["light_chiral_matter_color_weak_sixY_per_family"]
    assert Counter(map(tuple,light)) == Counter([(3,2,1),(1,2,-3),(-3,1,-4),(-3,1,2),(1,1,6),(1,1,0)])
    # Spin(5) spinor as exterior algebra on two generators in order 1,e1,e2,e12.
    c1 = sp.zeros(4)
    c1[1,0] = c1[3,2] = 1
    c2 = sp.zeros(4)
    c2[2,0], c2[3,1] = 1, -1
    for gamma, target in (([c1,c2],3), ([c1.T,c2.T],0)):
        assert sp.Matrix([[g[target,j] for j in (1,2)] for g in gamma]).rank() == 2


def test_new_higgs_slice_and_eaten_null_directions():
    data = result()["rigid_Higgs_rank"]
    assert data["adjoint_plus_new_holomorphic_Hessian_rank_out_of_22"] == 14
    assert data["broken_generator_count"] == 8
    assert sp.Matrix([[-1,3,3],[0,0,6]]).nullspace() == [sp.Matrix([3,1,0])]
    assert data["surviving_six_Y_coefficients_on_W_k_p"] == [3,1,0]


def test_full_holomorphic_hessian_with_off_diagonal_higgs_fluctuations():
    # Use sp4 matrices. Exterior square of the 4 is vector 5 plus a
    # trivial coordinate on which the Lie algebra acts by zero.
    unit = sp.eye(4)
    omega = sp.zeros(4)
    omega[:2,2:] = sp.eye(2)
    omega[2:,:2] = -sp.eye(2)
    spin = sp.diag(-1,0,1,0)
    shifted = spin + unit
    plus,minus = unit[:,0], -unit[:,2]
    assert (minus.T*omega*plus)[0] == 1
    planes = tuple(combinations(range(4),2))

    def wedge(matrix):
        return sp.Matrix([[
            matrix[a,i]*int(b==j) - matrix[b,i]*int(a==j)
            + int(a==i)*matrix[b,j] - int(b==i)*matrix[a,j]
            for i,j in planes] for a,b in planes])

    adj = []
    for a in range(4):
        for b in range(a,4):
            symmetric = sp.zeros(4)
            symmetric[a,b] = symmetric[b,a] = 1
            adj.append(omega*symmetric)
    v0 = wedge(spin)
    hessian = sp.zeros(22)
    for i, left in enumerate(adj):
        for j, right in enumerate(adj):
            r = wedge(right)
            d_grad = -r + v0**2*r + v0*r*v0 + r*v0**2
            # When both external spinors are in the selected eigenspaces,
            # only the ordering with the undifferentiated shifted T in the
            # middle contributes to the cubic Higgs alignment Hessian.
            alignment = minus.T*omega*(left*shifted*right+right*shifted*left)*plus
            hessian[i,j] = sp.trace(wedge(left)*d_grad)+alignment[0]
        plus_cross = minus.T*omega*left*shifted**2
        minus_cross = omega*shifted**2*left*plus
        hessian[i,10:14] = plus_cross
        hessian[10:14,i] = plus_cross.T
        hessian[14:18,i] = minus_cross
        hessian[i,14:18] = minus_cross.T
    spinor_mass = omega*shifted**3
    hessian[14:18,10:14] = spinor_mass
    hessian[10:14,14:18] = spinor_mass.T
    driver = (minus.T*omega).row_join((omega*plus).T)
    hessian[18,10:18] = driver
    hessian[10:18,18] = driver.T
    hessian[19:,19:] = sp.Matrix([[0,0,1],[0,0,1],[1,1,0]])
    assert hessian == hessian.T
    assert hessian.rank() == result()["rigid_Higgs_rank"]["adjoint_plus_new_holomorphic_Hessian_rank_out_of_22"]
