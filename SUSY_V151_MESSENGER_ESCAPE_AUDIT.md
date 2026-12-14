# V151. Is there an escape from the messenger vacuum?

**There is a lower-energy region in the V150 model.** It is accessible in field space before the messenger mass approaches zero. A stationary saddle has one unstable direction. In a separate canonical model with explicit messenger scalars, this channel has a very large zero-temperature tunneling action. The lower bound applies to that reduced model. The lifetime of the full vacuum is still unknown.

## Following the V150 fields

Take the [V150 top and stop fit](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) with its continuous equal-volume coefficients. Keep the coefficients fixed as the fields move. The previous global bound held for a frozen hidden background and a visible tree polynomial. Moving the supersymmetry-breaking field X is a different test.

Use r=−Re X/√f on the real path. At the V150 point f=1.02229e+18 GeV², X=-9.0173e+07 GeV and r=0.0891845. Use the same messenger mass m₀+κ N₀ X, κ=0.20 and fixed runnings at the 10 TeV pivot. Normalize the visible soft spurion N₀/(m₀+κ N₀ X) once at the initial vacuum. Hold the geometry of the action, the superpotential coefficient c=1/2 and all Lagrangian inputs fixed. No flux change or gauge refit occurs along the path.

For each constrained point hold Re X fixed, relax the other real hidden coordinates and the neutral Higgs backgrounds, and evaluate both CP curvature blocks including the imaginary X direction. The visible mass matrix includes the V150 top/stop determinant. A Schur complement includes mixing with the hidden coordinates. The positive, zero and negative counts refer to the 161 unconstrained real coordinates. The locally stable Higgs branch was followed at selected points. No global minimization between points is assumed.

| r | (V−V_false)/f² | Messenger fractional splitting | Higgs norm (TeV) | Positive/zero/negative |
| ---: | ---: | ---: | ---: | ---: |
| 100 | 0.00650794 | 8.483e-07 | 2.4 | 158/3/0 |
| 500 | 0.00457197 | 1.216e-06 | 6.316 | 158/3/0 |
| 830 | 0.000139552 | 1.735e-06 | 9.157 | 158/3/0 |
| 850 | -0.00018101 | 1.776e-06 | 9.335 | 158/3/0 |
| 1300 | -0.00918235 | 3.317e-06 | 13.82 | 158/3/0 |
| 2000 | -0.0360471 | 1.795e-05 | 23.36 | 158/3/0 |
| 2200 | -0.0521141 | 4.653e-05 | 17.07 | 158/3/0 |
| 2300 | -0.0647341 | 9.635e-05 | 0 | 161/0/0 |

Releasing Re X as well gives a stationary point at **r=173.03106**, |X|=1.7495e+11 GeV. Its barrier height is 0.006811192 f². The inertia is **158 positive, 3 gauge zeros, 1 negative**. A homogeneous saddle of the potential is different from a spacetime bounce. The two are not used interchangeably.

The energy crosses below the reference between r=830 and 850. The fractional split at r=850 is 1.78e-06. The [V149 heavy-messenger expansion](SUSY_V149_KK_AND_FLUX_RELAXATION_AUDIT.md) is still far from the tachyonic threshold of one. An explicit fixed-background path also reaches ΔV/f²=-0.0647341 at r=2300. This independently excludes a global minimum of the extrapolated V150 potential at the starting point.

At large r the soft terms change markedly. The symmetric Higgs curvature changes sign near spurion magnitude 8.827, corresponding to r≈2241.45 at fixed N₀. At r=2300 the sampled symmetric point has no broken electroweak gauge directions. The fixed renormalization scale is then poorly adapted to the field-dependent masses. This feature needs running and threshold matching away from the reference point. It is not evidence of a thermal transition.

## Restoring the messenger fields

The heavy loop becomes inapplicable as m₀+κ N₀ X tends to zero. For a separate flat-spacetime scalar calculation freeze N₀=1, take canonical kinetic terms, and neglect gravity, hidden backreaction and the visible sector. Use dimensionless complex fields in units of √f, energies in f², b=m₀/√f and x=X/√f. The two O'Raifeartaigh fields are A and B. The 45 active complex messenger components ψ_j include both members of charged pairs. A unitary change of basis diagonalizes their symmetric mass bilinear. Gauge D squares are nonnegative.

    p = |b+κ x|,    r = |x|,    T = κ Σ ψ_j² / 2
    U = Z(r,p) |1+h A²/2+T|² + |h x A+m B|² + m² |A|²
        + p² Σ |ψ_j|² + D squares,       h=0.60, m=2.

