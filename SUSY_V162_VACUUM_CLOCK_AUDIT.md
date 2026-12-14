# V162. Can a rolling scalar screen quantum vacuum energy?

**Retire [V161](SUSY_V161_FLAVOR_ROTATION_AUDIT.md) as a standalone vacuum-energy mechanism.** Preserve its determinant calculation. Drop the complementary singlet masses, the trilinear fit and the requirement to compensate each new particle threshold with another mass.

**The new clock screens arbitrary constant sources in a late vacuum, but fails with matter.** A time-dependent scalar lets the late expansion rate remain fixed when a constant is added to the action. The full cosmological test fails even if the rescaling symmetry survives quantization. A wider family of cubic scalar theories also encounters a quantitative obstruction under the continuity and expansion assumptions in section 5. This rules out the tested route to an untuned complete theory. It does not rule out the underlying particle spectrum.

![Vacuum convergence and loss of stability in the dust example](SUSY_V162_VACUUM_CLOCK_AUDIT.svg)

## 1. Replace particle cancellation by gravitational response

This is an exploratory four-dimensional extension. It uses [kinetic gravity braiding](https://arxiv.org/abs/1008.0048), in which a scalar derivative interaction mixes with gravity, and the [shift-symmetric self-tuning condition](https://arxiv.org/pdf/2101.00965#page=8). The clock is a rolling scalar, independent of the flavor order parameter. No prior result establishes its origin in the six-dimensional action. Unlike the [V148 volume constraints](SUSY_V148_VACUUM_ENERGY_PROTECTION_AUDIT.md), this test needs no continuous four-form momentum.

Take a flat expanding spacetime, signature (−,+,+,+), reduced Planck mass M, minimally coupled external matter and a constant contribution V after integrating out the heavy fields. Use X=−(∂φ)²/2, x=φ̇=√(2X)>0, s=ln(x/x₀). The positive constant x₀ sets units. Choose

    L/√−g = M² R/2 − V + K(X) − G(X) □φ + L_m,
    K = −B s,     G = −C/x,     h = B/(3C),     B,C > 0.

The action admits an exact change of variables on this domain. Adding δV and multiplying φ by exp(−δV/B) shifts s by −δV/B. The variation of K cancels the added energy and G □φ is invariant. For arbitrary rescalings x→λx, the difference K(λx)−K(x) must be independent of x. The difference λG(λx)−G(x) must also be constant for the extra □φ term to be a boundary term. Differentiating at λ=1 fixes K to be linear in s and G proportional to 1/x up to a constant in this ansatz. The ordinary constant shift of φ alone does not enforce these forms.

In units of ρ★=3 M² h² define β=B/(2ρ★), u=H/h, r=(V+ρ_m)/ρ★ and N=ln a. Write a prime for d/dN and p=−r′ for the rate of density loss, not the pressure. The scalar has a conserved shift current J. The equations are

    J = x K_X + 6 H X G_X = B(u−1)/x,       (a³J)′ = 0,
    ρφ = x J − K,                           u² = r + 2β(s+u−1).

For constant r the finite-speed solution at J=0 has u=1 and s=(1−r)/(2β). An additive shift changes the scalar speed and leaves h unchanged. The solution breaks time translation in φ. This does not show how a universe in one state evolves to the corresponding state after a transition.

Set ρ★=2.518605e-47 GeV⁴ from the [V159 comparison](SUSY_V159_SHIFT_AND_FLAVOR_SELECTION_AUDIT.md), using the [Planck base ΛCDM](https://arxiv.org/abs/1807.06209) reference. The example β=1/2 gives h=1.18993e-42 GeV, B=2.5186e-47 GeV⁴ and C=7.05535e-06 GeV³. **The observed scale is supplied as an input.** Screening a constant does not explain that scale or the hierarchy of the two couplings.

## 2. Apply actual quantum thresholds

Rebuild the [V150](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) top and scalar loop at its fitted Higgs point, keeping both Q₃ components, the conjugate up singlet, top mixing and the original omission of electroweak D terms in this loop. With t a squared mass, use the [one-loop potential](https://arxiv.org/abs/hep-ph/0111209)

    k(t) = t² [ln(t/Q²)−3/2],
    δV = 3 [Σ k(m_scalar²) − 2 k(m_top²)] / (32π²).

The independent eigenvalue sum reproduces V150. For Q=5, 10 and 20 TeV the fixed-parameter values are 1.749e+14, -6.44306e+14, -1.46351e+15 GeV⁴. The logarithmic derivative is -1.18186e+15 GeV⁴. The induced translation −δV/B cancels the constant part at each scale. A physical scale-independence test also needs running couplings and counterterms.

The rows are separate source tests. The [winding term](SUSY_V149_KK_AND_FLUX_RELAXATION_AUDIT.md) uses the V150 refit. The two compact wall examples have their own fitted couplings. They are neither added together nor treated as a membrane trajectory. The calculation keeps 152 decimal digits to check the algebra with the supplied rounded numbers. It never evaluates an exponential of an enormous logarithm.

| Source treated as V | GeV⁴ | log₁₀(x/x₀) at equilibrium | Positive ε giving a unit change in u² |
| --- | ---: | ---: | ---: |
| Top and scalar partners | -6.44306e+14 | 1.11101e+61 | 1.9545e-62 |
| V150 winding | -1.09363e+35 | 1.8858e+81 | 1.1515e-82 |
| Wall sector 0 | 2.1781e+35 | -3.7558e+81 | 5.7817e-83 |
| Wall sector -1 | -8.27267e+35 | 1.42649e+82 | 1.5222e-83 |

The large speed displacement is partly a field-normalization issue if the exact covariance holds. A bounded clock range, a fixed current state or a new direct coupling can make it physical. The argument removes only constants. For example, the dependence of the winding term on compactification moduli and the Higgs derivatives of the particle determinant still enter their field equations.

### What survives quantization?

For matter whose action is independent of φ, the pure constant in its effective action is exactly of the form above. If the clock measure, regulator and boundary states transform covariantly, a change of variables gives the same normalized metric and matter observables when only V changes. This conditional statement goes beyond pairing particular particles. It is not a proof for arbitrary loops in quantum gravity.

A finite-mode check illustrates the extra assumption. For φ→exp(σ)φ the quadratic fluctuation matrix scales as exp(−2σ). With 12 modes at σ=0.7, the flat-measure change in half the log determinant is -8.4. Including the product of local inverse speeds in the measure cancels the change in this example. A fixed mode count gives only an overall factor. A covariant regulator on a fluctuating metric may count modes differently. The example supplies no ultraviolet measure or anomaly proof.

A separate test preserves φ→φ+constant and breaks the rescaling. Replace K by −B(s+εs²/2), leaving G fixed. On the zero-current branch, u=1+εs, so

    u² = (β−ε r)/(β−ε),     u²−1 = ε(1−r)/(β−ε).

The last column gives ε=β/(1+|1−r|), the positive value at which |u²−1| reaches one. For r>1 this is the boundary u=0. Sensitivity reaches roughly one part in 10⁸³. This is a **stress test**, not a calculated radiative coefficient. A symmetry excluding such terms would remove that particular sensitivity. The matter obstruction below persists even at ε=0.

## 3. Stability and approach to the vacuum

Use the scalar kinetic and spatial coefficients after mixing with gravity, in the conventions of [equations 4.8–4.9](https://arxiv.org/pdf/2201.09016#page=12). Subscripts X denote differentiation with respect to X. Their signs test the high-frequency scalar mode. Tensor propagation has the Einstein kinetic term here.

    D = K_X + 2X K_XX + 6 H x (G_X + X G_XX) + 6 X² G_X²/M²,
    F = K_X + 2 G_X (ẋ+2Hx) + 2 X G_XX ẋ − 2 X² G_X²/M².

Positive D avoids a scalar ghost, a mode with negative kinetic energy. Positive F avoids a short-wavelength gradient instability. Put d=1+β−u. Differentiating the two background equations gives

    2(u−β) u′ − 2β s′ = −p,        u′+(u−1)(3−s′)=0,
    u′ = (u−1)(p−6β)/(2u d),       s′ = 3+(p−6β)/(2u d),
    D x²/B = d,                    c_s² = F/D = (6β−p−4d−2d²)/(6d²).

The symbolic check starts from K and G before taking derivatives. At u=1, p=0 the local exponent for u−1 is −3 per e-fold and c_s²=(1−β)/(3β). Both kinetic and gradient conditions hold for 0<β<1. At β=1/2, c_s²=1/3. Starting from u=0.95 and 1.05, numerical vacuum solutions reach 0.99987005 and 1.0001176 after two e-folds. This is local stability for an expanding background. The computation neither checks a global basin nor proves a quantum cutoff.

## 4. The first failure occurs at low density

A healthy solution requires d>0 and p<6β−4d−2d². Thus **u<1+β<2 and p<6** for every admissible β. No choice of the conserved scalar charge changes either inequality. On the exact zero-current solution u remains one even as the density changes. It screens the matter contribution too, and stability requires p<2β(1−β)≤1/2.

* Pressureless matter gives p=3ρ_m/ρ★. Using ρ_m,today/ρ★=0.315/0.685, the zero-current point already has c_s²=-0.58637 today at β=1/2. Every charge and every admissible β fail by redshift 0.63231 or earlier when going into the past under these reference densities.
* Grant a nonzero current and start with the reference expansion today, u=√(1+0.315/0.685). At β=1/2, c_s² starts at 0.55445. Backward integration reaches c_s²=0 at z=0.121093 while D x²/B=0.23615. An independent root calculation uses the first integral u²−2β(u−1)−2β ln|u−1|−r−6βN=constant for J≠0. These numbers describe a model stress test using the reference cosmology.
* Radiation gives p=4ρ_rad/ρ★. The [V158](SUSY_V158_PARITY_FLAVOR_VACUUM_AUDIT.md) 1 TeV bath gives p≈5.8057e+60. The corresponding conventional expansion rate would be about 1.205e+30 h. A cutoff below this epoch would require a separate early-time completion. It would still leave the low-redshift obstruction.

A physical transition differs from adding a constant everywhere in the action. Integrating p<6β gives ΔN>Δρ_external/(6βρ★) for a net drop of the conserved external density along a healthy expanding solution. For a drop as large as the winding term at β=1/2 that bound is 1.447e+81 e-folds. An instantaneous transfer from vacuum to radiation at fixed total density is not itself such a drop. The ensuing dilution is subject to the bound.

## 5. Can changing both scalar functions rescue the idea?

Allow arbitrary smooth K(X) and G(X), fixed Einstein coupling, a single positive clock speed, shift symmetry and minimal matter coupling. Demand exact screening of a **continuous interval** of additive vacuum energies at a common asymptotic h. For each V require a finite, positive, constant limiting speed x. Assume a continuous family in V both for those limiting speeds and for the speeds at a common test density. Require continuous evolution between the two, with stability at both ends. This exercise tests insensitivity to a continuously variable counterterm. It does not require the two compact examples to be connected by a transition.

### Late-time identities

Write U(s)=−K(X), B(s)=dU/ds and β(s)=B(s)/(2ρ★). On the connected interval I of late speeds, finite current dilution forces J=0 at H=h. Thus the functions obey the [self-tuning relation](https://arxiv.org/abs/2101.00965) throughout I. Assuming a regular branch, differentiating it gives

    K_X = −B/x²,       G_X = B/(3h x³),        x J = (u−1)B,
    D x² = (u−1)(B_s−B)+B β,                 3 F_late x² = B(1−β).

These follow directly from the coefficients in section 3. Late stability implies 0<B<2ρ★, so U increases along I. At u=1, U_late=ρ★−V. The width W of U_late/ρ★ is exactly the width of the source interval in the same units.

### A bound for a connected family of histories

Use the following deliberately broad example. Between the late vacuum and the test epoch let the nonvacuum density m=ρ_m/ρ★ range from 0 to 10 with 0<u≤4 throughout. At the test epoch m=10 require 3≤u≤4. For comparison ordinary flat expansion with the reference late density gives √11. This is an explicit feasibility test, independent of a cosmological parameter fit.

1. While s is in I, the Friedmann equation gives E=(U−U_late)/ρ★=u²−1−m−2β(u−1). It is linear in β. Its limiting polynomials are u²−1−m and (u−1)²−m. The whole path gives −11≤E≤15. At the test epoch −6≤E≤5.
2. Trim 11 units from the low end and 15 from the high end of the late U interval. Histories starting strictly inside the remainder cannot exit I before the test epoch. At a first boundary crossing they would need a larger displacement than the path permits. If the interval is too short to trim, the final bound already holds.
3. At the common test density, continuity in V gives a connected interval of speeds. Its U width in reference units is at least W−26−11=W−37. This follows by comparing the extreme retained late values and allowing the full spread of E. The estimate holds by a limit from the interior.
4. At every one of those speeds, D>0 and u≥3 imply B_s/B>1−β/(u−1)>1/2. Integrating B<2 B_s over this interval gives ΔU<2 ΔB≤4ρ★. Consequently **W≤41**.

The total tested width is bounded by 1.03263e-45 GeV⁴. Even a change from zero to the magnitude of V150's isolated winding correction exceeds this allowance by a factor of 1.0591e+80. Relaxing the path and test upper limit to 5 and the test lower limit to 2.5 gives W≤62.75. Allowing up to 10 with the lower limit 3 gives W≤209. These are necessary bounds. They do not certify solutions below them.

For a concrete change of functional form, try B=B₀ exp(n s), n>0 and use the required G_X. At late times ΔU/ρ★<2/n. At u=3 the normalized kinetic coefficient D x²/B is 2(n−1)+β.

| n | Supremum of late width | Lower limit of kinetic coefficient | Upper limit |
| ---: | ---: | ---: | ---: |
| 0.01 | 200 | -1.98 | -0.98 |
| 0.5 | 4 | -1 | 0 |
| 1 | 2 | 0 | 1 |
| 2 | 1 | 2 | 3 |

Small n increases the late width at the expense of the kinetic sign. Large n can restore the sign at the test epoch but screens a narrow energy interval. The proof above covers nonlinear choices without this parametrization.

## Decision and limits

**Retain the response identity and the interval bound. Stop this single-clock route as a standalone solution.** It fails even before deciding whether a microscopic symmetry protects the functional form. Multiple fields, nonminimal matter coupling, discontinuous branch selection, a different gravity sector or time-dependent late attractors fall outside the bound. Each would require its own stability and quantum tests. A discontinuous choice would also need a physical selection rule.

Neither V161 nor V162 supplies the full quantum vacuum, a microscopic clock or a solution of the compactification problem. The [G1–G8 ledger](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) stays open. No evidence of new particles or empirical discovery follows from these calculations.

Rebuild the [numerical record](SUSY_V162_VACUUM_CLOCK_AUDIT.json) and figure with `python -B susy_v162_vacuum_clock_audit.py --write`. Test with `python -B -m pytest -q test_v162_clock.py test_v162_thresholds.py test_v162_history.py test_v162_extension.py test_susy_v162_vacuum_clock_audit.py`. The record binds the V161 parent and the V162 source and test files.

Certificate SHA-256 core `7ef5a7b89abd065ec6905dcb25956366a7493ff5aca1964e810b9a08a1f2c08a`.
