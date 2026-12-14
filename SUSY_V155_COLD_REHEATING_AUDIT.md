# V155. Gravitino production during cold reheating

**A cold start leaves room in the gravitino budget under explicit assumptions.** At a nominal reheating temperature of 1 TeV the included channels produce 2.693e-11 gravitinos per unit entropy, or **1.28%** of the full dark matter allowance. The direct inflaton branching fraction to gravitino pairs would have to stay near or below 1.46e-06 in this example. Its value has not been derived.

The second result is independent. A proposed flavor gauge symmetry allows singlet decay while forbidding the dangerous linear sources in [V154](SUSY_V154_HIGGS_PORTAL_AUDIT.md). Its exact sign imposes a lepton texture that still needs a realistic completion.

## From the hot obstruction to a cold initial condition

[V154](SUSY_V154_HIGGS_PORTAL_AUDIT.md) excluded a stable, relativistically decoupled and undiluted thermal gravitino population. Here take zero initial gravitinos and no pre-existing singlet condensate apart from the X displacement estimated below. Use the [V150 top and stop point](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) and the same single breaking scale f=1.0223e+18 GeV². A stable gravitino of mass 0.20992 GeV can account for at most Y=n/s=2.0961e-09 if it saturates the [observed energy per entropy](https://arxiv.org/pdf/1806.07396#page=83). A nonzero axion fraction would reduce this allowance.

![Computed yields under gradual and instantaneous reheating](SUSY_V155_COLD_REHEATING_AUDIT.svg)

The three yield columns refer to the gradual history. The final two columns give the combined fraction for each history separately.

| Nominal T_R (TeV) | Peak T (TeV) | Decays | Associated scattering | Late sleptons | Gradual | Instantaneous |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.5 | 32.8 | 7.352e-13 | 2.469e-17 | 3.901e-12 | 0.221% | 0.248% |
| 1 | 46.6 | 2.302e-11 | 2.034e-15 | 3.91e-12 | 1.28% | 2.11% |
| 2 | 67.1 | 4.679e-10 | 1.197e-13 | 3.91e-12 | 22.5% | 50.3% |
| 3 | 83.8 | 1.702e-09 | 9.631e-13 | 3.91e-12 | 81.4% | 150% |
| 5 | 111 | 4.384e-09 | 7.561e-12 | 3.91e-12 | 210% | 283% |
| 10 | 160 | 7.051e-09 | 5.128e-11 | 3.91e-12 | 339% | 368% |

The calculated sum crosses the allowance at **3.26 TeV** for gradual reheating and **2.51 TeV** for instantaneous reheating. These are diagnostics for a subset of processes. Entropy production can dilute particles made during the early high-temperature interval. This competes with the larger maximum temperature, as in [Garcia et al.](https://arxiv.org/abs/1709.01549). At 1 TeV changing the initial Hubble rate from 10⁻⁶ to 10⁻³ GeV shifts the peak from 14.9 to 82.8 TeV and changes the displayed yield by less than 0.01%.

### Thermal bath and expansion

Model the post-inflationary energy as a pressureless component of mass 1e+06 GeV and initial Hubble rate 0.0001 GeV. These are chosen parameters. Define Γ_φ=H_rad(T_R), start at a=1 with ρ_R=0 and assume rapid conversion of decay products into a thermal bath. Use the reduced Planck mass F_P. Evolve

    dρ_φ/dt = −(3H+Γ_φ)ρ_φ
    dρ_R/dt = −3H(ρ_R+P_R)+Γ_φ ρ_φ
    H² = (ρ_R+ρ_φ)/(3 F_P²).

At Γ_φ Δt=40 the remaining comoving parent fraction is exp(−40). Join to constant comoving entropy and integrate to 5 GeV. The instantaneous control starts directly in radiation at T_R. For reaction density γ the yield contribution is ∫a³ γ d ln a / (H S_final), where S_final is the final comoving entropy. The calculation tracks changes in both energy density and entropy.

The ideal gas includes 86.25 effective light Standard Model degrees, smooth vacuum-mass thresholds for W, Z, the Higgs and top, 90 sfermion degrees, four heavy Higgs components, 24 gaugino and eight higgsino degrees. At high T this gives 228.75. The calculated effective entropy count at 1 TeV is 110.540. Each degree contributes z² Σ σ_j K₂(jz)/(2π² j²) to P/T⁴, z=M/T. The trace (ρ−3P)/T⁴ is z³ Σ σ_j K₁(jz)/(2π² j). The signs are positive for bosons and alternate starting positive for fermions.

Use unbroken-group masses at the 10 TeV pivot for superpartners. The scalar heavy doublet has M_A²=b(tan β+cot β). Light Standard Model thresholds are approximate, particularly during electroweak symmetry restoration. Thermal self-energies, interaction corrections to the equation of state, hidden sector heating and delayed thermalization are omitted.

### Production and late decays

For a parent with d degrees and rest width Γ, use γ/T⁴=d(Γ/T) z² Σ σ_j K₁(jz)/(2π² j). The vacuum [goldstino coupling](https://arxiv.org/pdf/hep-ph/9709356#page=82) gives Γ=M⁵/(16π f²) times the fourth power of 1−m_daughter²/M². Include heavy Higgs decay to the higgsinos and project the higgsinos onto the one light scalar doublet with half the full weight. Ignore final-state statistical factors. Switching to one Boltzmann term, fixed g★=240 and the V154 parent list reproduces the earlier decay calculation. Replacing f by √3 F_P m₃/₂ as a normalization stress test rescales the direct production rates by 1.333 and moves the gradual crossing to 2.91 TeV with the late slepton addition held fixed. The continuous vacuum-energy prescription does not guarantee that replacement.

For associated production use two massless initial particles and massive final superpartners. Include gauge boson pairs and fermion–antifermion pairs producing a gaugino and a gravitino, plus gauge boson–fermion collisions producing a sfermion and a gravitino. Integrate the goldstino limit of [Klasen and Pignol, Eqs. 1, 3, 5 and 7](https://arxiv.org/pdf/hep-ph/0610160#page=4) with 3 F_P² m₃/₂² replaced by f². Use the same group traces for the unbroken electroweak analogues with GUT-normalized hypercharge. For (gauge,gauge), (fermion,antifermion) and (fermion,gauge), the multiplicities after spin and color sums are 2d_A C_A, 2d_R C_R and 4d_R C_R per applicable term. Here d_R includes spectator multiplicities and each matter entry is one chiral representation. The first factor includes identical incoming particles. Abelian gauge self-interactions vanish.

For Boltzmann initial distributions use γ/T⁴ = T² ∫ w⁴ K₁(w) σ(T²w²) dw/(16π⁴), with multiplicities included once and w=√s/T starting at the final mass divided by T. The code integrates both scattering angle and energy. At 1 TeV nominal reheating the three gauge groups contribute 7.39e-16, 4.13e-16, 8.82e-16 in hypercharge, weak and color order. This is **partial scattering**. Initial superpartners, crossed reactions with infrared plasma screening, Yukawa scattering, finite-temperature cuts and nonthermal particles can change the result. No massless inclusive [high-temperature rate](https://arxiv.org/abs/hep-ph/0608344) is added on top of these diagrams.

The right stau is the lightest MSSM superpartner at about 3.526 TeV. Treat the three right sleptons and antiparticles as a common chemical system. Assume equilibrium until M_stau/T=12 on the cooling branch. The annihilation rate then exceeds H by 1.12e+06 in the central example. For the nonrelativistic control include opposite-charge annihilation into two hypercharge bosons and same-sign annihilation through Majorana bino exchange. The threshold coefficients for one charge assignment are

    a_opposite,ij = δ_ij g_Y⁴/(8π m_i²)
    a_same,ij = (1+δ_ij) g_Y⁴ M₁² (m_i+m_j)² / [8π m_i m_j (M₁²+m_i m_j)²].

The second expression uses the chirality-flipping bino propagator at momentum transfer −m_i m_j. Equal flavors have two contractions and identical final fermions. Average the two matrices with equal charge fractions and the equilibrium flavor weights. Evolve the logarithm of the comoving abundance with annihilation, inverse annihilation and decays. Count only the excess over the already integrated equilibrium decay source, then assign one gravitino per remaining slepton at 5 GeV. This assumes negligible subsequent annihilation. The crossing of twice equilibrium occurs near 147 GeV. The stau lifetime estimate is 6.341e-05 s.

At 1 TeV nominal reheating, omitting the bino diagram raises the late yield to 1.442e-11. Injecting one thermalizing right slepton per inflaton decay after the chemical start gives 3.91e-12 with both channels. These are sensitivity tests. The calculation omits full mixing, plasma dynamics at the electroweak crossover, other coannihilations, bound states, detailed cascades and a nucleosynthesis analysis.

## Initial X displacement and the remaining source budget

Take the cold real canonical displacement φ=√2 Re(X−X_cold) in a harmonic approximation with m_X=8.3668e+06 GeV from V154. Consider the explicit trial

    φ̈ + (3H+Γ_X) φ̇ + m_X² φ = c_φ ρ_φ/F_P + c_R κ ρ_R/(√2 M_mess).

The two coefficients are constant with magnitudes at most one. The source is assumed in this calculation. Use 0≤Γ_X≤1 GeV and start at rest at the matter-shifted minimum. The initial shift is at most 0.001045 GeV. A prior long-lived heavy field near that minimum could realize the start. An arbitrary initial condensate or an oscillatory inflaton coupling is outside this comparison.

To avoid stepping through trillions of oscillations set χ=a^(3/2)φ. For J equal to the source above, the supremum, initial absolute value and total variation of a^(3/2)J together are bounded by K=3ρ_initial[1/F_P+κ/(√2 M_mess)]. The scaled matter density decreases. The positive input into the scaled radiation density integrates to at most ρ_initial and its other derivative term is negative. This gives the variation bound even during heating.

For L=sup √(χ̇²+m_X²χ²), integration by parts of the driving term gives

    (1−ε)L²/2 ≤ E_initial + K L/m_X
    ε = [H_initial/2 + 3 Γ_max ln(a_end)/2]/m_X.

This uses 0≤P/ρ≤1/3 and bounds the frequency shift from expansion and damping. Retaining the positive dissipation integral and using φ̇=a^(−3/2)(χ̇−3Hχ/2) bounds the sum of comoving residual and dissipated energy by the squared positive root times 1+(3Γ_max H_initial+9 H_initial²/4)/m_X². This comparison concerns the linear equation through the 5 GeV endpoint.

In the 1 TeV case the canonical displacement stays below 4222 GeV, or 2.953e-06 in the V151 field coordinate. Assigning two gravitinos per oscillator quantum gives Y_X below 1.188e-12. For direct pairs the contribution is twice the branching fraction times the initial comoving inflaton number per final entropy, 0.0007094. The quoted branching allowance reserves the oscillator upper estimate and assumes no other uncounted source. [Direct gravitino production from inflaton decay](https://arxiv.org/abs/hep-ph/0603265) needs a specific inflaton action.

The entire scan stays far below the A,B and messenger masses. The assumed inflaton mass also lies below them. This suppresses thermal production and forbids direct on-shell production by an isolated inflaton. It does not constrain pre-existing relics or nonperturbative production.

## Independent redesign of the wall

The [V154 additive charge obstruction](SUSY_V154_HIGGS_PORTAL_AUDIT.md) still holds for its Higgs interaction. Replace that term in this branch. Introduce a wall U(1)_F with charges +1, −1, 0 on the three lepton doublet sectors, opposite charges on E and N including their mirror copies, and zero on quarks. Give A,B charges +1,−1. The remaining original fields are neutral. Use the family representations of [V133](SUSY_V133_SQUARE_REPAIR_AND_HEXAGONAL_VACUUM_AUDIT.md) with the [V143 pullback](SUSY_V143_TWO_HIDDEN_SECTOR_STABILIZATION_AUDIT.md).

| New chiral fields | F charge | Scalar normal weight |
| --- | --- | --- |
| S₊, S₋ | +2, −2 | 0 |
| Driver D | 0 | 2 |
| R₊, R₋ | +2, −2 | 2 |
| U,V | 0 | 0 |

Add a vector with gaugino normal weight one. Use D(S₊S₋−v_F²), N_wall R₊R₋ and P U V. Replace hXA²/2 by h(S₋/v_F)XA²/2. For equal real S expectations, zero driver, zero spectators and no Fayet–Iliopoulos term, the new rigid F and D equations vanish at A=B=0. The holomorphic mass matrix has rank six of seven. Its single null direction is the complex gauge orbit. The new D term supplies the real curvature and the vector eats the phase. The added fields have opposite normal contributions in aggregate. Without R₊,R₋,U,V the mixed F²-normal trace is −8. Including them cancels it and every tested new perturbative trace, including the original family gauge factors. This does not check all finite anomalies or the backreaction of a dynamical wall theory.

The surviving sign forbids B, X A, B H_u H_d and P A H_u H_d. The light interaction

    ΔW = (c/M) A E_e^c (L_τ · H_d)

is invariant even before breaking. It uses the original charged-lepton tensor with the e and τ family labels on different factors, including its old wall dressings. M is the V150 heavy scale. There is no new singlet tadpole from this term at a parity-preserving point. With zero sleptons the first derivatives of the new term start at quadratic order in the fluctuations after inserting the Higgs expectation value. No nonzero background auxiliary multiplies a quadratic potential correction from that term. The projected tree Hessian therefore retains the old local signs under the stated assumptions. Other allowed coefficients, gauge thresholds and the heavy breaking sector still require matching.

For a scalar mode of mass m_s with components (a,b), write D_A=hXa+mb as in V154. In massless three-body phase space the two-fermion and three-scalar channels sum to

    Γ_s = (c/M)² m_s (m_s² a²+|D_A|²)/(256π³),
    Γ_fermion = (c/M)² m_s³ a²/(128π³).

The integrals of 1 and of a massless pair invariant over the unit Dalitz triangle are 1/2 and 1/6. Count two weak components and the three choices of fermion pair, including conjugate channels. The final leptons can carry the conserved sign. These widths use the cold rigid spectrum and neglect visible masses and subleading soft vertices.

As a stress test reuse the large [V153 screened population](SUSY_V153_COUPLED_COOLING_AUDIT.md) and V154 late comparison. This population is **not** the initial condition of the cold scan.

| c | M/c (GeV) | Light lifetime (s) | Peak energy ratio estimate | Residual budget ratio estimate |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 4.975e+15 | 2.018e-17 | 0.3283 | 9.213e+12 |
| 5 | 9.95e+14 | 8.074e-19 | 0.06575 | 4.645e-12 |

The c=5 example passes the stated late test. The c=1 estimate fails the expansion check and is inconclusive. Neither coefficient was derived. The sign also forbids e–τ and μ–τ mixing in ordinary charged-lepton and neutrino mass matrices with even Higgs fields. The exact texture therefore cannot describe [observed three-family mixing](https://pdg.lbl.gov/2024/download/db2024.pdf#page=229) by itself. A realistic breaking pattern must be checked again for the linear sources it regenerates.

## Decision

**Keep the 1 TeV history for further testing.** Its small computed yield leaves room for additional sources. It does not explain the full dark matter density. The next decisive checks are direct gravitino production in an explicit inflation sector, the missing thermal scattering channels and a lepton mixing mechanism with controlled symmetry breaking. The hot pressure discrepancy, the full vacuum lifetime, compact flux selection and radiative vacuum energy remain unresolved. All eight gates stay open.

Certificate SHA-256 core `889c8b4731ae42ec7e10e0a4a09eefa4f1eeaadee8fffd3ea9b3260210782a4b`.
