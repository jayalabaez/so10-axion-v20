# V150. A visible scalar stability test for the compact model

**A single change in the messenger couplings gives a global minimum of the specified visible tree potential.** The combined local calculation has 159 positive scalar directions and three electroweak gauge directions. It retains the sign count after adding the leading top and stop correction and refitting. The result leaves important gaps in the full compact theory, particularly the origin of μ, other quantum corrections and the cosmological constant.

## What changed

[V149](SUSY_V149_KK_AND_FLUX_RELAXATION_AUDIT.md) had a positive 64-mode Hessian for selected hidden, modulus and wall fields. It omitted the light Higgs and matter scalars. Its visible running used a wino mass for the heavy Higgs and higgsino thresholds and gauge-only sfermion masses. Here the low-energy visible approximation is the two-Higgs MSSM with three families of Q, Uᶜ, Dᶜ, L and Eᶜ. Only the third-family Yukawa entries are nonzero. Additional neutral singlets, including right-handed neutrinos, are outside this calculation.

Keep all seven charged singlet pairs, five weak adjoints and three color adjoints in the running. Couple only two of the three color adjoints to X N₀. Give the third a constant supersymmetric mass at the same threshold. The new coupling matrix is a choice. No new representation or anomaly contribution is introduced. A microscopic selection rule and the fate of the spectator relic remain open.

| Quantity | All active | Redesign |
| --- | ---: | ---: |
| Messenger indices in the gauge running | (8.4, 10, 9) | (8.4, 10, 9) |
| Indices that transmit supersymmetry breaking | (8.4, 10, 9) | (8.4, 10, 6) |
| Split chiral components | 53 | 45 |
| Weighted index in the KK diagram | 110.4 | 86.4 |

The smaller color contribution reduces the stop soft masses. The top Yukawa then drives the up-type Higgs mass squared less negative during downward evolution. This matters along directions where the positive supersymmetric μ contribution can cancel.

## A diagnostic the local Hessian missed

Let h=|Hᵤ⁰| and H_d=0. Set the charged left and right tau amplitudes to e with e²=|μ| h/y_τ, and give a different family sneutrino amplitude √(h²+e²). Choose the phase of the right tau field to cancel F_Hd. The F and D terms vanish. In TeV units the exact tree potential on this path is

    V = (m_Hu² + m_L1²) h² + (m_L1² + m_L3² + m_E3²) |μ| h / y_τ.

