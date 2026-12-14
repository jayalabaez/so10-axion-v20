"""V158. Low-scale parity flavor and the gravitational cost of matching."""

import argparse
import json
from math import log10
from pathlib import Path

from scipy.optimize import brentq

import susy_v157_nonlinear_return_and_wall_audit as previous
import v155_thresholds
import v158_jet
import v158_matching as matching
import v158_spectrum as spectrum
import v158_threshold
import v158_vacuum


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V158_PARITY_FLAVOR_VACUUM_AUDIT"
OUT_JSON = ROOT/(STEM+".json")
OUT_MD = ROOT/(STEM+".md")
OUT_SVG = ROOT/(STEM+".svg")
PARENT = "3bc49c5fd2d8f7ead324821885b2281abd3bc9f19caeb27e3020177b342a737c"
common = previous.common


def inputs():
    v157 = common.load_bound(previous.OUT_JSON,PARENT)
    for name,sha in v157["artifact_hashes"].items():
        if common.file_sha(ROOT/name)!=sha:
            raise ValueError("changed V157 input "+name)
    if (previous.render_markdown(v157)!=previous.OUT_MD.read_text(encoding="utf-8")
            or previous.render_figure(v157)!=previous.OUT_SVG.read_text(encoding="utf-8")):
        raise ValueError("changed V157 report")
    previous.checked_trace()
    v156 = previous.sim.inputs()
    v155,_,data = previous.sim.previous.inputs()
    return v157,v156,v155,data


def build_report():
    parent,v156,v155,data = inputs()
    v = spectrum.audit(v156)
    bath = v155_thresholds.Bath(v155_thresholds.Spectrum(data))
    central = v["central"]
    eq = brentq(lambda t:bath.eos(t)[0]*t**4-float(central["energy_GeV4"]),100.,1000.)
    if (not all(0<c["mixed_over_radiation"]<.11 and c["gap_GeV4"]>0 for c in v["cases"][:4])
            or not all(c["gap_GeV4"]<0 for c in v["cases"][4:6])
            or not v["mass_scan"][2]["energy_GeV4"]<v["radiation_GeV4"]<v["mass_scan"][3]["energy_GeV4"]):
        raise ArithmeticError("review branch ordering or threshold")
    mods = (v158_jet,v158_vacuum,v158_threshold,matching,spectrum)
    paths = [Path(__file__)]+[Path(p.__file__) for p in mods]
    paths += [ROOT/("test_"+p.name) for p in paths]
    report = v158_vacuum.ref.printable(dict(
        version="V158",schema="susy_v158_parity_flavor_v1",parent_core_sha256=PARENT,
        gate_ledger=parent["gate_ledger"],vacuum=v,selection=matching.selection(),
        running=matching.running(v),neutrinos=matching.neutrinos(v,v156),
        matching=matching.heavy(v,parent),equality_temperature_GeV=eq,
        portal_lifetime_reference_s=v155["wall_alternative"]["benchmarks"][1]["late"]["lifetime_light_s"],
        energy_over_plateau=central["energy_GeV4"]/v["plateau_GeV4"],
        artifact_hashes={p.name:common.file_sha(p) for p in paths},
        terminal_decision=dict(parity_trial_permits_portal=True,dirac_fit_representable=True,
            mixed_lowest_of_tested_central_branches=True,retained_curvature_positive=True,
            early_energy_test_passes=True,full_microscopic_matching=False,late_energy_protected=False,
            cosmological_selection=False,finite_symmetry_certified=False,complete_spectrum=False,
            reheating_established=False,global_minimum_established=False,closed_gates=[])))
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_figure(report):
    v = report["vacuum"]
    rad = v["radiation_GeV4"]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="510" viewBox="0 0 1120 510">',
           '<title>Competition between flavor vacua and sensitivity to the mediator scale</title>',
           '<rect width="1120" height="510" fill="#f8faf9"/>',
           '<g font-family="Arial, sans-serif" font-size="16" fill="#18364b">',
           '<text x="35" y="47" font-size="27" font-weight="bold">The mediator changes which flavor vacuum is favored</text>',
           '<text x="35" y="80">The three vacua are compared at fixed gravitational coefficients. The mass scan holds the tree interaction fixed.</text>',
           '<text x="35" y="129" font-size="19" font-weight="bold">Energy density in 10¹² GeV⁴</text>',
           '<text x="590" y="129" font-size="19" font-weight="bold">Mixed vacuum relative to 1 TeV radiation</text>']
    for i,(case,name) in enumerate(((1,"Selected"),(4,"Universal"),(5,"Reversed"))):
        y = 170+88*i
        out.append(f'<text x="35" y="{y+17}">{name}</text>')
        for j,row in enumerate(v["cases"][case]["branches"]):
            val = row["energy_GeV4"]/1.e12
            color = ["#087965","#4e7196","#95aec3"][j]
            out.extend([f'<rect x="124" y="{y-13+22*j}" width="{val*75:.2f}" height="15" fill="{color}"/>',
                        f'<text x="{132+val*75:.2f}" y="{y+22*j}" font-size="14">{val:.3f}</text>'])
    for x,label,color in ((35,"Mixed","#087965"),(155,"Positive T","#4e7196"),(303,"Negative T","#95aec3")):
        out.append(f'<rect x="{x}" y="427" width="14" height="14" fill="{color}"/><text x="{x+21}" y="440">{label}</text>')
    def xp(v):
        return 647+(3+log10(v))*135
    def yp(v):
        return 398-(1.2+log10(v))*43
    for power in range(-1,5):
        y = yp(10**power)
        color = "#a04c28" if power==0 else "#cad9de"
        out.append(f'<path d="M647 {y:.2f} H1052" stroke="{color}"/>')
        out.append(f'<text x="636" y="{y+5:.2f}" text-anchor="end" font-size="14">{10**power:g}</text>')
    for step in (.001,.01,.1,1.):
        out.append(f'<text x="{xp(step):.1f}" y="412" text-anchor="middle">{step:g}</text>')
    pts = [(xp(c["heavy_ratio"]),yp(c["energy_GeV4"]/rad)) for c in v["mass_scan"]]
    line = " ".join(f"{x:.1f},{y:.1f}" for x,y in pts)
    out.append(f'<polyline points="{line}" stroke="#415c74" stroke-width="2" fill="none"/>')
    for x,y in pts:
        color = "#087965" if y>yp(1) else "#a04c28"
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{color}"/>')
    out += ['<text x="850" y="442" text-anchor="middle">Mediator mass / M, both axes logarithmic</text>',
            '<text x="35" y="482" fill="#475f73">Lower energy is favored locally. The horizontal orange line marks the early radiation allowance.</text>',
            '</g></svg>']
    return "\n".join(out)+"\n"

