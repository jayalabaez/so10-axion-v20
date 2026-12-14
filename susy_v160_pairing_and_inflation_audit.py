"""V160. Non-universal pairing, the neutrino determinant and inflationary domain tests."""

import argparse
import json
from math import log10
from pathlib import Path

import susy_v159_shift_and_flavor_selection_audit as previous
import v160_geometry as geometry
import v160_inflation as inflation
import v160_mediators as mediators
import v160_pairing as pairing
import v160_visible as visible


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V160_PAIRING_AND_INFLATION_AUDIT"
OUT_JSON = ROOT/(STEM+".json")
OUT_MD = ROOT/(STEM+".md")
OUT_SVG = ROOT/(STEM+".svg")
PARENT = "082a0bf9a1f4baef368f2e064baba8fc288a011d194b9a5274e4d0ab63902723"
common = previous.common


def inputs():
    parent = common.load_bound(previous.OUT_JSON,PARENT)
    for name,sha in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name)!=sha:
            raise ValueError("changed V159 component "+name)
    if (previous.render_markdown(parent)!=previous.OUT_MD.read_text(encoding="utf-8")
            or previous.render_figure(parent)!=previous.OUT_SVG.read_text(encoding="utf-8")):
        raise ValueError("changed V159 document")
    return parent,*previous.inputs()


