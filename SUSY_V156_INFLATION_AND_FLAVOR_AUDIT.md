# V156. Can an explicit inflaton realize the cold history?

**The candidate fails a consistency test before perturbative reheating can be assumed.** A tuned potential matches two primordial inputs. Its inflaton particles can have a sufficiently small partial width into gravitinos. By the third crossing of the potential minimum, the linear treatment of fluctuations has broken down. The [V155 cold history](SUSY_V155_COLD_REHEATING_AUDIT.md) remains a conditional benchmark.

A separate flavor construction fits the neutrino mixing inputs and passes a local curvature test. Its uncompensated energy shift disrupts that same history. A stronger selection rule suppresses the tested linear sources. A second allowed superpotential interaction and a kinetic correction put independent limits on this repair.

![Inflaton decay and fluctuation checks](SUSY_V156_INFLATION_AND_FLAVOR_AUDIT.svg)

## A low-scale inflation trial

Keep V155's H₀=10⁻⁴ GeV, inflaton mass m=10⁶ GeV and nominal radiation temperature 1 TeV. For a trial match use V155's pressureless expansion through a 5 GeV bath, followed by entropy conservation with today's photon temperature 2.7255 K and effective entropy count 3.91. Let F be the reduced Planck mass. Matching k=0.05 Mpc⁻¹ to the horizon gives

    N_* = ln(H₀/k) − 17.441668 − 31.720440 = 32.56860.

This number must be recomputed if the expansion history changes. The simple potential V₀(1−exp(−φ/μ))² with V₀=3F²H₀² and μ=√(2V₀)/m gives A_s≈m² N_*²/(24π²F²)=7.552e-25 at leading slow-roll order. It misses the intended amplitude.

Use a single canonical field with a near-inflection point. Define v=8√(2V₀)/m=4.77161e+09 GeV, u=φ/v and

    V(φ) = V₀ W(u)²
    W = 1 − [αφ + βφ³/3]/(2F²) − C u⁸,     C chosen so W(1)=0.

The local mass at v is 1000000 GeV. The real field is assigned pseudoscalar interactions below. The potential need not have a reflection symmetry. This is a four-dimensional effective trial. The wall supergravity has not been shown to generate or protect it.

