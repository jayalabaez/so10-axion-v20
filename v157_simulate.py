"""Regenerate the expensive V157 numerical trace in a single BLAS thread."""

import argparse
import json
import os
from math import exp, log1p
from pathlib import Path

if __name__=="__main__":
    for key in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS"):
        os.environ[key] = "1"

import susy_v156_inflation_and_flavor_audit as previous
import v157_lattice as lattice
import v157_transfer as transfer


ROOT = Path(__file__).resolve().parent
TRACE = ROOT/"SUSY_V157_LATTICE_TRACE.json"
PARENT = "9780dd02052b1ae007696f0d46a5687e3d6f9dac38865406262c1b6d1635395d"
common = previous.common
OFFSETS = [0,80,90,100,105,110,115,120,125,130,135,140]


def inputs():
    parent = common.load_bound(previous.OUT_JSON,PARENT)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name)!=digest:
            raise ValueError("changed V156 input "+name)
    if (previous.render_markdown(parent)!=previous.OUT_MD.read_text(encoding="utf-8")
            or previous.render_figure(parent)!=previous.OUT_SVG.read_text(encoding="utf-8")):
        raise ValueError("changed V156 report")
    previous.inputs()
    return parent


def window(start,end,gamma):
    efolds = end["efolds"]-start["efolds"]
    loss = end["loss"]-start["loss"]
    # Use the integrated continuity equation instead of a difference of
    # two similar floating-point energies to extract the averaged pressure.
    w = -1-log1p(-loss/start["energy"])/(3*efolds)
    elapsed = end["s"]-start["s"]
    sourced = end["radiation"]-start["radiation"]*exp(-4*efolds)
    return dict(duration=elapsed,efolds=efolds,w=w,loss=loss,bath_gain=sourced,
                dust_ratio=sourced/(gamma*elapsed*start["energy"]))


def integrity(rows,gamma):
    drift = max(abs((s["energy"]-rows[0]["energy"])+s["loss"]) for s in rows)
    for s in rows[1:]:
        # Radiation is bounded by putting all emission at either endpoint.
        source = 2*gamma*s["integrated_K"]
        if not (1-4*s["efolds"]-1.e-9)*source<=s["radiation"]<=source*(1+1.e-9):
            raise ArithmeticError("radiation balance failed")
    return drift


def trial(parent,n=16,b=.002,rtol=2.e-12,extra=0.,at=.16,**options):
    box = lattice.Box(parent,n,b)
    rows,state = box.approach(box.initial(**options),rtol,extra,at)
    mid = rows[-2]
    deficit = 1-box.model.shape(mid["mean"])[0]**2
    out = dict(n=n,fundamental=b,rtol=rtol,options=options,extra=extra,match_u=at,
               early=rows,deficit=deficit,delay_estimate=lattice.delay(deficit),
               drift=integrity(rows,box.gamma),leg=window(rows[1],rows[-1],box.gamma))
    return out,state


def simulate(parent):
    spectrum = transfer.bands()
    hard = spectrum[-1]["short"]
    controls = dict(unseeded=dict(amp=0.),half=dict(amp=.5),coarse={},
                    tighter=dict(rtol=5.e-13),second=dict(seed=314),
                    larger=dict(n=30,b=.001),wider=dict(n=24,hi=.020),
                    proxy16=dict(extra=hard),proxy20=dict(extra=hard,at=.20))
    runs = {k:trial(parent,**v)[0] for k,v in controls.items()}
    main,state = trial(parent,n=24)
    runs["reference"] = main
    early = main["early"]
    if max(v["drift"] for v in runs.values())>2.e-11:
        raise ArithmeticError("early energy drift")
    pulses = []
    for n,tol in ((24,2.e-11),(48,2.e-11),(64,2.e-11)):
        box = lattice.Box(parent,n)
        rows = box.pulse(state,early[-1]["s"],OFFSETS,tol)
        drift = integrity(early+rows,box.gamma)
        if drift>1.e-10:
            raise ArithmeticError("pulse drift")
        pulses.append(dict(n=n,rtol=tol,drift=drift,rows=rows,
                           first_to_end=window(early[1],rows[-1],box.gamma),
                           pulse=window(rows[3],rows[-1],box.gamma)))
    # Probe the loss of spatial resolution independently of the earlier
    # averages. Never extend the integrated history using this tail.
    late = []
    for n in (24,32):
        box = lattice.Box(parent,n)
        rows = box.pulse(state,early[-1]["s"],[0,140,160,180,200,220,240,260],2.e-11)
        drift = integrity(early+rows,box.gamma)
        if drift>1.e-10:
            raise ArithmeticError("late pulse energy drift")
        late.append(dict(n=n,rtol=2.e-11,drift=drift,rows=rows))
    paths = [Path(p.__file__) for p in (lattice,transfer)]+[Path(__file__)]
    result = dict(version="V157",schema="v157_lattice_trace_v1",parent_core_sha256=PARENT,
                  sources={p.name:common.file_sha(p) for p in paths},
                  runs=runs,pulses=pulses,late=late,spectrum=spectrum,offsets=OFFSETS)
    result["core_sha256"] = common.canonical_sha(result)
    return result


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    trace = simulate(inputs())
    if args.write:
        TRACE.write_text(json.dumps(trace,sort_keys=True,indent=2)+"\n",encoding="utf-8",newline="\n")
    print(trace["core_sha256"])
