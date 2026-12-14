# V154. Can the singlets decay without losing the cold vacuum?

**The proposed Higgs coupling removes the stable A,B abundance in the screened example and keeps a local minimum.** Two obstacles remain. Other allowed wall sources could move the vacuum substantially. A relativistic thermal population of stable longitudinal gravitinos would exceed the entire dark matter budget by about 8.28e+05 times.

## Which interaction is allowed?

The [V153 excess](SUSY_V153_COUPLED_COOLING_AUDIT.md) relied on an accidental sign flip of A and B. Use the actual [V138 wall rule](SUSY_V138_HEXAGONAL_SINGLET_REDESIGN_AUDIT.md), [V143 Higgs orbit](SUSY_V143_TWO_HIDDEN_SECTOR_STABILIZATION_AUDIT.md) and [V145 singlets](SUSY_V145_RADIATIVE_WALL_AND_BREAKING_AUDIT.md). Work in the projected four-dimensional action. The preserved superspace coordinate has weight one. X, A, B and P=X₊ at the Higgs site have scalar weights 2, 0, 2 and 2. The Higgs doublets have weight zero. Their external charges +6 and −6 cancel. Intrinsic wall characters compensate weight plus external charge modulo three. Each superpotential term below has total weight two, zero external charge and the compensating character two.

The old mass matrix H−iI has rank 12. Its restriction between the two light kernels vanishes. An independent identity contraction of the opposite-charge vectors has rank two between its left and right kernels, giving the light invariant C=H_u·H_d. This distinction matters for a nonzero decay. No new multiplet is introduced. The projected checks do not establish a UV selection rule.

**Two options were tested.**

- B C is allowed directly. With coefficient λ, take H_u⁰=r, H_d⁰=i r, A=i a and B=−h X A/m. Set a²=2f/h and r²=m a/λ. Then F_X, F_A, F_B and the visible D terms vanish. At fixed cold X with λ=1e-07, r=6.1097e+12 GeV. The remaining Higgs and soft cost is 0.0025707 f². This is a lower direction in the fixed-coefficient tree extrapolation. It does not establish a tunneling rate, and the running at these large fields is uncertain.
- A C by itself has weight zero. Choose **ΔW=λ(P/⟨P⟩) A C** with λ=1e-07. This is a new assumption. Freeze the wall expectation value at the [V150](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) point. Now F_B=m A still forbids canceling F_X through A on the zero-messenger branch.

For a flat pair of bulk zero modes normalized on the quotient of area V, a local operator c P A H₊ H₋/Λ³ would give λ=c⟨P⟩/(VΛ³). Taking ⟨P⟩=M, Λ=30M and the V141 quotient area gives c=4.5586e-05. This is an illustrative normalization. The compactification has not predicted c.

### Why a small coupling is insufficient by itself

A linear B source, X A mixing and A times a messenger bilinear are also allowed by these wall weights. The real messenger pair is too heavy for an on-shell decay. To isolate the Higgs mechanism set the other odd superpotential coefficients to zero at matching.

There is a stronger restriction on protecting that choice. For an additive charge, including a finite or R charge, let the superpotential charge be w. Keep f,m,h neutral, allow both P C and λ P A C with the same dressing, and allow λ to carry a charge. Then

    X=w,   2A=0,   A+B=w,   λ+A=0
    λ+B=w,   λ+X+A=w.

Here the letters denote charges only. The last two identities follow without dividing by two. Thus this class of symmetries also permits the dangerous sources at the same spurion order. The certificate records the integer row combinations. Additional locality restrictions, charged coefficients or a different origin for μ can change this conclusion.

For example, adding t_B B is equivalent to translating A by −t_B/m. It induces shifts in μ, f and the X A mixing. The stress choice t_B=λM² would shift |μ| by 1.224e+08 GeV and f by 4.396e+11 times its reference value. This is a sensitivity test, with no claim that a loop generates that superpotential coefficient.

## Decays, inverse reactions and cooling

For real X use the V153 scalar eigenvectors (a,b) in the two CP blocks. Write D=hXa+mb. With both doublet components and conjugate channels included, the direct widths for mass M_s are

    Γ(HH) = λ² [D² + 4 μ² a² × indicator(CP even)] / (8π M_s)
    Γ(higgsino pairs) = λ² M_s a² / (8π)
    Γ(Weyl → Higgs + higgsino) = λ² M_s a² / (4π).

The first two rows apply to real scalars. Use massless final-state phase space and canonical fields. The scalar trilinear comes from the cross term in |hXA+mB+λC|². The CP labels below are independent of the accidental sign symmetry. These are direct widths. V153 conversions into lighter singlets and a goldstino remain in the network.