def build_report():
    v159,v158,v156,data = inputs()
    p = pairing.audit()
    rules = mediators.certificate(p)
    portal = visible.audit(v159,v158,v156,data)
    d = inflation.audit(v156,v159,v158)
    walls = geometry.geometry(v159,v158,d)
    if (p["positive"]!=76 or p["cases"]["ratio"]["supertrace4_GeV4"]<=0
            or not all(x<0 for x in rules["required_weighted_k"])
            or portal["lower_bound_GeV4"]<=0 or portal["over_Lambda"]<1.e30
            or not 0<d["radius_at_start"]<1 or d["late_efolds_left"]>1.e-6):
        raise ArithmeticError("review V160 conclusions")
    modules = (geometry,inflation,mediators,pairing,visible)
    paths = [Path(__file__)]+[Path(p.__file__) for p in modules]
    paths += [ROOT/("test_"+p.name) for p in paths]
    report = previous.previous.v158_vacuum.ref.printable(dict(
        version="V160",schema="susy_v160_pairing_inflation_v1",
        parent_core_sha256=PARENT,gate_ledger=v159["gate_ledger"],
        artifact_hashes={p.name:common.file_sha(p) for p in paths},
        pairing=p,mediators=rules,portal=portal,inflation=d,domains=walls,
        reference_Lambda_GeV4=v159["comparison"]["Lambda_reference_GeV4"],
        previous_threshold_GeV4=v159["gravity"]["trial"]["values"][1]["shift_GeV4"],
        terminal_decision=dict(isolated_pairing_solution=True,local_curvature_positive=True,
            mediator_class_excluded=True,portal_obstruction_in_projection=True,
            absolute_energy_protected=False,matching_derived_from_symmetry=False,
            cosmological_sign_selected=False,inflation_and_reheating_verified=False,
            all_quantum_corrections=False,global_vacuum_verified=False,closed_gates=[])))
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_figure(report):
    ref = report["domains"][2]
    cases = report["pairing"]["cases"]
    points = [("V159 flavor sector",abs(report["previous_threshold_GeV4"])),
              ("V160 weight ratio",abs(cases["ratio"]["thresholds_GeV4"][1])),
              ("Neutrino contribution",abs(report["portal"]["cases"][0]["thresholds_GeV4"][1])),
              ("Dark energy reference",report["reference_Lambda_GeV4"])]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="550" viewBox="0 0 1160 550">',
           '<title>V160 energy scales and conditional domain clearance</title>',
           '<desc>Three separate energy terms and a reference density on a log scale. '
           'A delayed transition leaves fewer sampled centers in a single region.</desc>',
           '<rect width="1160" height="550" fill="#f7faf9"/>',
           '<g font-family="Arial, sans-serif" fill="#173247" font-size="16">',
           '<text x="36" y="48" font-size="28" font-weight="bold">What still limits the V160 vacuum?</text>',
           '<text x="36" y="83">The energy test and the inflation test use different assumptions. Each panel shows a separate calculation.</text>',
           '<path d="M588 120 V467" stroke="#cddadf"/>',
           '<text x="36" y="141" font-size="20" font-weight="bold">Energy density magnitudes in GeV⁴</text>',
           '<text x="36" y="170">Separate contributions at 10 TeV and a reference scale</text>',
           '<text x="622" y="141" font-size="20" font-weight="bold">Hubble regions clear of a sign change</text>',
           '<text x="622" y="170">Frozen 48³ field at μt = 12, with different start times</text>']
    def xpos(power):
        return 237+4.8*(power+50)
    for power in range(-50,11,10):
        x = xpos(power)
        out += [f'<path d="M{x} 195 V410" stroke="#dae4e5"/>',
                f'<text x="{x}" y="436" text-anchor="middle">{power}</text>']
    for i,(name,value) in enumerate(points):
        y = 215+56*i
        color = "#086e66" if i==3 else "#a44425"
        x = xpos(log10(value))
        anchor = "end" if x>454 else "start"
        out += [f'<text x="36" y="{y+5}">{name}</text>',
                f'<circle cx="{x:.2f}" cy="{y}" r="6" fill="{color}"/>',
                f'<text x="{x+(-12 if anchor=="end" else 12):.2f}" y="{y+5}" text-anchor="{anchor}" fill="{color}" font-weight="bold">{value:.2g}</text>']
    for i,data in enumerate(ref["radii"]):
        y = 215+i*56
        low,high = data["clear_lower"],data["clear_upper"]
        label = ["At onset","+1 e-fold","+2 e-folds","+3 e-folds"][i]
        out += [f'<text x="622" y="{y+5}">{label}</text>',
                f'<rect x="731" y="{y-11}" width="266" height="22" rx="2" fill="#dce6e6"/>',
                f'<rect x="731" y="{y-11}" width="{266*low:.2f}" height="22" fill="#146f70"/>',
                f'<rect x="{731+266*low:.2f}" y="{y-11}" width="{266*(high-low):.2f}" height="22" fill="#6ebeb3"/>',
                f'<text x="1011" y="{y+5}" font-weight="bold">{100*low:.1f}–{100*high:.1f}%</text>']
    out += ['<text x="381" y="467" text-anchor="middle">Base-10 logarithm of magnitude</text>',
            '<text x="622" y="439">Light green shows the geometric uncertainty.</text>',
            '<text x="622" y="467">The calculation omits wall motion.</text>',
            '<text x="36" y="515" fill="#445f71">The exactly paired four-multiplet contribution is zero and lies outside the log scale. Coupling to visible matter adds a new term.</text>',
            '</g></svg>']
    return "\n".join(out)+"\n"

