# V161. Can a common flavor symmetry protect the vacuum?

**Retire this rotation as a standalone solution to the vacuum energy problem.** It solves a narrower problem. With the measured mixing pattern used in the fit, the change in the neutral one-loop energy can be as small as 2.3265e-50 GeV⁴. That requires two new relations among soft terms. The charged tau interaction spoils both. An angular identity below excludes continuous protection in the tested class even with arbitrarily heavy singlet scalars.

The small number is the **difference when a mixing interaction is switched on**. It excludes the energy common to both settings. The matched neutral scalars have positive squared masses. The full vacuum energy and the stability of the complete quantum vacuum remain undetermined. All eight gates stay open.

![Change from switching on mixing at the same background](SUSY_V161_FLAVOR_ROTATION_AUDIT.svg)

## 1. Change the mass matrix while retaining the masses

Start from [V160](SUSY_V160_PAIRING_AND_INFLATION_AUDIT.md). Grant its fitted cancellation for C,T,D,E, with W_fl = λD(C²−u²)+κECT, u=10⁴ GeV and the same omitted operators, including ζXC². Use C=u, D=E=T=0 and zero slepton backgrounds. The new Dirac operator is bilinear in matter at fixed Higgs expectation. It leaves the old tree Hessian block intact there. This grants the previous cancellation the most favorable starting point. It does not derive its kinetic terms.