For the frozen-wall cost probe also add f r² |T|²/M² from the N₀ derivative of the messenger coupling with canonical wall normalization. It is only one auxiliary contribution. It cannot reproduce the relaxation of the entire wall.

Z=1+C_OR(r)+G(p_eff). The two functions reproduce the [V145 rigid supertrace](SUSY_V145_RADIATIVE_WALL_AND_BREAKING_AUDIT.md) and V149 winding correction at ψ=A=B=0 in their common domain. Specifically G is the split-messenger supertrace minus 86.4 κ² J(p_eff L₀ √f)/(16π²·48). No second copy of the determinant is added. Promoting the origin correction to a multiplier of the F square is a matching hypothesis. The true loop functional on a messenger condensate is not known.

For the reference calculation stop the heavy formula at p_c=√(κ/0.01). For smaller p use p_eff=(p_c²+p²)/(2p_c) inside the logarithmic thresholds only. Above 2b take p_eff=b[3−exp(2−p/b)] to keep the numerical winding approximation in range. Both continuations have continuous first derivative. The actual mass term retains p and can vanish. The small-p continuation is an explicit infrared model, not a derivation. We also give tests that avoid using it.

### A charge-breaking path and a bound on other directions

Use one oppositely charged pair with both amplitudes i q/2. This is D-flat, has T=−κ q²/4 and has kinetic density (∂q)²/2. On x=−r with A=B=0 the potential becomes

    U_pair = Z(r,|b−κr|) (1−κ q²/4)² + (b−κr)² q²/2.

For the unmodified F square the first tree tachyon is at r=2525.5622. The matched model gives 2525.8240, inside the uncertain infrared region. At r=b/κ=2527.7983, q=2/√κ, the mass and the X auxiliary vanish. The field displacement is large, with X=-2.5558e+12 GeV. The relative energy there is -0.958415 f². The optional wall cost raises it by 2.64e-07 f².

The inner bound covers arbitrary messenger mixtures and phases. For |x|≤r_g=(b−p_c)/κ one has p≥p_c. Use |1+w|²≥1−2|w| and |T|≤κ Σ|ψ_j|²/2. Hence

    U ≥ Z + (m²−h Z)|A|² + (p²−κ Z) Σ|ψ_j|².

The signs are positive on this ball. The angular minimum of Z at fixed r is on the negative real axis since G increases with p. Thus adding charged or O'Raifeartaigh fields cannot lower the inner bound. The exterior bound uses only nonnegativity of U, or a separately specified maximum depth.

## Bounding the zero-temperature action

All action bounds below assume an ordinary four-dimensional O(4) scalar bounce, canonical kinetic terms in the rigid model and no gravitational or thermal correction. The action B enters the semiclassical factor exp(−B). A prefactor and the competing channels would be required for a lifetime.

### Lower bound

