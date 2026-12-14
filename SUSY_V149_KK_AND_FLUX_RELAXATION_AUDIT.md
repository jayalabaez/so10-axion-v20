# V149. Vacuum energy from a Kaluza–Klein tower and membrane transitions

**All 64 retained scalar directions stay positive after including the leading visible messenger contribution.** The first complete winding sum for this diagram gives -1.01e+35 GeV⁴ in the reference model. It moves the flux needed for a low-energy state. The tested membrane transitions do not explain why the system should reach that state and stop. Other bulk interactions still prevent a unique prediction for the total vacuum energy.

## What is calculable

The [V148 trial](SUSY_V148_VACUUM_ENERGY_PROTECTION_AUDIT.md) varied a common mass splitting by hand. Here the splitting comes from the [V145 messenger action](SUSY_V145_RADIATIVE_WALL_AND_BREAKING_AUDIT.md). Assume free invariant bulk propagation, the original hexagonal geometry, trivial translations, no extra hard wall propagator terms, and degenerate supersymmetric partners before coupling to the breaking wall. Paired free determinants then cancel, including the partners of the isolated V140 tensor contribution. The V145 messenger spectrum supplies a calculable current insertion in a bulk gauge loop. It is two-loop order overall.

We retain the first term in the bulk gauge interaction and the leading squared messenger splitting. The nonlocal part includes all winding lengths and the full momentum dependence of the messenger current. Local terms are defined by the zero-winding subtraction. The resulting observable includes propagation of the gauge zero mode in the compact theory. The previous frozen Coleman-Weinberg term contained no such gauge diagram.

### Split messenger current

Use Euclidean gauge momentum p, common physical messenger mass m, scalar masses squared m²±Δ, u=x(1−x) for a Feynman parameter x and y=p/m. For messenger index n_i the current combination is

    Ω_i = 3 C₁ − 4 C₁/₂ + C₀
        = −n_i Δ²/(8π²) ∫₀¹ u dx / (m²+u p²)² + higher split powers.

Expanding the symmetrized logarithms gives the coefficient

    W_j(x)=(1−2x)^(2j)+3(1−2x)²−4[x^(2j+1)+(1−x)^(2j+1)]

multiplying n_i [Δ/(m²+u p²)]^(2j)/(32π² j). The linear-in-Δ² coefficient is −4u and the next is −4u². For j≥2 the endpoint zeros and |W'_j|≤12j+16 give |W_j|/(4ju)≤10. The full higher-order tail relative to the leading integrand is bounded by 10 s²/(1−s²) for s=|Δ|/m². At the gauge target s=9.2727e-07, this is below 8.68e-12. This bound only concerns the split expansion. The current convention also reproduces the V145 leading four-dimensional scalar soft mass integral. [General gauge mediation, Appendix A](https://arxiv.org/abs/0801.3278)

The kernel F(y)=∫₀¹ y⁴ u dx/(1+y²u)² has a useful closed form

    F(y) = 4 y (y²+2) asinh(y/2)/(y²+4)^(3/2) − 2 y²/(y²+4).

The normalization obeys ∫₀^∞ 2 F(y) d log y / y² = 1. In particular a constant gaugino mass applied to all KK states would miss the large-momentum behavior.

### Summing the hexagonal tower

Let L be the side in four-dimensional Einstein mass units, z=p L, Q=i²−ij+j² and β=16π²/3. At a fixed point, the one invariant wavefunction in a nonzero rotation orbit has three times the constant mode's overlap squared. This factor exactly restores the three lattice momenta in the orbit. The wall-to-wall propagator times p², normalized to the four-dimensional zero mode, has nonlocal part

    K(z) = [Σ z²/(z²+β Q)]_nonlocal
         = √3 z²/(4π) Σ' K₀(z √Q).

