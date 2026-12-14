# V158. Can flavor breaking fit the cold vacuum?

**A parity model removes the large heavy-pair contribution in [V157](SUSY_V157_NONLINEAR_RETURN_AND_WALL_AUDIT.md).** In the selected trial, the vacuum that allows three-family mixing is lower than the two tested sign-preserving alternatives. Its 76 retained real scalar directions are positive. The net energy is 3.4018e+12 GeV⁴, or 9.31% of the radiation density at 1 TeV. No gravitational cancellation coefficient was refitted.

**The remaining positive energy still spoils a late radiation history.** In the [V155 reference bath](SUSY_V155_COLD_REHEATING_AUDIT.md), the same density occurs at about 557.3 GeV. This is a density comparison with a constant vacuum term, without new thermal species or thermal shifts. The selected trial therefore addresses an early consistency test only. Neither a realistic vacuum energy nor a physical selection history follows. G1–G8 stay open.

![Flavor branches and mediator masses](SUSY_V158_PARITY_FLAVOR_VACUUM_AUDIT.svg)

## Why change the symmetry?

The V155 wall used a continuous U(1) with a charge-two condensate S. A simple completion of its interaction is W=L Y Z + a Y X A + b Z S₋ A, where L is the heavy mass. Eliminating the pair gives −ab S₋ X A²/L. Keeping the old h=0.6 requires |ab|=0.3 L/|S₋|. Even the larger second-pair allowance in V157, |S₋|≈1.857e+07 GeV, needs |ab|≥32.660 for L≥2√f. Unit or smaller individual couplings give h≤0.0184. This test assumes one heavy pair and that mass ordering.

Instead impose the sign directly on the projected wall. Remove the V155 flavor vector, its heavy pair and associated spectators. Replace the [V156 breaking sector](SUSY_V156_INFLATION_AND_FLAVOR_AUDIT.md) with four singlets C,T,D,E. No new continuous gauge symmetry is assumed. E here denotes a driver and Eₑ denotes the electron singlet. The sign of the first two lepton families is odd, the third even, including the neutrino conjugates. The old singlets A,B are odd. Quarks, X, the Higgs fields and the older gravitational fields are even.

| Fields | Parity | Scalar normal weight | Auxiliary charge mod 6 |
| --- | --- | --- | --- |
| C, T | odd, even | 0, 0 | −1, −1 |
| D, E | even, odd | 2, 2 | 2, 2 |
| A, B | odd, odd | 0, 2 | 0, 0 |
| Heavy Y, Z | odd, odd | 0, 2 | 1, −1 |
| Light neutrino conjugates | family sign | 1 | 1 |
| Coefficients η, ρ | even | 0 | −1, −2 |

Use η=3×10⁻¹³ and ρ=u²/M² with u=10⁴ GeV and M=4.97483e+15 GeV. The weight-two superpotential contains

    W_new = λ D(C² + T² − u²) + κ E C (T + η M)
    W_old ⊃ f X + 0.6 X A²/2 + 2√f A B + (5/M) A Eₑ (Lτ · H_d).

The original X term is counted once. The parity permits the singlet decay operator and h X A² directly. The V155 light lifetime of 8.074e-19 s is a reference using its original spectrum. The cold branch has A=B=0. No updated decay network is inferred.