Fit α=0.33471496 GeV and β=0.0059383612 GeV⁻¹ to the [Planck 2018 reference values](https://arxiv.org/pdf/1807.06209#page=15) ln(10¹⁰ A_s)=3.044 and n_s=0.9649. These are calibration targets. This fit uses neither a likelihood nor a full primordial spectrum.

- Start at φ=−9 GeV with the slow-roll velocity. Integrate dφ/dN=w, dw/dN=(3−ε)(−F²V′/V−w), ε=w²/(2F²) to ε=1. The solution gives 57.380 e-folds and reaches the pivot at φ=1.8641 GeV. The classical displacement per Hubble time there exceeds H/(2π) by a factor 2.217e+04.
- Evolve the [canonical scalar modes](https://arxiv.org/pdf/0710.2540#page=14) at log-wavenumber offsets −0.08, 0 and +0.08. For z=a w, the mode equation is v_k″+(k²−z″/z)v_k=0 in conformal time. Use the positive-frequency de Sitter initial data five e-folds before each crossing and evaluate seven e-folds after. A repeat starts at φ=−11 GeV, increases both mode intervals by one e-fold and halves the wavenumber spacing.
- The central calculation gives A_s=2.098903e-09, n_s=0.9649, local running -0.0080877 and leading tensor ratio 1.628e-37. The refined amplitude differs by 6.53e-07 fractionally. The fit depends on a slope V′(0)=-1.00414e-08 GeV³. An unsuppressed 0.21 GeV mass correction would contribute about 1.47e+06 to F²V″/V. No protection against that correction was derived.

## Why the homogeneous continuation breaks down

The potential has a region of negative curvature. As in studies of [hilltop preheating](https://arxiv.org/abs/1503.06075) and [self-resonance](https://arxiv.org/abs/1808.00835), modes can grow even without a direct decay vertex. Follow the actual expanding background from u=0.05 using the velocity of the inflationary solution. Set the scale factor to one there. Evolve a finite band with k/m between 0.002 and 0.012. The largest initial |V″|/k² is 0.003418. All of these modes begin well inside the horizon.

For the flat-slice field perturbation Q_k use the single-field linear equation

    Q̈_k + 3H Q̇_k + [k²/a² + V″ − (1/(F² a³)) d(a³ φ̇²/H)/dt] Q_k = 0.

Set √(2k) Q_k=1 and Q̇_k=(−ik−H)Q_k at the start. Evaluate only at crossings of the minimum, where the mass squared is positive. Integrate the kinetic, gradient and mass energies of this band and subtract the instantaneous adiabatic vacuum contribution for the same band. The table reports the linear estimate divided by the homogeneous energy. It tests whether neglecting the effect of the waves on the background is self-consistent.

| Momentum samples | Starting u | First crossing | Second crossing | Third crossing |
| ---: | ---: | ---: | ---: | ---: |
| 129 | 0.05 | 7.7282e-07 | 7.7275e-07 | 63.506 |
| 257 | 0.05 | 7.7282e-07 | 7.7275e-07 | 63.92 |
| 513 | 0.05 | 7.7282e-07 | 7.7275e-07 | 63.939 |
| 257 | 0.04 | 7.7283e-07 | 7.7276e-07 | 63.94 |

The central trajectory loses only 4.355e-09 of V₀ to expansion by the third crossing. The numerical check compares the energy difference against the integrated Hubble friction. A separate test omits the metric term and finds the same breakdown.

**A ratio above one is inconsistent with neglecting backreaction.** The value near 63.9 is not an actual energy fraction. From the first to third crossing the expansion is 1.092e-06 e-folds and Γ_target Δt=1.565e-14. The nominal perturbative decay is far too slow to regulate this linear instability. A nonlinear evolution could still lead to matter-like expansion after fragmentation. Neither the subsequent equation of state nor the abundance of decay products follows from this calculation.

## Direct decay of a particle near the minimum

Define a=φ−v and X=X₀+(s+ip)/√2 in this section. Take a derivative coupling to the scalar current of X and a hypercharge interaction in the projected Lagrangian,

    L_int = (c/Λ) ∂_μ a (−i X* ↔∂^μ X) + a B_μν B̃^μν/(4Λ).

The visible width for an unmixed field is [m³/(64πΛ²)](https://arxiv.org/pdf/1606.08474#page=23). Set it equal to H_rad(1 TeV)=1.43356e-12 GeV once. This fixes Λ=5.89016e+13 GeV by construction. The two interactions and their relative coefficient c are new effective inputs. The gauge interaction is used for perturbative decay only. Coherent gauge production and other supermultiplet channels are omitted.

The kinetic matrix has unit diagonal and off-diagonal ε_K=√2 c X₀/Λ. Use the [V154](SUSY_V154_HIGGS_PORTAL_AUDIT.md) odd X curvature m_p² and [V150](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) cold expectation X₀. Solve diag(m²,m_p²) r = m_l² K r with rᵀ K r=1. For the light mode, r_p/r_a=ε_K m_l²/(m_p²−m_l²). In the single-breaking-field, high-energy goldstino approximation take the [p coupling to two goldstinos](https://arxiv.org/pdf/hep-ph/0309200#page=64) to have magnitude m_p²/(√2 f). Allow an independent real on-shell amplitude d in units of m_l²/(√2 f). Then

    Γ_visible = r_a² m_l³/(64πΛ²)
    Γ_pair = m_l⁵ |r_p m_p²/m_l² + d r_a|²/(32π f²).

For c=1 and d=0 the kinetic mixing is -2.165e-06, r_p=-3.1353e-08 and Γ_pair=4.5917e-20 GeV. The ratio of the two-gravitino partial width to the sum of these two widths is 3.203e-08. It lies below V155's allowance of 1.4576e-06. No complete supergravity branching fraction has been computed.

The last two columns below are conditional translations using the V155 inflaton number per entropy. They include the V155 plasma calculation and X oscillator upper estimate in the total. They omit any additional production during fragmentation or coherent forcing of X by the new interaction.

| c | d | Pair branching fraction | Direct Y | Total budget fraction |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 0 | 0 | 1.342% |
| 1 | 0 | 3.203e-08 | 4.544e-11 | 3.509% |
| 5 | 0 | 8.007e-07 | 1.136e-09 | 55.54% |
| 10 | 0 | 3.203e-06 | 4.544e-09 | 218.1% |
| 1 | -1e-05 | 9.876e-07 | 1.401e-09 | 68.19% |
| 1 | 1e-05 | 4.043e-07 | 5.736e-10 | 28.71% |

With d=0, the conditional allowance requires |c| below about 6.746. At c=1 the corresponding contact interval is approximately [-1.262e-05, 1.701e-05]. Neither setting d to zero nor choosing c=1 has been justified by compactification.

## Flavor breaking with a second selection rule

The [V155 wall](SUSY_V155_COLD_REHEATING_AUDIT.md) assigns lepton-doublet charges (1,−1,0) under U(1)_F, opposite charges to the right-handed conjugate fields, and charges +1,−1 to A,B. VEVs of the charge-two S fields leave a sign that forbids τ mixing with e and μ. To break it, take M equal to the heavy V150 scale and normalize both S expectations to M. The new fields are singlets of the old gauge factors.

| New field | F charge | Scalar normal weight | Auxiliary sign |
| --- | ---: | ---: | --- |
| C₊, C₋ | +1, −1 | 0 | odd |
| D_c | 0 | 2 | even |
| J | −2 | 2 | even |
| K | 2 | 0 | even |
| Z₊, Z₋ | +1, −1 | 2 | even |
| O | 0 | 0 | even |

Assign the three light right-handed neutrino conjugates the odd auxiliary sign. Introduce an odd coefficient η=3e-13 as a spurion and assume lepton number conservation in the mass terms. This is a choice of Dirac neutrinos. The ordinary perturbative gauge and normal traces of the added fields cancel. The auxiliary rule has not been realized as an anomaly-free discrete gauge theory.

Use u_F=1e+07 GeV and add the following superpotential terms with unit dimensionless coefficients. P and N_wall are the original weight ±2 wall fields. The neutralizing mass factors are frozen in the local test.

    D_c (C₊ C₋ − u_F²) + J (C₊² − (u_F²/M) S₊)
    + P (S₋/M)² K²/2 + N_wall Z₊ Z₋ + P O²/2.

At η=0 the equal C VEVs break the gauge sign but preserve its product with the auxiliary sign. This product forbids linear A,B sources. The alignment coefficient u_F²/M=0.0201 GeV and the small value of η are imposed. The breaking hierarchy has not been generated dynamically.

### Neutrino check

Use a diagonal charged-lepton basis. Calibrate the light Dirac matrix to [NuFIT 6.0, normal ordering, IC19 without SK atmospheric data](https://arxiv.org/pdf/2410.05380#page=8). Take m₁=0.001 eV, Δm²₂₁=7.49×10⁻⁵ eV² and Δm²₃₁=2.534×10⁻³ eV². Use sin²(θ₁₂,θ₁₃,θ₂₃)=(0.307,0.02195,0.561) and δ=177°. With two-component fields the target Yukawa matrix is U_PMNS* diag(m_i)/v_u.

For the original gauge tensor L_i H_u N_j^c use η for charge difference zero, η S_∓/M for ±2 and C_∓/M for ±1. The JSON records all nine complex coefficients. Their largest magnitudes for η and C insertions are 0.63476 and 0.00010709. Reconstructing the matrix and diagonalizing it recovers the three angles, δ=177° and a mass sum of 0.060061 eV. This demonstrates representability of the inputs. It has no predictive power for those parameters. The charged-lepton mass fit, sterile-state history and flavor-changing processes are untested.

### Local curvature and energy

Allow the three operators η M C₊ B, η C₋ X A and η P C₋ A. Without η suppression the first alone gives a formal A translation of 2.46e+13 GeV. Retain the V155 drivers, its dressed X A² coupling and the other singlet terms. Solve for S₊, S₋, D, C₊, C₋, D_c, J, X, A and B with canonical rigid F squares, a U(1)_F D square at coupling 0.3, no Fayet–Iliopoulos term and local quadratic X curvatures from V154. The spectator masses are evaluated at nonzero wall VEVs. No constants are readjusted.

The 20-real-field block has **19 positive directions, one gauge zero and no negative directions**. The sign count holds when each of the three source coefficients is rescaled by the same factor of 0, −1 or 10. At the central point A=-6.4178 GeV, B=-7.5522 GeV. The first positive mass is 8.3668e+06 GeV. The solver checks the U(1)_F null vector. Independent complex-field differentiation tests both curvature blocks.

**The local minimum is energetically incompatible with the unchanged cold history.** Its potential rises by 2.9053e+19 GeV⁴ relative to the zero-source point. This is 7.948e+05 times the radiation energy density at 1 TeV. In the unmodified reference history the total background energy drops through this value at a bath temperature near 3961.5 GeV. Treat this as a breakdown diagnostic. The original history cannot be used beyond that point without a new energy calculation.

### Stronger analytic control

As a separate stress test assign formal mod-four charges −1 to C and η, +1 to the light neutrino conjugates, +2 to D_c,J and −2 to ρ=(u_F/M)². The existing charge-two S fields are neutral under this rule. The two breaking constraints then use ρM² and ρM. Both neutrino dressings remain allowed. In an analytic superpotential with only these charged insertions, a unit-F source requires an odd number of C fields. A single η C factor has residue two. The leading allowed η C ρ or η C³ terms suppress the three sources by an additional 4.0406e-18.

The resulting B source is 6.0304e-08 GeV². Repeating the solve gives an energy change of 4.7433e-16 GeV⁴. This suppression applies to those three sources and assumes no inverse powers from integrating out fields.

### An allowed coupling to X

Consider g X C₊ C₋ with X neutral under the extra rule. For a formal Z_(2n) symmetry the product C₊ C₋ has charge −2. If ρ is the only charged coefficient at η=0, its lowest allowed power here is n−1. Set g=ρ^(n−1) with unit prefactor. Both the original alignment constraints and neutrino dressings remain allowed at orders four and six. This tests one independent operator at a time.

For the branch with A=B=0 write s=C₊ C₋. At real g the two relevant F squares satisfy

    |s−u_F²|² + |f+g s|² = (1+g²)|s−s₀|² + (f+g u_F²)²/(1+g²)
    s₀ = (u_F²−g f)/(1+g²).

D_c=−g X cancels the corresponding C derivatives. With X at the old local minimum, the remaining alignment constraints and gauge D term can relax. The ten-field solver reproduces s₀ and the energy shift on this branch for both signs of g. The local curvature count remains unchanged.

| Extra rule | Unit positive coupling | Relaxed energy shift in GeV⁴ | Shift divided by radiation at 1 TeV |
| --- | --- | ---: | ---: |
| Z₄ | ρ | 8.2613e+14 | 22.6 |
| Z₆ | ρ² | 0.003338 | 9.131e-17 |

The fourfold rule still allows a shift large enough to disrupt the reference history. The sixfold rule suppresses this particular interaction below that threshold. Neither rule has been established microscopically. Other operators, including a constant correction to f proportional to M²ρⁿ, have independent coefficients.

### Kähler corrections that survive both rules

- X† B C₊ η†/M is allowed in the Kähler potential. Inserting the X auxiliary gives a B source of order 0.0006165 GeV². Scaling all three operators to that order gives the separate energy check 4.957e-08 GeV⁴.
- The neutral term d_K |X|² (|C₊|²+|C₋|²)/M² is also allowed. With d_K=1 the frozen inverse X metric alone changes the F energy by -8.4454e+18 GeV⁴. Without compensation, keeping this contribution below the radiation density at 1 TeV would require |d_K| of order 4.328e-06 or smaller. Matching the observed vacuum energy would impose a far stronger constraint.

## Decision

The direct decay and flavor calculations provide conditional examples. **Do not promote the homogeneous reheating history or the uncorrected flavor vacuum to a completed solution.** The next dynamical test is nonlinear evolution of the inflaton fluctuations with an energy-conserving source for the radiation bath. The separate vacuum test is to derive the allowed mixed Kähler coefficient and its energy compensation from the same wall action. The full thermal, flavor, gravity and compactification checks remain open. No gate closes.

Certificate SHA-256 core `9780dd02052b1ae007696f0d46a5687e3d6f9dac38865406262c1b6d1635395d`.
