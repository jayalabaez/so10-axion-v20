import json

import numpy as np
import pytest

import v157_simulate as sim


def test_all_trace_rows_obey_energy_and_source_balances():
    parent = sim.inputs()
    data = json.loads(sim.TRACE.read_text(encoding="utf-8"))
    gamma = parent["direct"]["nominal_width_GeV"]/sim.lattice.MASS
    assert data["core_sha256"]==sim.common.canonical_sha(data)
    assert set(data["runs"])=={"reference","coarse","half","unseeded","tighter","second",
                               "larger","wider","proxy16","proxy20"}
    for case in data["runs"].values():
        rows = case["early"]
        assert sim.integrity(rows,gamma)<2.e-11
        assert abs(rows[-2]["velocity"])<1.e-12
        assert rows[-1]["mean"]==pytest.approx(.25)
    ref = data["runs"]["reference"]["early"]
    for run in data["pulses"]+data["late"]:
        rows = run["rows"]
        assert sim.integrity(ref+rows,gamma)<1.e-10
        for row in rows:
            assert row["K"]-row["K_fluct"]==pytest.approx(64*row["velocity"]**2,abs=1.e-14)
            assert row["energy"]==pytest.approx(row["K"]+row["G"]+row["U"]+row["radiation"],abs=1.e-14)
    cases = data["runs"]
    assert abs(cases["tighter"]["leg"]["duration"]/cases["reference"]["leg"]["duration"]-1)<5.e-5
    assert abs(cases["larger"]["leg"]["duration"]/cases["reference"]["leg"]["duration"]-1)<.005
    estimate = data["spectrum"][-1]
    assert abs(estimate["short"]/data["spectrum"][0]["short"]-1)<.001
    assert max(r["wronskian"] for r in estimate["intervals"])<1.e-7
    assert estimate["intervals"][0]["energy"]==pytest.approx(ref[-2]["K"]+ref[-2]["G"],rel=.05,abs=0.)
    assert min(row["outer_K"] for row in (v["rows"][-1] for v in data["late"]))>.3


def test_replay_through_the_refined_pulse():
    trace = json.loads(sim.TRACE.read_text(encoding="utf-8"))
    parent = sim.inputs()
    case,state = sim.trial(parent,n=24)
    box = sim.lattice.Box(parent,24)
    pulse = box.pulse(state,case["early"][-1]["s"],sim.OFFSETS,2.e-11)
    original = trace["pulses"][0]["rows"]
    for field in ("mean","sigma","K_fluct"):
        np.testing.assert_allclose([row[field] for row in pulse],[row[field] for row in original],
                                   rtol=.02,atol=.0002)