| Mode | Mass (GeV) | A probability | Direct width (GeV) |
| --- | ---: | ---: | ---: |
| odd | 1.86003e+09 | 0.97067 | 7.3674e-07 |
| Weyl | 1.99529e+09 | 0.49331 | 7.8328e-07 |
| even | 2.0175e+09 | 0.02882 | 7.9914e-07 |
| odd | 2.02686e+09 | 0.02933 | 8.101e-07 |
| Weyl | 2.0494e+09 | 0.50669 | 8.2634e-07 |
| even | 2.17355e+09 | 0.97118 | 8.687e-07 |

The lightest state has lifetime **8.934e-19 s** from these channels. Its higgsino branching fraction is 97.507%. A daughter population therefore needs its own cosmological check.

Repeat the V153 central histories from t=T/√f=0.85 and x=−Re X/√f=0.1. In the equation for q_i=n_i/T³ add −Γ_i L_i(q_i−q_i^eq)/√f per unit dimensionless time, with L_i=K₁(M_i/T)/K₂(M_i/T). Use the running background masses and mixings at every step. All four identical scalar pair reactions, the singlet conversion currents, the radiation model and damping Γ_X=T are retained. The Higgs reservoir has unit fugacity. Vacuum vertices omit hot phase-space blocking, plasma masses and any further scatterings.

The hard pressure branch exits at x=200 and t=0.814672. The screened branch reaches x=46.2 and returns to **x=0.08971872 at t=0.08**, with Y=n/s=1.91903e-05. The pressure uncertainty persists. A separate high-temperature Higgs trace T²|μ+λA|²/2 gives a real A displacement below 4.65e-05 GeV at the start with relaxed B. This small correction is omitted from the hot equations.

### A bound through the epoch of possible singlet domination

Follow the screened population from T₀=8.0887e+07 GeV to the temperature T_d=4M_l Y₀/3=47593 GeV where the lightest mass M_l would dominate if the number were conserved. The slowest cold direct width equals H_rad at **5.9134e+05 GeV**. The following comparison tests the finite decay time.

Take the same fixed g★=240, s/T³=2π²g★/45 and H_rad=R T² as in V153. Assume adiabatic cooling, H_rad≤H≤1.1 H_rad, kinetic equilibrium, cold masses and direct widths within 20% of the displayed rates. Retain the V153 effective cap 16√(πz)/M_l² on summed pair annihilation, with z=M_l/T. This bounds inverse pair production by detailed balance. Omit pair losses. Conversions conserve the total q. Set G=0.8 min(Γ_i) K₁(z₀)/K₂(z₀) and J=1.2 max(Γ_i).

    dq/dz ≤ −G z q/(1.1 R M_l²) + J z Φ/(R M_l²) + M_l ⟨σv⟩_cap Φ²/(R z²)
    Φ = 8 z² √(π/(2z)) exp(−z+2/z)/(2π²).

Φ bounds the eight equilibrium degrees using the integral representation of K₂ and cosh u≥1+u²/2. Integrate the two positive terms from z₀ to infinity, bounding their polynomial factors by the tangent to their logarithms. From z=100 on, damp that entire initial overestimate by exp[−G(z²−100²)/(2.2 R M_l²)] and add the undamped positive tail starting at 100. The resulting **Y at T_d is below 2.595e-28**. Even assigning the largest singlet mass to every survivor, this is below 1.282e-09 of the dark matter budget.

Using mean energy ≤M_max+3T and maximizing the damped mass term separately bounds the singlet-to-radiation energy ratio by 0.06985. This is consistent with the expansion allowance for the singlets. The comparison assumes the specified bath and does not solve for entropy production or the energy in every daughter species.

## Tadpoles and the local vacuum

Use the [V150 visible potential](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) at its fixed pivot inputs, the additive [V151 cold X potential](SUSY_V151_MESSENGER_ESCAPE_AUDIT.md) and the V153 rigid singlet masses. Hold moduli and wall fields fixed. The relevant additional tree terms, apart from the substitution μ→μ+λA, are

    |f+hA²/2|²−f² + m²|A|² + |D_A+λC|²,     D_A=hXA+mB.

Include two specific quantum corrections.

1. For a visible soft logarithm set L=ln[(10 TeV/M_mess)²]/(8π²). The Higgs supertrace gives 2 Re[T_A A+T_C D_A] with T_A=Lλμ(m_u²+m_d²), T_C=Lλ b_soft. Use the V150 soft masses at the pivot. This estimates a running effect with zero independent linear boundary terms. It omits finite UV contributions.
2. Match the finite one-loop shift of the two Higgs soft masses from A,B at leading order in λ² with the light masses dropped inside this threshold. Write W₂=[[hX,m],[m,0]], v=(hX,m), E_s=W₂²+diag(s h f,0) and F_s=ln(E_s/Q²)−I. Define K_s=(E_s F_s)_AA+v F_s vᵀ. The shift is λ²(K_+ + K_− − 2K_0)/(32π²). The direct second derivative and mixing terms arise from turning on one Higgs component. An independent three-state supertrace checks this expression. At the cold point it gives **2.9228 GeV²**.