An additive odd mass in V160 increased the sum of squared masses. Instead try a rotation. The motivation is to test a [pseudo-Goldstone flavor idea](https://arxiv.org/abs/hep-ph/0505124) with more than one source of symmetry breaking, as in [collective breaking](https://arxiv.org/abs/hep-ph/0502182). The ansatz and the following determinant test are specific to this calculation.

Use P=diag(−1,−1,1), t=(0,0,1)ᵀ and Tτ=tt†. Work with conjugated left rows and a new choice of singlet basis. Put U equal to the complex conjugate of the [V156](SUSY_V156_INFLATION_AND_FLAVOR_AUDIT.md) mixing matrix. With Mν=diag(mᵢ), take m★=U Mν U†. Its left Gram matrix agrees with the rounded V159 target to 1.23e-10 in relative Frobenius norm. The masses, mixing angles and phase are inputs.

For each initial tau eigenstate j, rephase column j of U to w with t†w positive. Set θ=acos(t†w), e=(w−t cos θ)/sin θ and J=e t†−t e†. Then J³=−J and PJP=−J. Define

    V₀ = exp(−θJ) U,    m₀ = V₀ Mν V₀†,    c = α C/u,
    m(c) = exp(θ c J) m₀ exp(−θ c J),    Wν = Lᵀ [m(c)/v_u] Nᶜ H_u.

The inverse on the right makes the operator holomorphic for complex C. For real c the singular values stay fixed. Also m(−c)=P m(c) P. At α=0, tau is unmixed. At α=1, m=m★. Both settings have C=u. Setting C=0 physically would change F_D. Comparing α values tests sensitivity to a coupling, without claiming a transition between vacua or an energy splitting of the parity partners.

The [V159](SUSY_V159_SHIFT_AND_FLAVOR_SELECTION_AUDIT.md) selection permits equal-sign entries proportional to η and opposite-sign entries proportional to C/M_wall, each multiplied by a function of ζC²/u² at ζ=1. The table divides out these factors for the constant and linear terms at α=1. The nonlinear coefficients and the scale u in the series are assumed. This gives a local interaction without establishing a cutoff at M_wall.

| Initial tau state | θ in radians | Largest even coefficient | Largest odd coefficient | ΔV with original soft terms in GeV⁴ |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 1.05109 | 0.76158 | 0.089061 | 8.9388e-19 |
| 2 | 0.965254 | 0.96244 | 0.092713 | 8.3368e-19 |
| 3 | 0.856271 | 0.96872 | 0.10658 | -1.1426e-18 |

A real shift c→c+s with G=exp(θsJ), L→G⁻ᵀL and Nᶜ→G Nᶜ preserves the isolated Dirac interaction. Two tests prevent its promotion to a symmetry of this action.

* W_fl fixes C²=u². The shift changes the hidden constraint. The V160 kinetic fit does not repair the superpotential.
* The charged-lepton coupling distinguishes the tau projector. For H=m m†, the basis invariant ‖[Tτ,H]‖²_F is initially zero and ends at 3.04335e-42 GeV⁴, twice the tau-weighted variance of mᵢ². A common unitary basis change preserves this invariant. Rotating the charged sector along with the neutrinos would remove the physical change of mixing.

## 2. A cancellation with heavy scalar partners

In the [Dirac sneutrino limit](https://arxiv.org/pdf/1304.6103#page=11) use the V160 scalar mass squared matrix. Take real z=Aν−μ cot β, and denote the soft blocks by L and R. L includes the electroweak D shift from [V150](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md). For real c, H=m².

    S = [ L+H   z m ]       L = a I + (b−a) Tτ
        [ z m   R+H ]       R = b I + (a−b) Tτ   (new choice)
    a = 53486383.13 GeV²,     b = 53283197.21 GeV².

The new singlet masses complement the doublet splitting. Δ denotes subtraction of the α=0 result at fixed soft terms. ΔStr M²=0. Direct expansion gives ΔStr M⁴=4 tr[(L+R+z²I) ΔH]=0 for any common z. This cancels the explicit subtraction-scale dependence in this difference. A finite term can still survive.

### Independent determinant calculation

Write x=k² in Euclidean signature, pᵢ=|(exp(θcJ)V₀)τᵢ|², and dᵢ=(x+a+mᵢ²)(x+b+mᵢ²)−z²mᵢ². The fermion eigenvalues cancel. For the complex scalars the exact determinant ratio is

    D(x) = det(x I+S(c))/det(x I+S(0))
         = 1 + (a−b)² Σᵢ<ⱼ pᵢ pⱼ (mᵢ−mⱼ)² [(mᵢ+mⱼ)²−z²] / (dᵢ dⱼ).
    ΔV = ∫₀^∞ x log D(x) dx / (16π²).

To see this, take the unperturbed 2×2 blocks Gᵢ with diagonal entries x+a+mᵢ², x+b+mᵢ² and off-diagonal entry z mᵢ. The tau projector gives a rank-two update. Dividing out ∏ dᵢ leaves det(I+diag(b−a,a−b) Σ pᵢ Gᵢ⁻¹). Each single-state result is one because exchanging the two diagonal entries preserves dᵢ. Expanding the quadratic determinant of the weighted sum gives the displayed pair terms.

For z=0, log(1+y)≤y and dᵢ≥(x+b)² give the bound

    0 ≤ ΔV ≤ (a−b)² Var_p(mᵢ²)/(96π² b²) = 2.33538e-50 GeV⁴ at c=1.

The variance changes with the angle. For example, state 3 gives 2.36124e-50 GeV⁴ at c=7/8, above the endpoint bound. For any probability row p, the variance is at most the mean squared displacement from the midpoint of the squared-mass interval. This is bounded by (max mᵢ²−min mᵢ²)²/4. Thus **every real angle** satisfies ΔV≤2.46371e-50 GeV⁴ under exact alignment and complementary masses.

The second implementation diagonalizes the full complex matrices at 108 decimal digits and uses the [one-loop effective potential](https://arxiv.org/abs/hep-ph/0111209) with kernel s²[log(s/Q²)−3/2] for mass squared s. The Euclidean integral and this spectral sum agree within 10⁻⁷⁶ GeV⁴ for the matched checks. Numerical precision resolves cancellations inside the assumed model. It does not increase the precision of the inputs.

| With complementary masses | z in GeV | ΔV in GeV⁴ | Magnitude / reference |
| --- | ---: | ---: | ---: |
| Aν=0 | 404.248 | -1.25877e-24 | 4.9979e+22 |
| Aν=μ cot β | 0 | 2.3265e-50 | 0.00092373 |

Both rows apply to all three initial states at Q=5,10,20 TeV with parameters held fixed. The lightest matched neutral scalar mass is 7299.53 GeV. The [reference density](https://arxiv.org/abs/1807.06209) inherited from V159 is 2.5186e-47 GeV⁴. The aligned result is below it. Its sign is positive and p is mixed, so this point is not an exact zero.

For state 3, |z| reaches one reference in magnitude at 1.80907 eV, only 4.475e-12 of the original |μ cot β|. At z=0 vary Rττ alone by 10⁻¹⁰ a. The shift from switching on mixing becomes 3.0132e-26 GeV⁴. A symmetric finite difference at Q=10 TeV gives a local fractional variation of 8.358e-32 per reference. The tests also evaluate that much smaller step directly. This last sensitivity depends on the subtraction prescription.

## 3. What it costs to put the singlet scalars there

The gauge doublets and singlets are inequivalent representations. An internal linear symmetry commuting with the present gauge group cannot simply exchange them. The neutral contact X†X Nᶜ†Nᶜ can have an independent coefficient from the doublet contact. As a trial, use the V160 first-log matter response for Nᶜ with no holomorphic mass in the zero-portal limit. To obtain a soft entry d use

    ln Z = −χ (|X|²−x₀²)/M_wall²,    k=(d₀−d)/ρ,    χ=−k(M_wall/F)².

Here F is the reduced Planck mass, x₀ is the reference X and ρ,d₀ are V160's local curvature data. This requires χ≈1261.82 and 1266.64, equivalent to suppression scales M_wall/√χ near 1.4e+14 GeV. This inverts the mass formula. It does not produce a messenger theory, correlate the trilinears or forbid the omitted operators.

At α=z=0, switching R from zero to the complement changes Str M⁴ by 2 tr(R²)+4 tr(R m₀†m₀) = 1.7078e+16 GeV⁴ for state 3. The common one-loop threshold changes by -5.75419e+13 GeV⁴ at 10 TeV before any new matching counterterm. Even the neutral sector alone has Str M⁴≥2 tr L²=1.71214e+16 GeV⁴ for positive semidefinite soft blocks. The portal subtraction removes common terms like these. Other fields and the vacuum counterterm can contribute with either sign. These thresholds by themselves do not determine the cosmological constant.

## 4. Does the cancellation survive scale evolution?

Use the charged-lepton part of the [one-loop supersymmetric equations, Appendix A](https://arxiv.org/pdf/hep-ph/9510309#page=23) in the Dirac limit. The dot means d/d ln Q. Keep only the tau Yukawa among charged leptons as in V150. At alignment the flavor-dependent sources at leading order in the tiny neutrino Yukawas are

    ε = yτ²/(16π²),     Σ = m²_L3,soft + m²_E3 + m²_Hd + Aτ²,
    L̇ = 2 ε Σ Tτ,       Ṙ = 0,      ṁ = ε Tτ m,
    d(Aν,τ − Aν,12)/d ln Q = 2 ε Aτ.

Aν here denotes the trilinear coefficient divided by its row Yukawa. A common μ cot β cannot cancel different rows. At 10 TeV, yτ=0.10766 and Σ=1.290787e+08 GeV². The doublet splitting runs at 18948.3 GeV² per unit ln Q. The trilinear difference runs at -0.52332 GeV per unit ln Q. Integrating the former source from the universal boundary at 5.11145e+11 GeV reproduces the V150 splitting of -203185.91 GeV². The formal integrated trilinear difference is 4.3979 GeV if the same Dirac equations apply throughout. The local test requires no such extrapolation.

This is a necessary tangency test for the **portal part** of Str M⁴. Subtract the pure soft term at each background before taking its running. Terms proportional to Yν² in soft beta functions then enter that part at order Yν⁴ and are omitted. Universal mass shifts multiply Δ tr H=0. Universal rescalings of m multiply the initially vanishing difference. The mixed scalar block enters quadratically at z=0. This truncation does not include the running of the common energy, counterterms, extra mediators or a complete two-loop potential.

### At the target angle

Let Dτ=H★,ττ−mⱼ² and K=tr[R(m★†Tτ m★−m₀†Tτ m₀)]. Even granting ΔStr M⁴=0 at matching, differentiation gives

    d ΔStr M⁴ / d ln Q = 8 ε [(Σ+b) Dτ + K].

For any 0≤R≤r² I, the positive quadratic forms give −r² mⱼ² ≤ K ≤ r² H★,ττ. For Dτ>0 cancellation therefore requires r²≥(Σ+b)Dτ/mⱼ². For Dτ<0 it requires r²≥(Σ+b)|Dτ|/H★,ττ. This bound allows independent right orientations at the two endpoints. A mass above the bound is only a necessary condition.

| Initial state | Dτ in GeV² | Derivative for complement | Lower bound on magnitude for r≤10 TeV | Necessary r in TeV | Required cos(4φ) coefficient |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1.1123e-21 | 1.5398e-16 | 1.1904e-16 | 450.37 | 1.4744e-20 |
| 2 | 1.0374e-21 | 1.436e-16 | 1.0663e-16 | 49.925 | 8.3287e-21 |
| 3 | -1.4217e-21 | -1.9695e-16 | 8.6869e-17 | 15.261 | 3.016e-20 |

The derivative, its lower bound and the last column are in GeV⁴. Direct symmetric differences of the six scalar and three Dirac eigenvalues reproduce the derivatives. No positive semidefinite R with eigenmasses up to 10 TeV can cancel this source in any of the three assignments.

### For the entire continuous rotation

There is a stronger obstruction when the whole one-parameter family is to be protected. Fix the rotation of section 1 and allow an arbitrary constant Hermitian R, with no upper mass bound. In the rotating plane put φ=θc, d=t†m₀t=mⱼ, A=e†m₀e, q=e†m₀²e−d² and g=t†Rt−e†Re. The coefficient of cos(2φ) in the initial ΔStr M⁴ is

    −2 q [g−(a−b)].

Indeed Hττ=d²+q sin²φ and the ee entry has the opposite variation. Off-diagonal entries give first harmonics and sin(2φ). For every fitted state q≠0, so invariance forces g=a−b.

Now consider the tau derivative. The term proportional to Dτ has at most frequency two. In K, the vector m(φ)t has plane components (d−A) sin φ cos φ and d cos²φ+A sin²φ along e and t. Its transverse component is linear in sin φ. Only the two diagonal plane terms can produce cos(4φ). The coefficient in the derivative is therefore

    ε g (d−A)² = ε (a−b) (d−A)² > 0.

The last column gives this coefficient. The code checks both harmonics by a 16-point Fourier sum of the unexpanded matrix traces, including a control with complex off-diagonal R. These trigonometric polynomials have degree at most four. Constancy on any open angle interval would force the coefficients to vanish identically. The contradiction survives increasing the singlet masses. It is specific to this rotation, angle-independent soft matrices, z=0 at matching and the stated running. It leaves room for additional interactions that modify the source.

### Restoring the soft mass response

The preceding derivative isolates the portal. A potential loophole is that the two choices of angle also induce different running of the soft terms themselves. Restore this effect in the neutral scalar and Dirac supertrace at fixed Higgs background, using [equations 67–69](https://arxiv.org/pdf/hep-ph/9510309#page=23). Set fν=1/(16π²v_u²), ℓ=L−D_EW I, G=m†m and γ=m²_Hu+|Aν|². At the aligned point, add the following sources to the first calculation. The braces denote an anticommutator.

    δL̇ = fν ( {ℓ,H} + 2 m R m† + 2 γ H )
    δṘ = 2 fν ( {R,G} + 2 m† ℓ m + 2 γ G )
    δṁ = 3 fν H m.

The extra contribution to the fourth harmonic comes from 4 tr(L δL̇ + R δṘ). Its two mixed terms give 24 fν (b−a) K plus terms of frequency at most two. Other traces reduce by cyclicity to powers of H or G against a single fixed matrix and cannot supply a fourth harmonic. The neutral derivative now has coefficient

    [ε − 3 fν (a−b)] g (d−A)².

**The correction reverses the sign and leaves the obstruction in place.** Direct differentiation of the neutral trace followed by the Fourier sum gives -2.5818e-17, -1.4585e-17, -5.2814e-17 GeV⁴ for states 1, 2 and 3. At g=a−b≠0, canceling just this harmonic would require a−b=yτ² v_u²/3=115.963 GeV². The inherited splitting is 203185.9 GeV². A control with the hypothetical critical splitting recovers zero for this harmonic alone. It does not solve for the other coefficients.

This second calculation keeps the neutral mass response within the Dirac effective theory. The earlier 10 TeV endpoint inequality applies only to the subtracted portal test. Neither derivative computes the scale dependence of a physical cosmological constant. A complete test would include all charged fields, the rest of the coupled spectrum, matching, vacuum shifts and the running counterterm.

## Decision and reproducibility

Keep the finite determinant identity, the small conditional threshold and the two tests of scale evolution. **Stop tuning constant singlet masses in this branch.** A new model would need to derive the mass and trilinear relations, contribute an opposing fourth harmonic or change the rotation, and account for the common vacuum energy. A fit at one angle cannot accomplish those tasks. The hidden ζ operators, compactification, flux selection and cosmological history remain unresolved. No G1–G8 gate closes.

Regenerate the [numerical record](SUSY_V161_FLAVOR_ROTATION_AUDIT.json) and figure with `python -B susy_v161_flavor_rotation_audit.py --write`. Run `python -B -m pytest -q test_v161_orbit.py test_v161_determinant.py test_v161_running.py test_v161_symmetry.py test_susy_v161_flavor_rotation_audit.py`. Each run binds the V160 report and the source and test files. Values in the record are rounded after the high-precision calculations.

Certificate SHA-256 core `0bc62df3d84b3d76869cc5395e7b246ecf3bdda88b7a4f4eaa24f0e0ef800c4b`.