For canonical real displacement Φ from the false vacuum put λ_cr=sup[−4 ΔV/‖Φ‖⁴]. Use the [Sato–Takimoto action bound](https://arxiv.org/abs/1707.01099) B≥24/λ_cr. The complex field X alone gives ‖Φ‖²≥2f(r−r_f)². The reduced false point is r_f=0.0891906. The remaining fields only increase the norm.

The numerical bracketing uses monotonicity rather than the lowest value on a sampled grid. Write D=(t+m²)²+h²r²t and Y=h²(t+m²)²/D² for Euclidean momentum squared t. The O'Raifeartaigh difference from r=0 is the integral of t log[(1−Y(r))/(1−Y(0))]/(32π²) over t≥0. It increases with r. On 0≤r≤1 its second derivative is at least 0.0001104. The messenger and winding curvature there has magnitude below 7.387e-09. This isolates the false minimum on that interval. The code checks the bounds by differentiating the determinant integrand, using t/(t+m²)²≤1/(4m²) and the V149 Mellin polynomial. A separate test integrates the determinant directly.

On each interval [a,b'] in [1,r_g], bound the potential below by 1+C_OR(a)+G(b−κ b') and above by the opposite endpoint combination. Divide a possible energy deficit by (a−r_f)⁴. Across 301 intervals the upper estimate for the inner contribution to λ_cr is 3.8755e-15. Beyond r_g use U≥0, giving a second candidate U_false/(r_g−r_f)⁴. Taking the larger one yields the lower action bound. The analytic inequalities use high-precision numerical endpoint evaluations with a small pad. They are not interval arithmetic for the complete effective theory.

### Upper trials

For a trial shape with integrated kinetic energy K and integrated potential difference P<0, dilation by R gives R² K+R⁴ P. Maximizing in R gives K²/(−4P), an upper trial for the least action under the [reduced-action variational principle](https://arxiv.org/abs/hep-ph/9610403). This is a bound from a shape, not an assertion that the shape solves the bounce equations.

Take a constant core up to dimensionless radius s=1. The X displacement then follows the radial harmonic interpolant proportional to (s⁻²−L⁻²) until it reaches zero at s=L. For the restored trial use the mass-zero point and ramp q linearly to zero between s=0.999 and 1. The frozen-wall cost is included in the upper estimate. With D the core depth, H the upper wall height and a the constant core radius, we use

    K/(2π²) = 2(r_center−r_f)²/(1−L⁻²) + q_center² (1−a⁴)/[8(1−a)²],
    −P/(2π²) ≥ [D a⁴ − H (L⁴−a⁴)]/4.

The q term is absent in the heavy-only trial. Convexity in q² bounds the ramp by its endpoint values. Direct quadrature of the trial profiles checks both estimates.

**The reference reduced model gives 9.86e+14 ≤ B ≤ 6.394e+15.** This bracket also tolerates the positive frozen-wall cost. Three separate checks delimit what can be inferred.

- A core at r=2300 with q=0 stays entirely in the heavy chart. Its upper estimate is 1.949e+17. It needs no continuation to p=0.
- If the unknown exterior can instead lie as much as 10 or 1000 f² below the false vacuum, the corresponding conditional lower estimates become 9.455e+13 and 9.455e+11. The matched inner inequality must still hold in the entire ball.
- On the original V150 path with fixed visible and hidden backgrounds the Kähler kinetic metric is retained. The harmonic trial with outer radius 1.6 gives a numerical scale maximum of 8.5323e+16 at a core radius 2.207e-05 GeV⁻¹. This is a distinct fixed-path diagnostic. The rigid lower bound does not extend to all V150 fields.

### Sensitivity

The winding strength rescales the V149 insertion. The intermediate strength uses the V149 running-coupling proxy. The split limit is where the infrared continuation starts. These variations keep the V150 input masses fixed.

| Winding strength | Split limit | Barrier r | Equal-energy return r | Lower action estimate | Restored upper estimate |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0.01 | 173.021 | 838.709 | 9.86e+14 | 6.394e+15 |
| 0 | 0.01 | 421.300 | 1810.547 | 8.89e+14 | 5.984e+15 |
| 0.5772 | 0.01 | 230.199 | 1107.789 | 9.43e+14 | 6.175e+15 |
| 1.5 | 0.01 | 133.783 | 640.319 | 1.043e+15 | 6.718e+15 |
| 1 | 0.001 | 173.021 | 838.709 | 9.12e+14 | 6.394e+15 |
| 1 | 0.05 | 173.021 | 838.709 | 1.006e+15 | 6.394e+15 |

## Decision

**The V150 vacuum is locally stable and has a lower-energy competitor in the extrapolated action.** The explicit reduced calculation strongly suppresses zero-temperature tunneling through this messenger sector. It does not exclude faster paths involving changing moduli, additional wall operators, gauge fields or gravity. The estimates near the messenger threshold require an infrared completion. The continuous-volume prescription is still an assumption and does not select a compact flux.

All eight gates remain open. The next physical question is whether a hot early universe would reach the desired local vacuum in the first place. That requires thermal masses and messenger populations, the reheating history and a separate finite-temperature transition calculation. A large zero-temperature action does not determine the answer.

Certificate SHA-256 core `ff4d7c0326643a44c4eabddf6db616940d96948c707f6dcf0fd5efe0dbb8d6ae`.