def render_markdown(report):
    v = report["vacuum"]
    c = v["central"]
    vev = c["vevs_GeV"]
    mat = report["matching"]
    low,high = mat["rows"]
    nu = report["neutrinos"]
    a,b = report["running"]["high"]
    labels = ("Before light loop","Central","Q=5 TeV","Q=20 TeV","Universal","Reversed","Zero common term")
    cases = "\n".join(
        f'| {label} | '+" | ".join(f'{br["energy_GeV4"]/1.e12:.6f}' for br in case["branches"])+
        f' | {case["gap_GeV4"]/1.e12:+.6f} |'
        for label,case in zip(labels,v["cases"],strict=True))
    scan = "\n".join(f'| {p["heavy_ratio"]:.4g} | {p["heavy_ratio"]/2:.4g} | '
                     f'{p["energy_GeV4"]:.5g} | {p["energy_GeV4"]/v["radiation_GeV4"]:.5g} |'
                     for p in v["mass_scan"])
    return f"""# V158. Can flavor breaking fit the cold vacuum?

**A parity model removes the large heavy-pair contribution in [V157](SUSY_V157_NONLINEAR_RETURN_AND_WALL_AUDIT.md).** In the selected trial, the vacuum that allows three-family mixing is lower than the two tested sign-preserving alternatives. Its {c["positive"]} retained real scalar directions are positive. The net energy is {c["energy_GeV4"]:.5g} GeV⁴, or {v["cases"][1]["mixed_over_radiation"]:.2%} of the radiation density at 1 TeV. No gravitational cancellation coefficient was refitted.

**The remaining positive energy still spoils a late radiation history.** In the [V155 reference bath](SUSY_V155_COLD_REHEATING_AUDIT.md), the same density occurs at about {report["equality_temperature_GeV"]:.1f} GeV. This is a density comparison with a constant vacuum term, without new thermal species or thermal shifts. The selected trial therefore addresses an early consistency test only. Neither a realistic vacuum energy nor a physical selection history follows. G1–G8 stay open.

![Flavor branches and mediator masses]({OUT_SVG.name})

## Why change the symmetry?

The V155 wall used a continuous U(1) with a charge-two condensate S. A simple completion of its interaction is W=L Y Z + a Y X A + b Z S₋ A, where L is the heavy mass. Eliminating the pair gives −ab S₋ X A²/L. Keeping the old h=0.6 requires |ab|=0.3 L/|S₋|. Even the larger second-pair allowance in V157, |S₋|≈{mat["v155_max_vev_GeV"]:.4g} GeV, needs |ab|≥{mat["old_product_for_h"]:.3f} for L≥2√f. Unit or smaller individual couplings give h≤{mat["old_max_h_if_unit"]:.4f}. This test assumes one heavy pair and that mass ordering.

Instead impose the sign directly on the projected wall. Remove the V155 flavor vector, its heavy pair and associated spectators. Replace the [V156 breaking sector](SUSY_V156_INFLATION_AND_FLAVOR_AUDIT.md) with four singlets C,T,D,E. No new continuous gauge symmetry is assumed. E here denotes a driver and Eₑ denotes the electron singlet. The sign of the first two lepton families is odd, the third even, including the neutrino conjugates. The old singlets A,B are odd. Quarks, X, the Higgs fields and the older gravitational fields are even.

| Fields | Parity | Scalar normal weight | Auxiliary charge mod 6 |
| --- | --- | --- | --- |
| C, T | odd, even | 0, 0 | −1, −1 |
| D, E | even, odd | 2, 2 | 2, 2 |
| A, B | odd, odd | 0, 2 | 0, 0 |
| Heavy Y, Z | odd, odd | 0, 2 | 1, −1 |
| Light neutrino conjugates | family sign | 1 | 1 |
| Coefficients η, ρ | even | 0 | −1, −2 |

Use η=3×10⁻¹³ and ρ=u²/M² with u=10⁴ GeV and M={v["M_GeV"]:.6g} GeV. The weight-two superpotential contains

    W_new = λ D(C² + T² − u²) + κ E C (T + η M)
    W_old ⊃ f X + 0.6 X A²/2 + 2√f A B + (5/M) A Eₑ (Lτ · H_d).

The original X term is counted once. The parity permits the singlet decay operator and h X A² directly. The V155 light lifetime of {report["portal_lifetime_reference_s"]:.4g} s is a reference using its original spectrum. The cold branch has A=B=0. No updated decay network is inferred.

Integer representatives +1,−1 on each of (A,B), (C,E), (Z,Y), opposite charges on the first two lepton families and opposite charges on each heavy neutrino pair cancel the computed perturbative charge traces. The interactions preserve the sign of these representatives. The mod-six rule is a spurion selection, with mixed charge sum Σ z r_fermion²=2 on the added singlets. The tests do not prove a discrete gauge completion. See the [discrete anomaly analysis](https://arxiv.org/abs/0805.0207). If the sign is global, the two signs of the mixed solution can give physical domain walls after symmetry restoration, a known [flavor cosmology issue](https://arxiv.org/abs/2009.01903).

The rule excludes bare B, X A, B H_u H_d and X C². It still permits P A², Y P C, N_wall B D C T with suitable mass factors, and B C ηρ². Their coefficients are set to zero in this calculation. This leaves a genuine matching problem. The old h, η, the scale u, the portal strength and the assumed Dirac lepton number are inputs.

## Branches and mixing

At vanishing soft terms, F_D=F_E=0 gives C²+T²=u² and C(T+ηM)=0. Since 0<ηM<u there are four real roots with D=E=0. The two mixed roots are related by the sign. The other roots have C=0 and T=±u. The dressed central solution gives C={vev["C"]:.5f}, T={vev["T"]:.5f}, D={vev["D"]:.5f} and E={vev["E"]:.5g}, all in GeV.

For a tree-level origin of the Dirac operators, add three neutral heavy pairs Rᵢ,R̄ᵢ of normal weight one with the sign of family i and auxiliary charge zero. With the same gauge dressings as the old neutrino tensor, take

    Wν = Σᵢ [(Lᵢ · H_u) Rᵢ + M Rᵢ R̄ᵢ] + Σᵢⱼ R̄ᵢ gᵢⱼ Fᵢⱼ Nⱼᶜ,
    Fᵢⱼ = T for equal signs, C otherwise.

Elimination gives −B with Bᵢⱼ=gᵢⱼ Fᵢⱼ/M and light kinetic matrix 1+B†B. For target Y=U_PMNS* diag(yᵢ), choose B=−Y diag[(1−yᵢ²)^(−1/2)]. Normalizing the right-handed fields recovers Y. The largest magnitudes of the same-sign and opposite-sign coefficients are {nu["magnitudes"][0]:.5f} and {nu["magnitudes"][1]:.5f}. The largest kinetic change is {nu["kinetic_change"]:.4g}. The JSON gives the complex coupling matrix. It fits the V156 inputs in a diagonal charged-lepton basis. It makes no independent neutrino prediction. Thresholds from this separate ultraviolet example are assumed matched into the low-energy data.

The isolated one-loop equations are 16π² dλ/dln Q=λ(12λ²+2κ²) and 16π² dκ/dln Q=κ(8λ²+3κ²), from the chiral cubic tensors. Starting from λ=0.30 and κ=0.40 at u gives {a:.5f} and {b:.5f} at M. This checks just the two self-couplings. Additional heavy interactions and running above M are outside the test.

## Matching a difference in the kinetic terms

Use the first [V147 logarithm](SUSY_V147_KAHLER_SYMMETRY_AND_STABILITY_AUDIT.md). In physical units add to its matter current

    J_light = Σᵢ |Lᵢ|² (1+dᵢ |X|²/M²),       L=(C,T,D,E).

Choose a common coefficient −1. The superpotential H Y Z + g Y X C with canonical heavy fields gives Y=0, Z=−g X C/H at tree level. Substitution adds |g X C/H|². This gives d_C=−0.75 when g M/H=1/2. The other three coefficients remain −1. A positive increment reduces the leading soft cost −dᵢ f² |Lᵢ|²/M² on the mixed branch. The common coefficient is assumed. The splitting has an explicit exchange mechanism.

### A necessary loop check

Compare H=M and H=10⁻³ M at fixed g M/H. In a rigid background with vanishing light masses for heavy matching, put q=|g X/H|² and s=H²(1+q). Rotate Z,C into a massive and a light combination. The two real blocks have the same eigenvalues as

    [ s    b_h   b_l ]
    [ b_h   s     0  ]    b_l=g f/√(1+q),    b_h=√q b_l.
    [ b_l   0     0  ]

Only the two heavy eigenvalues enter the threshold. The approximate light entry has lost its low-energy stabilizing terms and is excluded here. Use Φ(x)=x²[ln(x/H²)−3/2]. The heavy contribution is [Φ(x₁)+Φ(x₂)−2Φ(s)]/(32π²). The leading term is g² f²[ln(1+q)−1/(1+q)]/(16π²). This uses the [one-loop potential](https://arxiv.org/abs/hep-ph/0111209) and its [chiral kinetic interpretation](https://arxiv.org/abs/1205.3492).

At X=0 the leading term of the lighter example is {low["raw_GeV4"]:.5g} GeV⁴. We match the constant X wave function there, with ΔZ=g²/(16π²). At this order f_bare=√(1+ΔZ) f, with the other X couplings canonically matched as well. This convention keeps the old low-energy normalizations. It requires correlated matching of the bare parameters. With bare inputs held fixed the raw term is large. There is no new field-independent vacuum subtraction.

The remaining leading correction is implemented inside the current as

    ΔJ_X = −[g²/(16π²)] [(1+q) ln(1+q)−q]/(g/H)².

Its mixed X derivative is −[g²/(16π²)] [ln(1+q)+q/(1+q)]. Direct diagonalization of the two heavy modes checks the field-dependent difference at the old X expectation. The remaining higher-order term at X=0 is about {low["higher_F_at_zero_GeV4"]:.4g} GeV⁴ in this approximation. It is omitted from the stationary solve. Other higher-loop terms are unknown.

At H=M the retained term alone is {high["retained_over_bath"]:.4g} times the radiation density. At H=10⁻³ M it is {low["retained_over_bath"]:.5g} times that density. The tree interaction stays fixed while this correction scales as H². Each row below uses a fresh stationary solve. M and the original gravitational coefficients remain fixed.

| H/M | g | Mixed energy in GeV⁴ | Relative to radiation at 1 TeV |
| ---: | ---: | ---: | ---: |
{scan}

## Joint vacuum and competing branches

Freeze the [V150](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) continuous volume coefficients at {v["wall"]:.8g} and {v["bulk"]:.8g}. Retain the V149 winding diagram and the V157 first-order response to the messenger spurion at fixed visible fields. Solve with the logarithmic [supergravity potential](https://arxiv.org/abs/hep-ph/9707209) using the complete X–flavor metric in this truncation. For J the full matter current, the first-log matter term uses the inverse of ∂∂̄ J. Its X Schur complement is

    1 + ΔJ_X,XX̄ + Σᵢ (dᵢ/M²) |Lᵢ|² / (1+dᵢ |X|²/M²).

The code tests positivity of both logarithm arguments, this complement and the kinetic metric. It solves 23 real equations at 98-digit working precision. Reality makes the imaginary gradients vanish on this branch. The two canonically normalized curvature blocks include 17 old coordinates and C,T,D,E,A,B. The old frozen loop prescription for A,B is kept at zero background, with their tree fluctuations restored. Another 30 hidden transverse modes are checked using derivatives of the same energy. The lightest retained mass is {c["lightest_GeV"]:.3f} GeV. The full visible Hessian and heavy mediator fields are outside this count.

For the four light fields add the rigid scalar and fermion one-loop trace, using the leading diagonal soft terms −dᵢ f²/M² in the scalar squared masses. Derivatives include the variation of the eigenvectors through divided differences. This omits supergravity corrections inside the new loop, the dependence of heavy thresholds on other backgrounds and a full running and counterterm calculation. The Q variation holds input couplings fixed.

| Trial | Mixed | Positive T | Negative T | Lowest sign-preserving energy minus mixed |
| --- | ---: | ---: | ---: | ---: |
{cases}

All entries are in 10¹² GeV⁴. The first row retains heavy matching and omits the light loop. Central uses Q=10 TeV. Universal removes the mediator, reversed assigns its kinetic increment to T instead of C, and zero common term keeps only the positive increment. The positive central gap survives the scale variation. The controls show that the ordering depends on the kinetic coefficients. The sign-related negative C partner remains degenerate. No global search, tunneling rate or cosmological selection is implied.

## What remains

The central shift is {report["energy_over_plateau"]:.4g} of the assumed inflation plateau. The old 44-fold negative shift is absent in this different action. The new constant still dominates a cooling bath below the quoted equality scale. No compact flux sector, complete action for the finite symmetry, radiatively protected late energy or reheating solution has been found. A decisive follow-up is to match the remaining allowed wall couplings and the local energy together, and test whether finite-temperature evolution populates the mixed branch without unacceptable defects or relics.

Run `python -B susy_v158_parity_flavor_vacuum_audit.py --write` to regenerate the [data]({OUT_JSON.name}) and figure. The calculations use the checked-in Python dependencies.

Certificate SHA-256 core `{report["core_sha256"]}`.
"""

if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    report = build_report()
    if args.write:
        OUT_JSON.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n",encoding="utf-8",newline="\n")
        OUT_MD.write_text(render_markdown(report),encoding="utf-8",newline="\n")
        OUT_SVG.write_text(render_figure(report),encoding="utf-8",newline="\n")
    print(json.dumps({"version":report["version"],"core_sha256":report["core_sha256"],
                      "closed_gates":report["terminal_decision"]["closed_gates"]}))