At fixed A and Higgs fields the minimizing B satisfies D_A=−λC−T_C. Completing the square moves b_soft to b_soft−λT_C. In the original A,B coordinates the linear coefficients are 1.5488e+07 and -5.7857e+08 GeV³. The remaining linear A coefficient is 6705 GeV³. The solution has A=-1.423e-15 GeV and B=1.4163e-10 GeV. Doubling or omitting this logarithm preserves the sign count.

Solve the neutral tadpoles and evaluate all 98 real visible directions plus four from A,B. Use the V150 top and stop determinant at the new background, including μ derivatives. The two eliminated B coordinates are positive squares. The two A directions are positive and the remaining visible Schur complement gives **99 positive, three gauge zero and zero negative directions in total**. The first positive Schur mass changes from 127.34 to 127.32 GeV. This is a local curvature test.

After B elimination, the explicit hXA dependence drops out of the tree square and its linear term. Restoring the X dependence of the matched Higgs threshold in the additive cold model gives positive X curvatures 7.0004e+13 and 7.0054e+13 GeV². The induced Schur correction has norm 4.162e-31 GeV². This test excludes new mixed loops and Kähler terms. It is separate from the V150 compact-sector Hessian.

For the coupling variations hold the central screened yield fixed at t=0.08. A ratio above one means the upper estimate is inconclusive by T_d.

| λ | T at H=minimum width (GeV) | Residual budget ratio, upper estimate | Higgs shift (GeV²) | v (GeV) | First positive Schur mass (GeV) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5e-08 | 2.957e+05 | 1.813e+08 | 0.7307 | 173.992134 | 127.33748 |
| 1e-07 | 5.913e+05 | 1.269e-09 | 2.9228 | 173.968610 | 127.32122 |
| 3e-07 | 1.774e+06 | 1.194e-28 | 26.305 | 173.717515 | 127.14767 |

## A separate gravitino constraint

The V153 bath treats the goldstino as a thermal reservoir. If those two helicities become stable longitudinal gravitinos that decouple while relativistic, their Fermi–Dirac yield is 135 ζ(3)/(4π⁴g★)=0.0017354. The V150 hierarchy gives m₃/₂=0.209916 GeV. Using the [observed dark matter energy per entropy](https://arxiv.org/pdf/1806.07396#page=83) of 0.44 eV allows Y≤2.0961e-09. Only 1.2079e-06 of the assumed thermal abundance would fit. This conclusion requires stable gravitinos and no later dilution. The rigid kinetic equations alone do not derive a thermal population in supergravity.

As a separate control start with zero gravitinos. Include only equilibrium gaugino and sfermion decays with unbroken-group masses at the pivot. Use the [goldstino width, Eq. 7.5.5](https://arxiv.org/pdf/hep-ph/9709356#page=82) Γ=M⁵/(16π f²) for massless Standard Model daughters, assuming the single breaking scale f of V150. The [integrated decay yield](https://arxiv.org/pdf/1806.07396#page=83) is d Γ ∫ z³ K₁(z) dz divided by 2π²(s/T³)H_rad(M), from z=M/T_R to infinity.

| T_R (GeV) | Gauge multiplet yield | Matter multiplet yield | Fraction of budget |
| ---: | ---: | ---: | ---: |
| 1000 | 1.738e-12 | 8.38e-12 | 0.0048268 |
| 10000 | 8.713e-10 | 2.727e-09 | 1.7168 |
| 8.0887e+07 | 9.684e-10 | 2.994e-09 | 1.8905 |

This control assumes fixed g★, Maxwell–Boltzmann parents, no mass thresholds in the bath and no initial coherent population. It omits [gauge scattering](https://arxiv.org/abs/hep-ph/0608344), Higgs decays, nonthermal cascades, the abundance and lifetime of the last MSSM superpartner, and the independent colored spectator. It cannot be added to an already equilibrated yield or interpreted as a reheating limit.

## Decision

**Keep the dressed A interaction as a conditional solution to the singlet excess. Reject the undiluted stable thermal gravitino history.** The charge obstruction requires an explanation of the omitted wall terms. The local Hessian does not establish global stability, a compact completion or a lifetime. The hot pressure ambiguity and vacuum energy remain unresolved. All eight gates remain open.

The next cosmological test is a cold initial state with explicit production across the superpartner thresholds and late decays, including a consistent origin for the initial X displacement. The separate microscopic test is to derive a suppression of the allowed singlet sources that survives the Higgs interaction.

Certificate SHA-256 core `b0a714e4b7491146d7f630509c285b9edb0bb06f99792283bb355f468e433657`.