The prime excludes the zero winding, and K₀ is the modified Bessel function. This follows by Poisson summation, with the coefficient from the area √3 L²/2 of the covering torus. The small-z limit is one. See the [V140 spectrum](SUSY_V140_DYNAMICAL_TENSOR_QUANTIZATION_AUDIT.md), [orbifold determinants](https://arxiv.org/abs/hep-th/0506164) and the analogous [bulk gauge vacuum diagram in five dimensions, §3.4](https://arxiv.org/abs/1004.3305). The kernel here is for two internal dimensions.

At the one-insertion order the vacuum correction is ½ Σ_i dim(G_i) g_i² ∫ d⁴p/(2π)⁴ Ω_i K. Hence

    J(t) = ∫₀^∞ d log z K(z) F(z/t),       t=m L
    δV = −Δ² J(t) Σ_i dim(G_i) n_i g_i² / (128 π⁴).

The V145 indices (8.4,10,9) and group dimensions (1,3,8) give the weighted sum 110.4. Use the tree coupling 8π²/(48+Re z₁−2 Re z₂) in the main insertion. The z_i are V147 offsets, distinct from the momentum variable z. This coupling choice is a reference prescription.

### Two numerical methods

The proper-time calculation splits the integral at two different points, summing short times in the winding basis and long times in the original momentum basis. An independent Mellin calculation uses a=2π/√3, ℓ=log(4a/t²) and the integrand

    exp(u ℓ) Γ(1+u)⁴ Γ(2−u) / [u² Γ(1+2u)]
       × [1/u − 1/(1+u) + Σ' ∫₁^∞ dv exp(−a Q v)(v^u + v^(−1−u))].

This is the completed hexagonal Epstein transform multiplied by the transform of F, integrated on 0<Re u<2 with measure du/(2πi). For small t use the poles at 0 and −1, retaining the logarithms through order t². Derivatives with respect to log t are taken on this expression before solving for the fields. The O(t⁴) terms with logarithms are omitted. The numerical check uses the original momentum-dependent integral.

At t=2.29591e-05, J=232.908400440. The two direct checks agree with the residue result to absolute tolerance 1e-08. The first two log derivatives are -43.0819133 and 4.0000009. About 6.58% of this diagram comes from momenta above the assumed V145 wall matching scale, and 0.044% above the first KK mass. These fractions diagnose extrapolation. They do not bound unknown threshold effects.

## Coupled stability

Use the [V147 logarithmic metric and singlet repair](SUSY_V147_KAHLER_SYMMETRY_AND_STABILITY_AUDIT.md) with the V148 fixed coefficient c=1/2. In terms of the first log argument r₁, wall field N₀, normalized X coordinate x and bare mass m₀, use

    m = exp(k/2) r₁ |m₀+κ √f N₀ x|,
    |Δ| = exp(k) r₁² κ f |N₀|,    L = L₀ exp(−k/2).

The split uses the leading X auxiliary in the V147 gauge threshold convention. The much smaller N₀ auxiliary, gravitational changes to the messenger multiplet, gauge corrections beyond one insertion, and other finite counterterms are omitted. Include all derivatives of the displayed expression in the real and imaginary mass matrices. In particular m L still depends on r₁, so the correction is not simply an area power. The transverse calculation differentiates the partner kinetic terms as well.

For comparison with V148 first allow its two continuous volume coefficients to respond at equal normalized fluxes. The observed raw shift in the maximum gauge-action residual at the old inputs gives 0.0002247. Restoring the previous messenger and soft targets changes the bare messenger mass by 1.4659e+07 GeV and the breaking parameter f by -1.14e-10 relative. No adjustment of c is made.

| Winding model | Relative amplitude | δV / f² | X (GeV) | Lightest mass (GeV) | Gauge residual |
| --- | ---: | ---: | ---: | ---: | ---: |
| Absent | 0.00000 | 0 | -3.9167e+07 | 757.26288 | 0.000225 |
| Running proxy | 0.57720 | -0.078321 | -8.146e+07 | 757.26289 | 9.51e-05 |
| UV proxy | 0.93419 | -0.126762 | -1.0764e+08 | 757.26289 | 1.48e-05 |
| Reference | 1.00000 | -0.135692 | -1.1247e+08 | 757.26289 | 1.8e-08 |
| Enhanced | 1.50000 | -0.203538 | -1.4917e+08 | 757.26289 | 0.000112 |

Every row has 64 positive local scalar masses squared. The extra rows keep the reference fit fixed. The running proxy interpolates each V145 action linearly in log momentum between its messenger, matching and upper-wall values and freezes it outside that interval. It uses the ratio of the resulting integral to the tree integral as a constant rescaling. The UV proxy removes a fraction equal to the calculated above-wall contribution, also as a constant rescaling. These probe normalization sensitivity only. The full running and field-dependent threshold derivatives remain unknown.

For the corrected reference Hessian the V148 rank-one test gives D_crit=-1.04314e+06 for a further term f² D exp(2k). It gives D_crit=-3.12941e+06 for power 3/2. These are limits on additional perturbations of those particular shapes.

### Why the total is not unique

For instance, an even bulk scalar H can have an independent wall interaction with the supersymmetry-breaking source proportional to X†X H†H/Λ⁴ under the wall superspace integral. Its neutral bilinears respect the listed charges. In the free, massless reference propagator, a unit insertion gives a proper constant-mode mass squared f²/(Λ⁴ A₀), with A₀=√3 L₀²/6. The first-order winding response per real scalar is three times V148's uniform quotient result because of the fixed-point overlap. At Λ equal to the assumed upper wall scale the change is 7.51e+33 GeV⁴ per unit coefficient at the reference geometry. This diagnostic illustrates an independent input, without assigning that shift to a physical hypermultiplet.

The theory does not fix the complete quadratic operators for the broken gauge fields, hypers, tensor, gravity and their partners with wall mixing. It also leaves localized kinetic terms, the regulator and matching of the finite contact operators unspecified. The calculation covers the whole tower of one defined gauge diagram. A unique complete interacting KK determinant cannot be inferred from the anomalies, projected masses and running couplings alone.

## Can membrane nucleation select the flux?

Drop the continuous volume constraints for this second calculation. Fix the compact bulk and Euler momenta to zero and allow charged membranes to lower the wall momentum. This is an additional physical hypothesis. The parent theory has no specified membrane charge spectrum or tension law. The following stationary points solve ∂V=0 in each fixed sector, without subtracting the resulting energy.

| Wall coefficient | Relaxed V (GeV⁴) | Lightest mass (GeV) |
| ---: | ---: | ---: |
| 0 | 1.3952e+35 | 757.26551 |
| -0.33333 | -1.0859e+35 | 757.26267 |
| -1 | -6.0481e+35 | 757.25697 |

All three are scalar minima. A unit discharge from zero overshoots into negative energy. Even the first third-step overshoots. For a continuous wall coefficient the flat point shifts from -0.32313326 to -0.18744204 when the winding contribution is included at identical input couplings. Keeping the old cancellation coefficient gives V=-1.01e+35 GeV⁴ after relaxation.

As a resolution test use V148's hypothetical 174-form triangular lattice. The end step is f²/3^174≈7.123e-48 GeV⁴. The correction moves the continuous target by approximately 1.42e+82 such steps. For the implemented numerical function the code finds the adjacent grid points around the zero and solves all scalar equations there. All 64 masses stay positive on each side. The flux index is chosen by a ceiling operation only to define the transition test. The actual position within the final cell is unknowable at the accuracy of the couplings and the loop calculation. The tiny formal energies in the certificate are not physical predictions.

### Test of gravitational stopping

Consider a thin membrane with constant tension T, a positive parent energy ρ, and a downward energy jump ε. Assume a thin-wall Euclidean saddle with Einstein gravity and neglect variation of other fields across the wall. Define F as the reduced Planck mass, s=3T²/(4F² ε), x=ρ/ε and d=√[(1−s)²+4sx]. The signed caps and action are

    R = 3 T/(ε d),     β_out=(1−s)/d,     β_in=(1+s)/d,
    B = 2 π² R³ T / [(1+β_out)(1+β_in)].

The semiclassical rate contains exp(−B). An independent test recovers this expression from the two Euclidean cap actions and checks the junction condition. The weak gravity limit gives 27π² T⁴/(2 ε³). [Brown–Teitelboim instantons](https://arxiv.org/abs/1804.09985) and [flux discharge, equations 27–29](https://arxiv.org/abs/2309.07223) motivate this test.

| Same wall tension on both jumps | B arriving at the smallest positive cell | B leaving for negative energy |
| --- | ---: | ---: |
| T=ε^(3/4) | 133.24 | 133.24 |
| T chosen for s=2 on arrival | 4.7019e+122 | 1.2575e+124 |

In the first trial gravity gives essentially no preference for stopping in the target cell. In the second it suppresses arrival as well as onward decay. The large exponents depend on the illustrative cell position, but a bound applies throughout the last cell.

For a repeatable channel landing within one positive step of zero, 1≤x≤2. The action equals 96π² F⁴ s² divided by ε d(d+1+s)(d+1−s). For s≤1 the three factors in the denominator have product below 96. For s≥1 use d≤s+3, so their product is at most 4s × 6s × 4. Therefore

    B ≥ π² F⁴ min(s²,1)/ε.

At ε≤f² the supercritical branch has B≥4.66e+38. Even an illustrative requirement B≤1000 forces s≤1.46e-18. At such small s the same gap and tension give effectively the same exponent for a further downward step, including the step to negative energy. This is an obstruction for a repeatable nearly equal-gap channel. It does not exclude a terminal charge sector, changes of membrane tension, multiple interacting fluxes or a separate state-selection principle. No absolute decay time follows without the wall solution, prefactor and cosmological history.

## Decision

**G1–G8 remain open.** The specific winding correction preserves the conditional scalar minimum and moves the vacuum energy by roughly 10³⁵ GeV⁴. The membrane calculation finds no automatic stopping rule in the tested model. The next missing microscopic inputs are the localized quadratic operators for the bulk supermultiplets and a membrane sector deriving charges, tensions and allowed endpoints. The stability of the full compact vacuum and radiative protection of its energy remain unproved.

Certificate SHA-256 core `c56e6d3eb1ed54c69be93479a0f554130245f964563f142fd69d52b404d90e56`.