Integer representatives +1,−1 on each of (A,B), (C,E), (Z,Y), opposite charges on the first two lepton families and opposite charges on each heavy neutrino pair cancel the computed perturbative charge traces. The interactions preserve the sign of these representatives. The mod-six rule is a spurion selection, with mixed charge sum Σ z r_fermion²=2 on the added singlets. The tests do not prove a discrete gauge completion. See the [discrete anomaly analysis](https://arxiv.org/abs/0805.0207). If the sign is global, the two signs of the mixed solution can give physical domain walls after symmetry restoration, a known [flavor cosmology issue](https://arxiv.org/abs/2009.01903).

The rule excludes bare B, X A, B H_u H_d and X C². It still permits P A², Y P C, N_wall B D C T with suitable mass factors, and B C ηρ². Their coefficients are set to zero in this calculation. This leaves a genuine matching problem. The old h, η, the scale u, the portal strength and the assumed Dirac lepton number are inputs.

## Branches and mixing

At vanishing soft terms, F_D=F_E=0 gives C²+T²=u² and C(T+ηM)=0. Since 0<ηM<u there are four real roots with D=E=0. The two mixed roots are related by the sign. The other roots have C=0 and T=±u. The dressed central solution gives C=9879.32241, T=-1491.41040, D=-0.35152 and E=-0.00019973, all in GeV.

For a tree-level origin of the Dirac operators, add three neutral heavy pairs Rᵢ,R̄ᵢ of normal weight one with the sign of family i and auxiliary charge zero. With the same gauge dressings as the old neutrino tensor, take

    Wν = Σᵢ [(Lᵢ · H_u) Rᵢ + M Rᵢ R̄ᵢ] + Σᵢⱼ R̄ᵢ gᵢⱼ Fᵢⱼ Nⱼᶜ,
    Fᵢⱼ = T for equal signs, C otherwise.

Elimination gives −B with Bᵢⱼ=gᵢⱼ Fᵢⱼ/M and light kinetic matrix 1+B†B. For target Y=U_PMNS* diag(yᵢ), choose B=−Y diag[(1−yᵢ²)^(−1/2)]. Normalizing the right-handed fields recovers Y. The largest magnitudes of the same-sign and opposite-sign coefficients are 0.63521 and 0.10840. The largest kinetic change is 8.446e-26. The JSON gives the complex coupling matrix. It fits the V156 inputs in a diagonal charged-lepton basis. It makes no independent neutrino prediction. Thresholds from this separate ultraviolet example are assumed matched into the low-energy data.

The isolated one-loop equations are 16π² dλ/dln Q=λ(12λ²+2κ²) and 16π² dκ/dln Q=κ(8λ²+3κ²), from the chiral cubic tensors. Starting from λ=0.30 and κ=0.40 at u gives 0.41328 and 0.52524 at M. This checks just the two self-couplings. Additional heavy interactions and running above M are outside the test.

## Matching a difference in the kinetic terms

Use the first [V147 logarithm](SUSY_V147_KAHLER_SYMMETRY_AND_STABILITY_AUDIT.md). In physical units add to its matter current

    J_light = Σᵢ |Lᵢ|² (1+dᵢ |X|²/M²),       L=(C,T,D,E).

Choose a common coefficient −1. The superpotential H Y Z + g Y X C with canonical heavy fields gives Y=0, Z=−g X C/H at tree level. Substitution adds |g X C/H|². This gives d_C=−0.75 when g M/H=1/2. The other three coefficients remain −1. A positive increment reduces the leading soft cost −dᵢ f² |Lᵢ|²/M² on the mixed branch. The common coefficient is assumed. The splitting has an explicit exchange mechanism.

### A necessary loop check

Compare H=M and H=10⁻³ M at fixed g M/H. In a rigid background with vanishing light masses for heavy matching, put q=|g X/H|² and s=H²(1+q). Rotate Z,C into a massive and a light combination. The two real blocks have the same eigenvalues as

    [ s    b_h   b_l ]
    [ b_h   s     0  ]    b_l=g f/√(1+q),    b_h=√q b_l.
    [ b_l   0     0  ]

Only the two heavy eigenvalues enter the threshold. The approximate light entry has lost its low-energy stabilizing terms and is excluded here. Use Φ(x)=x²[ln(x/H²)−3/2]. The heavy contribution is [Φ(x₁)+Φ(x₂)−2Φ(s)]/(32π²). The leading term is g² f²[ln(1+q)−1/(1+q)]/(16π²). This uses the [one-loop potential](https://arxiv.org/abs/hep-ph/0111209) and its [chiral kinetic interpretation](https://arxiv.org/abs/1205.3492).

At X=0 the leading term of the lighter example is -1.6545e+27 GeV⁴. We match the constant X wave function there, with ΔZ=g²/(16π²). At this order f_bare=√(1+ΔZ) f, with the other X couplings canonically matched as well. This convention keeps the old low-energy normalizations. It requires correlated matching of the bare parameters. With bare inputs held fixed the raw term is large. There is no new field-independent vacuum subtraction.

The remaining leading correction is implemented inside the current as

    ΔJ_X = −[g²/(16π²)] [(1+q) ln(1+q)−q]/(g/H)².

Its mixed X derivative is −[g²/(16π²)] [ln(1+q)+q/(1+q)]. Direct diagonalization of the two heavy modes checks the field-dependent difference at the old X expectation. The remaining higher-order term at X=0 is about 7.057e+05 GeV⁴ in this approximation. It is omitted from the stationary solve. Other higher-loop terms are unknown.

At H=M the retained term alone is 7435 times the radiation density. At H=10⁻³ M it is 0.007435 times that density. The tree interaction stays fixed while this correction scales as H². Each row below uses a fresh stationary solve. M and the original gravitational coefficients remain fixed.

| H/M | g | Mixed energy in GeV⁴ | Relative to radiation at 1 TeV |
| ---: | ---: | ---: | ---: |
| 0.001 | 0.0005 | 3.4018e+12 | 0.093058 |
| 0.005 | 0.0025 | 9.9248e+12 | 0.2715 |
| 0.01 | 0.005 | 3.0309e+13 | 0.82913 |
| 0.012 | 0.006 | 4.2268e+13 | 1.1563 |
| 0.1 | 0.05 | 2.721e+15 | 74.436 |
| 1 | 0.5 | 2.7179e+17 | 7435.1 |

## Joint vacuum and competing branches

Freeze the [V150](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md) continuous volume coefficients at -0.46516962 and 0.25675455. Retain the V149 winding diagram and the V157 first-order response to the messenger spurion at fixed visible fields. Solve with the logarithmic [supergravity potential](https://arxiv.org/abs/hep-ph/9707209) using the complete X–flavor metric in this truncation. For J the full matter current, the first-log matter term uses the inverse of ∂∂̄ J. Its X Schur complement is

    1 + ΔJ_X,XX̄ + Σᵢ (dᵢ/M²) |Lᵢ|² / (1+dᵢ |X|²/M²).

The code tests positivity of both logarithm arguments, this complement and the kinetic metric. It solves 23 real equations at 98-digit working precision. Reality makes the imaginary gradients vanish on this branch. The two canonically normalized curvature blocks include 17 old coordinates and C,T,D,E,A,B. The old frozen loop prescription for A,B is kept at zero background, with their tree fluctuations restored. Another 30 hidden transverse modes are checked using derivatives of the same energy. The lightest retained mass is 905.983 GeV. The full visible Hessian and heavy mediator fields are outside this count.

For the four light fields add the rigid scalar and fermion one-loop trace, using the leading diagonal soft terms −dᵢ f²/M² in the scalar squared masses. Derivatives include the variation of the eigenvectors through divided differences. This omits supergravity corrections inside the new loop, the dependence of heavy thresholds on other backgrounds and a full running and counterterm calculation. The Q variation holds input couplings fixed.

| Trial | Mixed | Positive T | Negative T | Lowest sign-preserving energy minus mixed |
| --- | ---: | ---: | ---: | ---: |
| Before light loop | 3.459521 | 4.489533 | 4.489533 | +1.030012 |
| Central | 3.401780 | 4.425387 | 4.433537 | +1.023607 |
| Q=5 TeV | 3.436782 | 4.465740 | 4.467701 | +1.028958 |
| Q=20 TeV | 3.366778 | 4.385034 | 4.399374 | +1.018256 |
| Universal | 4.155242 | 4.149988 | 4.159303 | -0.005254 |
| Reversed | 4.406544 | 3.373118 | 3.382433 | -1.033426 |
| Zero common term | -0.755937 | 0.275383 | 0.274218 | +1.030155 |

All entries are in 10¹² GeV⁴. The first row retains heavy matching and omits the light loop. Central uses Q=10 TeV. Universal removes the mediator, reversed assigns its kinetic increment to T instead of C, and zero common term keeps only the positive increment. The positive central gap survives the scale variation. The controls show that the ordering depends on the kinetic coefficients. The sign-related negative C partner remains degenerate. No global search, tunneling rate or cosmological selection is implied.

## What remains

The central shift is 1.912e-17 of the assumed inflation plateau. The old 44-fold negative shift is absent in this different action. The new constant still dominates a cooling bath below the quoted equality scale. No compact flux sector, complete action for the finite symmetry, radiatively protected late energy or reheating solution has been found. A decisive follow-up is to match the remaining allowed wall couplings and the local energy together, and test whether finite-temperature evolution populates the mixed branch without unacceptable defects or relics.

Run `python -B susy_v158_parity_flavor_vacuum_audit.py --write` to regenerate the [data](SUSY_V158_PARITY_FLAVOR_VACUUM_AUDIT.json) and figure. The calculations use the checked-in Python dependencies.

Certificate SHA-256 core `a40cb0efb34f2d710dc9317257629a4ac1d215b2de82a9aa8ffca7867add2040`.
