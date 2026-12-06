"""Independent checks on the charged vacuum and its marked wall determinant."""

import json
from fractions import Fraction
from pathlib import Path

import sympy as sp

from v130_compensated_lens_operator import round_lens_xi
from v133_vacuum_equations import CHARGES, build_vacuum_equations, packet_moments


def report():
    root = Path(__file__).resolve().parent
    prefixes = ("90_EXTERNAL", "112_DIAGONAL", "116_STRATUM", "130_LENS", "132_BULK")
    files = [next(root.glob(f"SUSY_V{prefix}*.json")) for prefix in prefixes]
    return build_vacuum_equations(*(json.loads(p.read_text(encoding="utf-8")) for p in files))


def test_driver_parameter_strata():
    strata = report()["driver_limit_strata"]
    assert len(strata) == 8
    viable = []
    for flags, row in strata.items():
        if row["unbroken_abelian_dimension"] == 0 and row["doublet_matrix_rank"] == 2:
            assert row["localized_triplet_mass_nonzero"]
            assert row["nine_S_mass_rank"] == 9
            assert row["finite_stabilizer_invariant_factors"] == [2]
            viable.append(flags)
        if flags[1] == "0":
            assert "B0" not in row["nonzero_VEVs"]
            assert not row["localized_triplet_mass_nonzero"]
    assert viable == ["011", "111"]
    assert strata["101"]["finite_stabilizer_invariant_factors"] == [4]
    assert strata["001"]["unbroken_abelian_dimension"] == 1


def test_vacuum_hessian_at_exact_nonsymmetric_point():
    # P,M,B,X,Xbar solve F=0 for (A,D,C)=(3,48,1).
    vevs = sp.Matrix([1, 3, 4, 1, 1])
    charges = sp.Matrix(CHARGES)
    assert charges.T * vevs.applyfunc(lambda v: v**2) == sp.zeros(2, 1)
    modulus = 16
    assert 2*3**2*modulus**4 + 48**2*modulus**3 - 2*48**4 == 0
    products = sp.Matrix([[3,1,0,0,0], [0,16,24,0,0], [0,0,0,1,1]])
    gauge = sp.diag(*vevs) * charges
    assert gauge.rank() == 2
    assert products * gauge == sp.zeros(3, 2)
    real_charged = products.col_join(2*gauge.T)
    ranks = (real_charged.rank(), products.rank(), products.T.rank(), products.T.rank())
    assert ranks == (5, 3, 3, 3)
    assert sum(ranks) == report()["orbit"]["real_hessian_rank_out_of_16"]


def test_four_chiral_packet_has_only_mixed_polynomial_and_holomorphic_masses():
    for sign in (-1, 1):
        data = packet_moments(sign)
        weights = data["weights"]
        for powers in ((1,0), (0,1), (3,0), (2,1), (0,3)):
            assert sum(a**powers[0]*b**powers[1] for a,b in weights) == 0
        assert sum(a*b**2 for a,b in weights) == 2*sign
        for j, pair_mass in enumerate(data["mass_factors_in_pair_order"]):
            pair = weights[2*j:2*j+2]
            assert sum(b for _, b in pair) == 0
            charge = {"Phi_- B0/Mstar": -2, "B0": 2}[pair_mass]
            assert sum(a for a,_ in pair) + charge == 0


def test_sheet_eta_and_packet_match_cup_on_lifted_and_unlifted_lenses():
    for order in (2, 4, 8, 16):
        for q in range(order):
            for flux in (-2,-1,0,1,2):
                cup = Fraction(flux*q**2, order)
                for spin in (0,1):
                    def xi(charge):
                        return round_lens_xi(order, charge, spin)
                    assert (2*flux*(xi(q)-xi(0))-cup) % 1 == 0
                    for sign in (-1,1):
                        weights = [(sign,1), (sign,-1), (-sign,0), (-sign,0)]
                        packet = sum(a*flux*xi(b*q) for a,b in weights)
                        assert (packet-sign*cup) % 1 == 0


def test_source_free_lens_controls_and_continuous_filling():
    data = report()
    checks = data["holomorphic_wall_patch"]["closed_lens_checks"]
    assert any(row["raw_turns"] == "1/2" for row in checks.values())
    for row in checks.values():
        assert (Fraction(row["raw_turns"]) + Fraction(row["sheet_turns"])) % 1 == 0
    proof = data["higgs_defect_reference"]
    incoming = sp.Matrix(proof["incoming_d2_rows"])
    outgoing = sp.Matrix(proof["outgoing_d2_rows"])
    assert outgoing * incoming == sp.zeros(2,4)
    assert outgoing.rank() + incoming.rank() == proof["E2_4_1_dimension"]