def render_markdown(report):
    p = report["pairing"]
    bg = p["background"]
    h = p["metric"]
    port = report["portal"]
    signal = port["cases"][0]
    d = report["inflation"]
    g = d["coupling"]
    ref = report["domains"][2]
    labels = ("Unit metrics","Half and minus one","Enforce the ratio","Fit both slopes",
              "Raise D slope by 10⁻⁶","Lower C curvature coefficient by 10⁻⁶")
    table = "\n".join(
        f'| {name} | {row["block_defect_GeV2"]:.4g} | {row["supertrace4_GeV4"]:.4g} | {row["thresholds_GeV4"][1]:.5g} |'
        for name,row in zip(labels,[p["cases"][key] for key in
            ("minimal","weights_half","ratio","matched","deform_slope","deform_metric")],strict=True))
    nu = "\n".join(f'| {row["right_GeV"]:.4g} | {row["mix_GeV"]:.4g} | {row["st4_difference_GeV4"]:.5g} | '
                   f'{row["thresholds_GeV4"][1]:.5g} |' for row in port["cases"])
    def span(r):
        return f'{r["clear_lower"]:.2%}–{r["clear_upper"]:.2%}'
    coverage = "\n".join(f'| {w["n"]}³ | {w["s"]} | {w["seed"]} | {w["b"]} | {w["step"]} | {w["mean"]} | '+
                         " | ".join(span(x) for x in w["radii"])+" |" for w in report["domains"])
    dilution = "\n".join(f'| {row["kind"]} | {row["w"]:.4g} | {row["N_to_equal"]:.3f} | {row["pivot_ratio"]:.5g} |'
                         for row in d["spectator"])
    return f"""# V160. Can the flavor vacuum survive coupling to the visible theory?

**Keep the mass-pairing result. Stop using this mechanism alone as a route to a complete theory.** Independent kinetic factors allow exact equality of the boson and fermion squared-mass matrices in the four-multiplet test. The necessary coefficients are fitted to the hidden vacuum. Two simple ways of generating them fail a sign test. Even granting the fit, the [V159 neutrino interaction](SUSY_V159_SHIFT_AND_FLAVOR_SELECTION_AUDIT.md) restores a nonzero one-loop slope in the coupled projection.

Inflation can stretch an early, single-sign region. Neither the duration nor the symmetry determines the sign, and a permitted interaction can postpone the transition until almost the end. The domain calculation is conditional. All eight gates remain open.

![Energy and spatial tests]({OUT_SVG.name})

## Extending the V159 calculation

Keep W_fl = λ D(C²−u²) + κ E C T with u=10⁴ GeV, λ=0.3, κ=0.4. Keep the V159 orientation ζ=1 and its omissions, including the coefficient of ζ X C². Keep the calibrated [V150 background](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) and all frozen cancellation terms. At C=±u, D=E=T=0 both the added superpotential and its gradient vanish. Each new matter current and its first derivative vanish there too. Thus neither sign changes the old tree energy. This property uses the continuous background of V150.

Replace the universal factor by independent positive functions. The first logarithm contains the current

    J_fl = Z_C (|C|²−Re C²) + Z_T |T|² + Z_D |D|² + Z_E |E|².
    ln Z_i = ℓ_i (X n + X* n* − 2 x n₀)/F + k_i (|X|²−x²)/F².

Here F is the reduced Planck mass, n=N₀/M_wall is the dimensionless weight-minus-two wall field, and x,n₀ are the real reference expectations of X,n. The product X n has zero normal weight. Subtracting constants normalizes Z_i to one at the expansion point. This specifies local kinetic functions. It supplies no microscopic reason to choose their slopes.

### Canonical spectrum

Use the [supergravity matter response](https://arxiv.org/abs/hep-ph/9707209) of V159. Denote its *undressed* coefficients by A₀,R₀,S and the two log arguments by r,b. Let U=f+A₀ x and U_N=∂W/∂N₀ + A₀ N₀ in physical units. The neutral wall partner fluctuates in the inverse metric. Putting its auxiliary contribution to zero by hand is unnecessary.

    L₀ = (n₀ U + x U_N/M_wall)/F
    a_i = A₀ − ℓ_i L₀ − k_i x U/F²
    d_i = d₀ − k_i ρ,     d₀ = r(R₀ + A₀²/b),     ρ = (r/b)(U/F)².

The connection shift contracts the first derivative of ln Z_i with the two auxiliary sources. The remaining mass shift uses the mixed second derivative. The square of the first derivative cancels in that combination. An independent implementation inverts the six-field kinetic matrix of X,N₀,C,T,D,E and differentiates the off-shell scalar energy on real and imaginary paths.

Let a and Δ be diagonal with entries a_i and d_i. Put P=diag(1,0,0,0) in the order C,T,D,E. The symmetric matrix M has only M_CD=2λu and M_TE=κu and their transposes. In the projected action the fermion squared mass H and two canonical scalar blocks H± obey

    H = (r/b)(M−aP)²,                    H± = H + Δ ± B
    B = r [ S M + (aM+Ma)/b ] − P [ Δ + (r/b) a² ].

The two supertraces are 2 tr Δ and 4 tr(HΔ)+2 tr(Δ²)+2 tr(B²), respectively. For Δ positive semidefinite the latter can vanish only at Δ=B=0. That stronger matrix equality also suffices without a positivity assumption on Δ. Directly solving it gives

    k_i = d₀/ρ,   a_C = 0,   a_D = −b S,   a_T + a_E = −b S.

**This bypasses the universal-factor obstruction.** Setting a_T=a_C and a_E=a_D gives one explicit solution. At this point the isolated four-multiplet determinant vanishes for every subtraction scale. The new squared masses are (r/b)(2λu)² and (r/b)(κu)², with all original 68 tested directions unchanged. The {p["positive"]} retained real scalar directions are positive. The minimum mass is {p["minimum_GeV"]:.3f} GeV. This is a local quadratic statement at the specified background. Pairing at a point does not imply zero derivatives of the loop potential away from that point.

| Coefficient | Fitted value |
| --- | ---: |
| All k_i | {float(h["k"]):.13f} |
| ℓ_C = ℓ_T | {float(h["ell_C_T"]):.13f} |
| ℓ_D = ℓ_E | {float(h["ell_D_E"]):.13f} |
| ℓ_D + 2ℓ_C | {h["ratio_break"]:.8g} |

The analytic formulas define the fit. Displayed decimals are rounded. The JSON stores high-precision coefficients. As a control use slopes +1/2 and −1. Next fit only the first slope and enforce ℓ_D=−2ℓ_C, as suggested by neutral cubic weights. In the table, unit metrics use zero slopes and zero curvatures. Both controls keep k_i at its fitted value. The last two rows change one fitted coefficient at a time.

| Case | Largest block difference in GeV² | Str m⁴ in GeV⁴ | One-loop term at 10 TeV in GeV⁴ |
| --- | ---: | ---: | ---: |
{table}

The block difference is the larger Frobenius norm of H±−H. Any tiny residual at the analytic solution is numerical roundoff. The sign of a finite loop term depends on matching and scale. The table uses the [same one-loop prescription](https://arxiv.org/abs/hep-ph/0111209) as V159. The fitted solution also has d_i=0. It no longer has the positive quadratic cost used to lift the large-T direction in V159. A global stability conclusion would require the higher-order terms.

## Can heavy exchange enforce the coefficients?

The required common k_i is negative. We tested two restricted tree mechanisms in the spirit of [integrating out heavy supersymmetric multiplets](https://arxiv.org/abs/0904.0370) and [heavy-mode contributions to scalar masses](https://arxiv.org/abs/1009.0668).

* With canonical positive heavy chiral kinetic terms and holomorphic linear mixing, a diagonal light metric has Z=Σ|h_j|². Along the auxiliary direction its log curvature is (‖h‖²‖∂h‖²−|h†∂h|²)/‖h‖⁴ ≥ 0. This includes a constant unit entry. It has the wrong sign for the fitted k_i.
* For an additive massive-vector contribution to the log curvatures, write k_i^V=Σ_a c_a q_ai, allowing either sign of c_a and mixing between vectors. If the two cubic coefficients are neutral, every charge vector satisfies 2q_C+q_D=0 and q_C+q_T+q_E=0. The corresponding weighted sums of k_i^V vanish. Adding the nonnegative chiral contributions to these effective curvatures can only increase the sums. Both required sums are {report["mediators"]["required_weighted_k"][0]:.6f}.

This excludes these additive sources of the *paired* metric. Charged cubic couplings, noncanonical ultraviolet metrics, off-diagonal matter mixing or new fields can evade the argument. There is an independent problem with the orientation. For any additive charge with neutral f and a holomorphic ζ, allowing fX and neutral ζ C² also permits ζ X C², including for R charges. The V159 omission of this term is still an input.

## The visible-sector test

Use the V159 Dirac couplings at the [V150 electroweak point](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md). Compare keeping and turning off the opposite-sign neutrino entries in the *same* fixed background. Write m=m₀±m₁. The nonzero entries of m₀ are within the parity blocks and those of m₁ cross them. The signs give identical spectra. The squared Frobenius norm of m₁ is {port["odd_norm2_GeV2"]:.6g} GeV².

Use a lepton-number conserving scalar matrix in a conjugated-left basis, with parity-preserving diagonal soft blocks L and R. L includes the electroweak D shift. The off-diagonal block is proportional to m, with z=A_ν−μ cot β. This is the Dirac limit of the [sneutrino mass terms](https://arxiv.org/pdf/1304.6103#page=11). Take A_ν=0 and R=0 for the first trial. Specifically L_i=m²_Li + (g_Y²+g₂²)(v_d²−v_u²)/4 in the 174 GeV convention. V150 did not fix the singlet soft parameters.

    M_s² = [ L + m m†     z m       ]
           [ z* m†        R + m† m  ].

Count two real modes per complex scalar and four fermion degrees per Dirac mass. Subtract the determinant with m₁ set to zero. Quartic powers of m cancel exactly, and parity removes the interference traces. Hence

    ΔStr m² = 0,
    ΔStr m⁴ = 4 [ tr(L m₁ m₁†) + tr(R m₁† m₁) + |z|² ‖m₁‖² ]
             ≥ 4 λ_min(L) ‖m₁‖² = {port["lower_bound_GeV4"]:.6g} GeV⁴.

The bound assumes R positive semidefinite and uses the actual positive L of V150. It applies to this portal difference. It is **not a lower bound on the cosmological constant**. The direct calculation diagonalizes the complex matrices at 92 digits, checks the trace identity and recovers the rigid zero when L,R,z vanish.

| Common right soft mass in GeV | z in GeV | ΔStr m⁴ in GeV⁴ | ΔV₁ at 10 TeV in GeV⁴ |
| ---: | ---: | ---: | ---: |
{nu}

At the first point the fixed-parameter log-scale slope is {signal["slope_GeV4"]:.5g} GeV⁴. The finite difference at 10 TeV has magnitude {port["over_Lambda"]:.4g} times the inherited [dark-energy reference](https://arxiv.org/abs/1807.06209). The isolated flavor determinant cannot cancel this slope once it has been paired. More generally, nonnegative Δ only adds a nonnegative fourth supertrace. A field-dependent counterterm, running or a different sector could compensate the portal. None was derived here. The absolute vacuum energy remains uncalculated.

## What inflation can and cannot select

Reintegrate the [V156 trial](SUSY_V156_INFLATION_AND_FLAVOR_AUDIT.md) from φ=−9 GeV, using its conditional pivot matching. This gives {d["total"]:.5f} e-folds, including {d["pre_pivot"]:.5f} before k★=0.05 Mpc⁻¹ exits. The [V157 reheating history](SUSY_V157_NONLINEAR_RETURN_AND_WALL_AUDIT.md) remains unresolved. The duration is an input-dependent example. Every coupling used below preserves C↦−C with the accompanying parity of the other fields. With sign-symmetric initial statistics, inflation cannot favor the positive sign over the negative one.

### A geometric test

For a transition delayed by N_d e-folds from the start, the physical radius corresponding to today's Hubble radius, expressed in V159 quench units, is approximately

    μ R = (μ/H★) [k★ c_light/H_today] exp(N_d − N_pre).

Here μ=√2 λu, H★={d["H_GeV"]:.4g} GeV and H_today=67.4 km/s/Mpc. This uses a Hubble radius, not the radius of the full observable universe. At onset μ R≈{d["radius_at_start"]:.5f}. A timing change of one e-fold multiplies the radius by e. We include the very short evolution time of each tested snapshot.

Replay the V159 cold initial fields with the other symmetric ordering of the fourth-order integrator. At the selected time freeze the field in comoving coordinates. Interpolate each periodic cell trilinearly and bisect each dimension three times. In every retained subcell at least one edge has a zero. Everywhere outside those cells the interpolation has no zero. For each of 16,384 scrambled Sobol centers find the periodic distance to the nearest retained cell center. The distance to the actual interpolated zero set differs by at most half a subcell diagonal. Count a ball as definitely clear when the lower distance bound exceeds its radius, and possibly clear when the upper bound exceeds it.

| Grid | μt | Seed | Δq | Time step | Initial C/u mean | At onset | +1 e-fold | +2 e-folds | +3 e-folds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{coverage}

For the 48³ reference at μt=12 the clear fraction falls from {span(ref["radii"][0])} to {span(ref["radii"][-1])} when delaying formation by three e-folds. These are geometric bounds on sampled centers for specified fields. They exclude sampling uncertainty, field interpolation error and later wall motion. They are not probabilities for our universe. A global sign and a gauge identification also have different defect physics.

### Why freezing can fail

Independently solve the [thin spherical wall equations in de Sitter](https://arxiv.org/pdf/0811.1580#page=3). Write x=HR and let v=tanh w be inward peculiar speed. For constant H,

    dx/dN = x−v,         dw/dN = 2/x−3v,
    x² (cosh w−x sinh w) = constant.

The stationary solution has x=v=√(2/3). For zero initial peculiar velocity the dividing radius is x₀=√[2/(3√3)]={d["critical_HR"]:.7f}. Starting at 0.61 reaches the small-radius cutoff R=10/μ after {d["spheres"][2]["efolds"]:.4f} e-folds. Starting at 0.63 reaches x=2 after {d["spheres"][3]["efolds"]:.4f}. A subhorizon sphere of radius 1000/μ contracts to the cutoff within {d["spheres"][0]["efolds"]:.4g} e-folds. The cutoff avoids extrapolating the thin-wall law into the core. These are isolated spherical probes. The V159 lattice spans far less than a horizon, and the calculation does not evolve a connected network through inflation.

### Sensitivity of the fitted inflation model

The V156 pivot has extremely small inflaton enthalpy φ̇²={d["pivot_enthalpy_GeV4"]:.4g} GeV⁴. As a dilution check put the V159 barrier energy λ²u⁴ in a homogeneous spectator with constant w at the start. Compare (1+w)ρ with this pivot value after the reference pre-pivot expansion. The e-fold column is the time for that component to fall to the fixed pivot benchmark.

| Spectator assumption | w | E-folds to equality | Ratio at pivot |
| --- | ---: | ---: | ---: |
{dilution}

A persistent, frozen wall density fails this single-field consistency check if it initially carries the stated energy. A region already clear of walls need not have such a component. This estimates the contribution to the expansion rate derivative, without computing a multi-field perturbation spectrum.

Finally test a separate parity-even interaction g²(φ−v)²|C|², where v is the V156 inflaton minimum. This is a scalar stress test without a derived supersymmetric completion. In the instantaneous broken valley,

    C² = u² (1−y),       y = g²(φ−v)²/μ² < 1,
    ΔV′ = 2g²(φ−v)u²(1−y),     ΔV″ = 2g²u²(1−3y).

Requiring each change to stay below 1% of its original magnitude at the pivot gives g≤{g["one_percent_g"]:.5g} in that valley. The 1% choice is a sensitivity diagnostic. A second narrow slope interval near y=1 fails the curvature test by a large margin. On the symmetric side the broken-valley derivatives do not apply. At g={d["late_g"]:.5g}, twice the pivot restoration threshold, the origin stays stable until φ={d["late_crossing_GeV"]:.5g} GeV. Only {d["late_efolds_left"]:.4g} reference e-folds remain once it becomes unstable. That is too little expansion to dilute regions newly formed at that time. This illustrates a vulnerability to couplings allowed by parity.

## Decision

The matched kinetic functions are a constructive answer to the four-field mass problem. They do not establish a protective microscopic symmetry or a complete theory. The visible portal and the omitted ζ operators remain independent obstructions. The next useful discriminant is a **single microscopic model** that fixes the metric and compensates the portal with the visible masses retained. Without such a mechanism, refining the fitted coefficients cannot establish a protected small energy. Keep the [eight inherited gates](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) open.

Rebuild the [data]({OUT_JSON.name}) and chart with `python -B susy_v160_pairing_and_inflation_audit.py --write`. The domain bounds use the checked-in numerical environment and fixed seeds.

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
