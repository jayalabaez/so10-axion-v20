# V157. What happens when the inflaton returns?

**The selected waves change the timing and spread out the return.** During the first return in the [V156 trial](SUSY_V156_INFLATION_AND_FLAVOR_AUDIT.md), the sampled kinetic energy in spatially varying motion reaches 21.5% of the initial energy. In the simulated interval after the first crossing, expansion is still dominated by potential energy. The calculation spans less than a millionth of an e-fold after that crossing. It cannot establish the late equation of state or the gravitino yield in [V155](SUSY_V155_COLD_REHEATING_AUDIT.md).

**The flavor vacuum has a separate problem.** The lighter pair fits the 1 TeV energy allowance in two restricted Kähler models. Adding the original heavy flavor pair to the calibrated gravitational action overwhelms that allowance if the old cancellation coefficients stay fixed. No gate closes.

![Return times and spatial spread](SUSY_V157_NONLINEAR_RETURN_AND_WALL_AUDIT.svg)

## Nonlinear calculation

Use the V156 field and fitted potential without refitting. Set s=mt, u=φ/v, q=k/m, P=8 and W²=V(φ)/V₀. Coordinates measure comoving distances in units 1/m with a=1 at u=0.05. Use a periodic cube and a Fourier Laplacian. Products are local on the grid, so nonlinear aliasing must be checked by refining it. Follow the spatial average of the energy in a flat expanding metric, as in [Figueroa et al.](https://arxiv.org/abs/2006.15122). Scalar metric perturbations, gauge production, particle scattering and quantum rescattering are absent.

    K = P²⟨u′²⟩,  G = −P²⟨u ∇²u⟩/a²,  U = ⟨W²⟩,  K_fluct = P² Var(u′)
    E = K + G + U + R + B,     p = K − U + (R+B−G)/3
    h = (ln a)′ = (H₀/m) √E,   γ = Γ_target/m
    u″ = ∇²u/a² − (3h+γ)u′ − W W_u/P²
    R′ = 2γK − 4hR,    B′ = −4hB,    E′ = −2h(3K+G+2R+2B)

Primes here mean d/ds. Energy and pressure are in units of V₀. R starts empty and receives the local friction loss. Using the vacuum width as a constant friction coefficient is a modeling choice. R has radiation pressure by assumption and need not be thermal. B vanishes except in two sensitivity runs. The solver independently integrates the continuity loss and ∫K ds. It checks the radiated energy between the bounds obtained by emitting everything at either end of the interval.

### Initial data and observable

Draw two independent real Gaussian fields with unit white power. For the Fourier series of u, normalize each retained coefficient to variance (m/v)²/[2 q L³], L=2π/Δq. Set the velocity perturbation to q times the second draw with the same normalization, minus h times the field perturbation. Use only 0.002 ≤ q ≤ 0.012 by default. These are classical samples of the positive-frequency initial covariance. No claim of exact vacuum dynamics follows. The central seed is 157 and the second is 314. The initial gradient energy is 3.68e-16. Retain the small seed energy in the classical energy balance.

Use Δq=0.002 except for the larger cube at 0.001. The same seed gives identical initial modes at 16³ and 24³ for fixed box and band. Changing the box or band also changes the draw. Use DOP853 at relative tolerance 2×10⁻¹², tightened to 5×10⁻¹³ in one control. The brief return pulse uses 2×10⁻¹¹. The unseeded control follows the homogeneous equations with the same friction.

Define the **return time** as the interval from the V156 first crossing at s=15083.25481 to the next upward crossing of ⟨u⟩=0.25 after the mean has turned around. This common threshold stays well resolved. It precedes the pulse and differs from V156's third crossing of u=1. The waves column gives K_fluct+G at the mean turnaround. The last column is the expansion-weighted pressure ratio over the stated interval.

| Run | Minimum mean u | Waves / V₀ | Return time | Mean w |
| --- | ---: | ---: | ---: | ---: |
| Uniform control | 0.079341 | 0 | 10797.90 | -0.999405 |
| Half amplitude | 0.081470 | 7.493e-10 | 9959.34 | -0.999355 |
| 16³ | 0.086190 | 2.966e-09 | 8382.36 | -0.999234 |
| 16³, tighter time tolerance | 0.086191 | 2.966e-09 | 8382.26 | -0.999234 |
| 24³ reference | 0.086190 | 2.966e-09 | 8382.41 | -0.999234 |
| 16³, second seed | 0.086650 | 3.229e-09 | 8244.46 | -0.999221 |
| 30³, twice the side length | 0.086144 | 2.96e-09 | 8398.06 | -0.999235 |
| 24³, extend through q=0.020 | 0.088722 | 4.561e-09 | 7676.83 | -0.999163 |
| 16³, transfer at 0.16 | 0.115588 | 3.164e-09 | 3401.99 | -0.998112 |
| 16³, transfer at 0.20 | 0.115593 | 3.199e-09 | 3405.36 | -0.998113 |

The reference interval is 22.37% shorter than the uniform control. At the turn, the wave energy 2.9661e-09 is comparable to the accumulated expansion loss 3.1405e-09. Both are tiny relative to the total energy. What matters is the small energy deficit below the flat part of the potential.

There is an analytic check. Neglect further loss and the small odd terms on the flat part. With δ=1−W(⟨u⟩_turn)², approximate P² u′² by 2u⁸−δ. Integrating from (δ/2)^(1/8) to infinity and doubling gives

    T_flat = 2 P 2^(−1/8) δ^(−3/8) Beta(3/8,1/2) / 8.

This estimates the full time between near-minimum passages. The uniform and reference estimates are 10918.0 and 8516.4, respectively. The sampled reference pulse peaks near s−15083.25481=8502.4. This check uses the measured turning point.

### Energy during the pulse

Interpolate the same 24³ state at s=23465.67 to finer grids by Fourier zero padding. Evolve all fields nonlinearly on each grid. This adds spatial resolution without adding independent initial short-wave fluctuations. At offset +120 the reference mean is 0.70522 with spatial standard deviation 0.17347. The uniform velocity is then small, even though different regions are moving rapidly. K_fluct is a positive contribution to the stress tensor. It excludes the potential energy and cannot measure an asymptotic particle fraction.

| Grid | K_fluct at +120 | G at +120 | Outer share of K | Mean w from +100 to +140 | Max sampled energy drift |
| --- | ---: | ---: | ---: | ---: | ---: |
| 24³ | 0.215257 | 9.4025e-05 | 15.00% | -0.748957 | 4.8e-12 |
| 48³ | 0.215459 | 0.00010169 | 3.61% | -0.748984 | 4.3e-12 |
| 64³ | 0.215287 | 0.00010287 | 1.55% | -0.748984 | 4.3e-12 |

The outer share counts modes above two thirds of the Nyquist momentum in at least one direction. The drift is the largest sampled absolute error in E plus integrated expansion loss, in units of V₀. The two finer grids agree on the main pulse. In independent extensions to +260 the outer shares on 24³ and 32³ are 66.1% and 73.5%. At that point spatial convergence is inadequate. In particular, a sign change on a coarse grid would not establish [hill crossing or domain formation](https://arxiv.org/abs/1503.06075).

From the first crossing through +140 the 64³ continuation gives Δln a=8.52241e-07, mean w=-0.9980527 and a net deposited R after redshift of 2.379e-17. The last quantity is 0.195% of γ E_start Δs, the leading small-time pressureless estimate. Mean w uses −1−Δln E/(3Δln a) with the integrated continuity loss. The very short interval cannot determine the subsequent expansion or the final radiation abundance.

## What the initial band omits

A separate first-pass calculation estimates the energy in shorter waves. Use the undamped unit-energy orbit for W=1−u⁸. Write u=(√2/cosh z)^(1/4), ds/dz=u cosh z. Differentiation gives P² u′²=1−W². Evolve two independent modes C,S of frequency squared q²+(15u¹⁴−7u⁶)/8 from the symmetric turning point with initial pairs (1,0) and (0,1). By reflection, the two off-diagonal elements of the full transfer matrix are 2CS and 2C′S′. Matching to the same positive endpoint frequency ω at both ends gives

    n_q = (ωCS+C′S′/ω)²
    E_band/V₀ = m⁴/(2π²V₀) ∫ q³ ω n_q d ln q.

Use a common endpoint within each interval with 7u⁶/8 equal to 0.001 times its lowest q². Repeat with 0.00025 and increase 97 to 193 samples. The table uses the latter prescription. The test suite compares the symmetric transfer to an independently initialized complex mode. Endpoint occupations can differ slightly between adjoining intervals.

| q interval | Produced energy / V₀ | Occupation at lower end | Occupation at upper end |
| --- | ---: | ---: | ---: |
| 0.002–0.012 | 2.9063e-09 | 1.845e+08 | 4.713e+05 |
| 0.012–0.06 | 8.09e-09 | 4.713e+05 | 2237 |
| 0.06–0.3 | 2.319e-08 | 2237 | 9.273 |
| 0.3–1.5 | 2.5964e-08 | 9.273 | 0.002047 |
| 1.5–6 | 5.4374e-10 | 0.002047 | 4.001e-13 |

The first interval gives 2.9063e-09, within 2.0% of the reference wave energy at turnaround. The 0.012–6 integral gives 5.7787e-08 versus 5.7781e-08 in the first calculation. This is significant despite its small size. Some high-frequency occupation numbers are below unity. Populating those modes as classical particles with unsuppressed vacuum noise would require additional justification. The estimate omits expansion, backreaction and the tails outside the stated bands.

For a sensitivity test transfer the latter energy from the homogeneous kinetic term to B on the downward leg at ⟨u⟩=0.16 or 0.20. Keep the fluctuating velocities fixed. Use the negative root for the new mean velocity and then conserve a⁴B. This fixes the total energy at the transfer but approximates the timing, pressure and subsequent interactions of these modes. The return intervals change to 3402.0 and 3405.4. **The absolute timing is sensitive to missing modes.** These rows are separate trials and do not determine a corrected late history.

## Can the wall geometry suppress the flavor correction?

Reconstruct the [V150 top and stop fit](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) and freeze its continuous wall and bulk coefficients (-0.46516962, 0.25675455). This is the calibrated branch with its old zero energy. No coefficient is adjusted to cancel the new currents. Keep the [V147 logarithms](SUSY_V147_KAHLER_SYMMETRY_AND_STABILITY_AUDIT.md), the [V149 winding diagram](SUSY_V149_KK_AND_FLUX_RELAXATION_AUDIT.md) and its original loop prescription. A common logarithm has a [six-dimensional precedent](https://arxiv.org/abs/hep-th/0504091) in a different brane construction. Its placement and contact terms here are hypotheses.

Test pairs with real equal VEVs U. Add 2U²/F² to the matter current, replacing r_i by r_i−2U²/F² in one logarithm. F is the reduced Planck mass. In the heavy constraint limit the two F residuals of a pair have the same form at equal VEVs. A shift of its product driver cancels them to leading order. The alignment driver may remain zero. Keep only the induced constant current. This assumes gauge D flatness, frozen constraints, no other sources, no new loop thresholds and no change in the reference subtraction. It omits driver displacements in the logarithms, soft corrections to the heavy VEVs and explicit flavor dependence of the old couplings. This projection isolates the geometric contribution.

At fixed visible fields expand the V150 visible response to first order in the log of its messenger spurion. Relax all 17 real stationary equations with 92-digit arithmetic. Check both CP blocks and transverse directions. For an infinitesimal current δᵢ the envelope derivative at k=0 is

    (1/f²) dV_min/dδᵢ = (U₀ + λ_wall + λ_bulk/2)/rᵢ − ∂U₀/∂rᵢ,

where the old gravity potential divided by f² is exp(k) U₀ before the two volume terms. The derivative includes the change of the winding kernel. Direct differentiation of the physical energy and the relaxed shifts agree for the small pair. Normalize to radiation at 1 TeV. The last column varies a further term **inside** the first logarithm, multiplying the X weight by 1+d·2U²/M² at fixed loop matching.

| Log for the light pair | Envelope derivative | Energy change in GeV⁴ | Change / radiation | Allowed d for magnitude below radiation |
| --- | ---: | ---: | ---: | ---: |
| 1 | -0.896999 | -3.1621e+13 | -0.86501 | -8.073e-06 to 5.843e-07 |
| 2 | -0.233023 | -8.2145e+12 | -0.22471 | -5.301e-06 to 3.356e-06 |

The extra contact changes the ratio by -2.3103e+05 per unit d at leading order. The light pair alone at U=10⁷ GeV fits this limited test if the extra term is absent. Either uncompensated negative shift would still become important as the bath cools. This requirement is far weaker than a small late vacuum energy.

**The heavy pair is decisive for this trial.** [V155](SUSY_V155_COLD_REHEATING_AUDIT.md) also introduced S₊ and S₋ with U=M=4.97483e+15 GeV. In the first logarithm their offset is 8.34813e-06. It gives ΔV=-7.8259e+30 GeV⁴, or -2.1408e+17 times the reference radiation. Its magnitude is 44.00 times V₀. If this constant persists during inflation with no other compensating energy, the sum is negative and the assumed flat expanding solution has no real H. With both pairs, the incremental light shifts are -3.1621e+13 and -8.2147e+12 GeV⁴. The high-precision calculation takes these differences before rounding.

The leading response also sets a scale for redesign. For one isolated pair, ΔV scales as U². With zero extra contact the 1 TeV radiation threshold is reached at U≈1.075e+07 GeV in log one or 2.11e+07 GeV in log two. Keeping the light pair at 10⁷ GeV leaves room for a second pair in the same log up to about 3.95e+06 or 1.857e+07 GeV, respectively. These estimates hold all other couplings fixed. Lowering the heavy scale would also change the normalization of the S₋ X A² interaction and the flavor operators, which would require a new fit.

All five projected solves retain 64 positive hidden directions. The heavy-only minimum mass is 905.982 GeV. This checks local curvature of the retained block. The new fields, full visible response and compact gravity have not been diagonalized together. The expanding lattice trial assumes the old near-zero baseline. It cannot be combined unchanged with the uncompensated heavy current. Absorbing the heavy offset into a redefinition of the logarithm would change the matching to the old gauge and vacuum data.

### Testing geometric separation

As a separate redesign, couple the two currents to an even massive bulk mediator with static quadratic kernel −∇²+μ². Let its real source couplings be c_X/Λ and c_C/Λ, with Λ=30M as in [V154](SUSY_V154_HIGGS_PORTAL_AUDIT.md). For point supports at 0 and pL on the [hexagonal quotient](SUSY_V141_DYNAMICAL_STRING_AND_VACUUM_AUDIT.md), p=1/(1−ω), ω=exp(2πi/3), ΛL=4π/√3. Completing the mediator square gives a mixed coefficient

    d = −c_X c_C G/900,
    G = 3/(2π) Σ_(a,b) K₀(μ L |p+a+bω|).

The threefold factor converts the cover kernel to a delta function of unit integral on the quotient. The [integral for K₀](https://dlmf.nist.gov/10.32#E9) gives both positivity and K₀(x) ≤ exp(−x)√(π/(2x)). Beyond shell 24 use |p+a+bω| ≥ √3 max(|a|,|b|)/2−1/√3 to bound the tail. This bounds truncation of the chosen kernel only.

| μ/Λ | G | d for c_X c_C=1 | Magnitude / isolated V156 limit |
| ---: | ---: | ---: | ---: |
| 0.25 | 0.931712 | -0.0010352 | 239 |
| 0.5 | 0.165147 | -0.0001835 | 42.4 |
| 1 | 0.0131056 | -1.4562e-05 | 3.36 |

Even the three nearest images give |d|≥1.4387e-05 for unit product and μ≤Λ. Separation alone fails this test. For μ=Λ and log one, |c_X c_C| below about 0.04013 would satisfy the light-pair bound for either sign in this channel. The mediator, signs, couplings and separated support are additional assumptions. Placing the fields on different sites also requires a mechanism for the local flavor operators. Near the cutoff, finite profiles and matching can change the result.

## Decision and reproducibility

Keep the early nonlinear result for the specified band. A physical post-inflation history requires a consistent treatment of the produced shorter modes and subsequent nonlinear energy transfer. Before using that history for the full action, match the heavy flavor current and the vacuum terms in the same compact model. The current projection neither selects a flux sector nor protects the energy against quantum corrections. **G1–G8 remain open.**

Run `python -B v157_simulate.py` for the full numerical trace, or add `--write` to regenerate it. Run `python -B susy_v157_nonlinear_return_and_wall_audit.py --write` to verify the pinned trace and rebuild the wall calculation and report. The trace stores sampled observables, solver inputs and hashes. It omits the large lattice arrays. Exact solver hashes may vary by numerical environment. Compare convergence and energy diagnostics before updating a pin.

[Sampled trace](SUSY_V157_LATTICE_TRACE.json) · [Audit data](SUSY_V157_NONLINEAR_RETURN_AND_WALL_AUDIT.json)

Certificate SHA-256 core `3bc49c5fd2d8f7ead324821885b2281abd3bc9f19caeb27e3020177b342a737c`.