With all three color adjoints active the coefficient of h² is -6.0766 TeV². Holding the couplings at 10 TeV gives an unbounded polynomial despite a positive physical local Hessian. This control adds a specified soft sector to the previous field content. It does not establish a physical runaway of V149. In fact the running coefficient turns positive at a renormalization scale of 18.070 TeV, well below the fixed-coefficient zero of the potential at h≈839.42 TeV. Field-dependent running and loop corrections matter there. See [Casas, Lleyda and Muñoz on UFB-3](https://arxiv.org/abs/hep-ph/9507294).

The redesigned coefficient at 10 TeV is **+37.3551 TeV²**. The proof below also tests paths away from this particular ray.

## Gauge and Higgs boundary conditions

Use [V145 gauge mediation](SUSY_V145_RADIATIVE_WALL_AND_BREAKING_AUDIT.md), Λ_G=400 TeV and S_i=8π²/g_i². For active indices n_i use M_i=n_i Λ_G/(2 S_i) and m_r²=2 Σ C_i(r) n_i [Λ_G/(2 S_i)]² at the messenger threshold. Choose A_t=A_b=A_τ=B=0 there, where b=μ B. Use the one-loop soft equations with S=Tr(Y m²)=0, the one-loop gaugino ratio M_i/g_i² and the one-loop third-family Yukawa equations. Gauge actions run at two loops, including third-family Yukawas below the common heavy scale M and all messenger representations above their threshold. Keep the projected one-loop upper-wall matching. Messenger Yukawa contributions to gauge running and finite supersymmetric thresholds are omitted. [Soft equations and electroweak conventions](https://arxiv.org/abs/hep-ph/9709356) · [Gauge beta functions](https://arxiv.org/abs/hep-ph/9311340)

Retain the V144 top input and gauge conversion at 10 TeV. Take the illustrative SM bottom and tau Yukawas at that pivot to be 0.014 and 0.010. Convert to MSSM values with the fitted tan β. Iterate the three low gauge thresholds, the three matching scales and tan β together. Use separate masses for each sfermion representation and family, the gauginos, higgsinos and the heavy scalar doublet in the threshold logs. The last two contributions are (2/5, 2/3, 0) log(|μ|/Q) and (1/10, 1/6, 0) log(m_A/Q). Threshold masses are running estimates in the unbroken-group approximation.

Set u²+d²=(174 GeV)² and tan β=u/d. This is an input. Determine |μ| from the two neutral Higgs equations and choose the negative sign on the branch with radiatively generated B<0. Require b=μ B to reproduce the remaining neutral equation. With m_Z²=(g₂²+g_Y²)(u²+d²)/2 at the pivot and t=tan β,

    μ² = (m̄_Hd² − t² m̄_Hu²)/(t²−1) − m_Z²/2,
    b = t (m̄_Hu² + m̄_Hd² + 2μ²)/(1+t²).

The bar includes the appropriate loop tadpole divided by twice the corresponding VEV when enabled. The μ operator is a new effective input in the light sector. The [V138 weights](SUSY_V138_HEXAGONAL_SINGLET_REDESIGN_AUDIT.md) allow a bilinear dressed with a weight-two X₊ field. Its coefficient and suppression in the light kernel have not been derived. The loop fit requires μ≈-4.39 TeV at the messenger scale. The ratio 2 μ²/m_Z²≈4674 measures the size of one term in the cancellation at the pivot. This calculation has not explained the electroweak hierarchy.

| Model | tan β | μ (TeV) | b (TeV²) | Wall scale / M | Lightest visible curvature mass (GeV) |
| --- | ---: | ---: | ---: | ---: | ---: |
| All active, tree | 17.4138 | -7.6713 | 5.7211 | 7.3023 | 88.893 |
| Redesign, tree | 11.2105 | -4.0859 | 5.9857 | 7.0170 | 88.227 |
| Redesign, top and stops | 10.7194 | -4.3333 | 6.3638 | 6.9949 | 127.343 |

The loop fit gives messenger scale 5.1115e+11 GeV and M=4.9748e+15 GeV. The running bino, wino and gluino masses are 4.796, 10.018 and 13.685 TeV. The lightest tree neutralino is 4.331 TeV. The certificate includes all four neutralino and both chargino singular values.

## Global result for the visible tree polynomial

Hold the hidden background fixed and use the fitted tree parameters. The potential is the sum of the F and gauge D squares for

    W = μ Hᵤ·H_d + y_t Q·Hᵤ Uᶜ − y_b Q·H_d Dᶜ − y_τ L·H_d Eᶜ,

plus diagonal soft masses, the same three Yukawa monomials weighted by their A parameters, b Hᵤ·H_d, and conjugates of the holomorphic soft terms. Q,L in W refer to the third family. Here F_i denotes ∂W/∂φ_i. The proof allows arbitrary complex fields and color orientations in all three families.

### 1. Excluding large fields

Use an SU(2) transformation to write Hᵤ=(0,h), h≥0, and let k=‖H_d‖. For a real parameter s the three soft cubics are exactly the real part times two of

    s Q·F_Q + (A_t−s) Uᶜ F_U + (A_b−s) Dᶜ F_D + A_τ L·F_L.

These are contractions of each field with its derivative. Complete the corresponding F squares. The costs in Q,U,D,L,E mass squared are s²,(A_t−s)²,(A_b−s)²,A_τ²,0. Take s=−5 TeV and conservatively subtract the costs from the minimum mass squared of each representation over generations. Denote the resulting reserves by R_i. They are bounded below by (136,77,89,40,12) TeV² in the tested tree inputs.

Bound the b term from below by −b(h²/2+2k²). Put A=b/2−m_Hu², D=m_Hd²−2b, and S=k²+Σ(‖Q‖²+‖L‖²). Discard the two nonnegative Higgs F squares and keep the third SU(2) D square. Then

    V ≥ −A h² + D k²,
    V ≥ −A h² + C S + g₂² max(h²−S,0)²/8
      ≥ (C−A)h² − 2 C²/g₂²,

where any C≤min(D,R_Q,R_L) is sufficient. In the central tree fit A=19.1572, D=38.4412 TeV². Even rounding to A≤22, C=D_lower=38 TeV² and g₂²≥0.39, any point below zero must have h²<464 and k²<270 TeV². These rational bounds are deliberately loose. The electroweak minimum has V=-5.89177e-05 TeV⁴.

### 2. The remaining finite region

Expand the D squares about their electroweak values, retaining the linear terms and their nonnegative square remainders. Write H_d=(d₀,d₋) in the chosen gauge. Neutral stationarity and the μ² terms give the following Higgs terms in V−V_EW after the D shift

    (b/t)|h−t d₀|² + [b t + g₂² (u²−d²)/2] |d₋|².

All sfermion D shifts have magnitude below 1 TeV². Keep the same F completions as in step 1. Expand the Higgs F terms instead of discarding them. Their cross terms can lower the potential by at most

    2|μ| [ y_t k ‖Q‖ ‖U‖ + y_b h ‖Q‖ ‖D‖ + y_τ h ‖L‖ ‖E‖ ].

This uses the Cauchy inequality and discards only the residual nonnegative Yukawa squares. Let r_i=R_i−1 in TeV². The two coupled quadratics in scalar norms are positive definite whenever

    |μ|² [(y_t k)²/r_U + (y_b h)²/r_D] / r_Q < 1,
    |μ|² (y_τ h)² / (r_L r_E) < 1.

Using |μ|≤4.4 TeV and Yukawa ceilings (0.82,0.17,0.12) gives upper bounds 14605382/40078125 and 61248/203125, both below 0.37. The rational inequalities cover all three separately fitted tree samples at the central and ±2% top inputs. They are sufficient conditions on a potential, without a rigorous error enclosure of the running itself.

Equality requires all sfermions to vanish, d₋=0 and h=t d₀. The D remainder then fixes the magnitude because t>1. This proves global minimality up to electroweak gauge rotations for the stated polynomial. It does not cover a moving hidden background, additional operators, lighter-family Yukawas or the quantum potential.

## Local quantum and hidden-sector checks

The visible Hessian is reconstructed by polarizing the full quartic in 98 real canonical directions. Combining two displacement sizes cancels the fourth-order term. Independent neutral and charged Higgs, sneutrino and mixed sfermion formulas reproduce the tree eigenvalues. Three explicit gauge tangents annihilate the mass matrix and its hidden mixing.

For a second fit add the leading top and stop potential at Q=10 TeV

    ΔV = 3 [Tr K(M_stop²) − 2 K(m_t²)]/(32π²),
    K(s) = s² [log(s/Q²) − 3/2].

Use the full Q₃ doublet and the conjugate up singlet in the scalar operator so charged Higgs variations retain the weak gauge orbit. The loop keeps the top Yukawa and its mixing, omitting electroweak D terms inside the determinant. Derivatives of the matrix trace use divided differences. This is a Higgs and spurion effective potential. It omits other self-energies and does not compute the dependence of the one-loop functional on arbitrary squark and slepton backgrounds. [Effective potential method](https://arxiv.org/abs/hep-ph/9709356) · [Stop threshold corrections](https://arxiv.org/abs/hep-ph/0104047)

The original tree fit has top and stop tadpole shifts of -1.953 and -1.193 TeV² in the two Higgs equations. Keeping the tree parameters would miss stationarity. In the refit a ±2% top-input change moves the light visible curvature mass from 124.95 to 129.84 GeV. The comparison with the [measured Higgs boson](https://pdg.lbl.gov/2025/reviews/rpp2025-rev-higgs-boson.pdf) requires momentum-dependent self-energies, finite threshold matching and higher-order running. The central value is not a pole-mass prediction.

### Coupling the two sectors

Rebuild the V149 messenger Coleman-Weinberg term and KK winding term with 45 split components and index 86.4. Keep κ=0.20 and c=1/2. Refit the bare messenger mass and f to restore the visible messenger and mediation targets after the hidden shift. Parameterize the leading coupling to visible soft terms by a complex spurion z proportional to N₀/(m₀+κ X N₀), normalized to one at the stationary fields. Multiply A and B by z and scalar soft masses squared by |z|². Differentiate the stop loop with the same prescription. This is a local ansatz at fixed running couplings. The independent response of μ, wavefunctions, couplings and additional gravity-mediated soft terms is unknown.

The coupled solve includes the visible contribution to the X and N₀ tadpoles. For the continuous branch, vary the two V148 volume coefficients at equal flux and freeze them for the local Hessian. In fixed momentum sectors solve the field equations without imposing cancellation. Each comparison restores the same two visible matching targets. Apply the Schur complement of the 64-dimensional positive hidden matrix in canonical units. The correction to the visible matrix has norm 5.483e-26 TeV² in the loop fit. A Schur complement establishes the sign count, without identifying its individual eigenvalues as full mixed masses.

| Joint fit | Positive | Gauge zero | Negative | Gauge residual | Vacuum energy (GeV⁴) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Continuous, tree | 159 | 3 | 0 | 1.93e-08 | Constrained to zero |
| Continuous, top and stops | 159 | 3 | 0 | 1.88e-08 | Constrained to zero |
| Compact wall 0, bulk 0 | 159 | 3 | 0 | 2.97e-08 | 2.178e+35 |
| Compact wall −1, bulk 0 | 159 | 3 | 0 | 2.73e-09 | -8.273e+35 |

The signed winding contribution in the loop fit is -1.094e+35 GeV⁴. The continuous coefficients are additional global assumptions. Both compact examples leave a large energy. The two compact rows use their own small messenger refits and cannot be used as an exact membrane transition at fixed microscopic couplings. Nothing here supplies a flux selection mechanism.

## Gate assessment

**All eight inherited gates remain open.** The [V22 ledger](SUSY_V22_G1_G8_GATE_LEDGER.md) and the later [compactification program](SUSY_V103_MULTIPATH_G1_FRONTIER_MASTER_AUDIT.md) used different tasks under some of the same numbers. The table records the V22 objectives alongside current obstacles. The V143 Spin-c(14) branch has a different field space. No result here is transferred as a certificate for the original V22 action.

| Gate | V22 objective | Remaining work for a complete successor |
| --- | --- | --- |
| G1 | Operator contract | Fix the full wall and bulk action, allowed spurions, kinetic terms, messenger selection and regulator. |
| G2 | Component projection | Derive normalized light and heavy couplings, gravity and neutral fields, projectors and the nonlinear supersymmetric completion. |
| G3 | Global F, D and soft vacuum | Extend the visible bound to coupled backgrounds, additional fields, competing messenger branches and the quantum potential. |
| G4 | Protected weak hierarchy | Explain μ and the weak scale, control soft and Kähler corrections, and verify the global anomaly and inflow conditions. |
| G5 | Gauge quotient and physical phases | Include every gauge, tensor and axion direction, defects, the full determinant and global gluing. |
| G6 | Running and matching | Complete the KK operators and finite thresholds. Test perturbativity, the flavor matrices and higher-loop soft running. |
| G7 | Pole spectrum | Compute self-energies, spectator decays, relic abundances and cosmological stability. |
| G8 | Proton lifetime | Supply one ultraviolet completion with its physical mediators, flavor fit, Wilson coefficients, global geometry and experimental comparison. |

The next stringent stability test is the lower messenger-condensate branch. Its mass can vanish near X=−m₀/(κ N₀), where the integrated-out loop used here ceases to apply. Restore the messenger fields there and test the tunneling path before assigning a vacuum lifetime. The separate problem of selecting a small cosmological constant remains unresolved.

Certificate SHA-256 core `7cf695d915762bcfcc5ff6a9f7d9c7b15fa07892af906b370f7baf792357f122`.
