# V144. Testing the V143 vacuum against the visible gauge couplings

**The V143 benchmark fails the minimal visible matching test.** The same bulk gauge action controls the weak force and the hidden SU(2). With the specified threshold model the visible fit requires a hidden exponent of 171.760. The [V143 targets](SUSY_V143_TWO_HIDDEN_SECTOR_STABILIZATION_AUDIT.md) require 48. The mismatch persists under sizable mass variations. A new visible wall term can restore a conditional supersymmetric solution. Its finite coefficient and the physical supersymmetry-breaking potential remain undetermined.

## What the six-dimensional action fixes

With a common generator normalization the zero-mode integral gives 1/g4²=Aphys/g6² plus fixed-site terms. Use S=8π²/g²=2π/α. The V133 color vector has k=−2, so Y on the seven planes is (1/2,1/2,−1/3,−1/3,−1/3,0,0). Its squared trace in the 14 is 5/3. The Cartans of weak, color and hidden SU(2) each have trace one. Hence g1²=(5/3)gY² and all four normalized bulk actions are S_b. The separate hidden SU(3) uses S_h. The massive abelian directions have zero projection in 6Y apart from the specified unitary blocks. The color-plane convention follows from the [V133 family embedding](v133_chiral_family.py). Use the V143 normalization S_b=2πA(t−1/t), S_h=2πA(t+1/t) for the renormalized common terms in the trial. Universal ultraviolet pieces are absorbed in the matching convention.

Take the common matching reference M to be the unit broken-vector mass. Extrapolate each light theory to M in a mass-independent scheme. For dS/d log μ=−b, each heavy multiplet contributes L_i=b_i log(m/M) to log C_i. Thus S_i(light,M)=S_parent−L_i+δ_i. A chiral contributes T_i and a massive vector with its eaten chiral contributes −2T_i. The residual δ_i includes local terms, finite matching, changes of scheme and any uncomputed tower effects. In a hidden block log|C_i|=L_i−δ_i in this convention. A reference different from M also changes the explicit power of μ in Λ^(2N). Holomorphic and canonical couplings can differ by anomalous rescalings. [Arkani-Hamed and Murayama](https://arxiv.org/abs/hep-th/9707133)

Use canonical quadratic terms, the V134 orbit trace metric and negligible mixing with higher modes. The commutator with H0 gives masses n M, n the absolute sum of two signed plane labels (1,1,2,2,2,3,3). The Higgs pair has masses |a−1| rPhi M for a signed single label a. The zero eigenspace stays in the light beta functions. Assume a common dual mass, six complete spectator 14s, three families of heavy mirrors, two hidden-doublet mirror pairs, and three pairs each of hidden triplet spectators and mirrors. A mass ratio denotes the positive magnitude in units of M. The phase of the holomorphic determinant is not fixed by these logarithms.

| Logarithmic contribution | U(1)₁ | Weak | Color | Hidden SU(2) | Hidden SU(3) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Total heavy b coefficients | 5 | -3 | 5 | 0 | 6 |
| L at unit free ratios | -13.24957 | -14.21629 | -12.50618 | -15.89495 | 0.00000 |

The certificate contains every mass multiplier and index. For example, with r_V=1, r_A the orbit dual mass ratio, r_j the six spectator ratios, and d₁,d₂ the hidden doublet mirror ratios, the leading mass products are

    exp(L_hidden2) = 8 rPhi² r_A^10 (product r_j) d₁ d₂ / (2⁴ 4⁴ 5⁶)
    exp(L_hidden3) = product of three triplet spectator and three mirror ratios.

With unit vector mass parameter the universal spectator and dual terms drop out of L_hidden2−L_weak. The remaining factor C_hidden2/C_weak from mass logs alone is 4(3/5)^6 rPhi rD1 rD2, where rD1,rD2 are the two hidden-doublet mirror mass ratios. The broken vectors supply (3/5)^6 and the Higgs masses supply 4 rPhi. A common brane kinetic shift for all Spin(14) directions also cancels in this difference.

## How far the tower calculation goes

For unbroken boundary conditions each nonzero momentum triple has one full N=2 vector and one N=2 hyper per bulk hyper. With the V140 hexagonal shells the unbroken tower has b=−12 per Spin(14) direction and +36 for the separate SU(3) per orbit. A sharp step cutoff gives a contribution b times sum n_q log(cutoff/sqrt(q)) to S at the first shell when running down from that cutoff. This is a regulator illustration. Its power sensitivity is absorbed into renormalized bulk terms. Wall mass mixing can split levels. The bulk-universal part cancels in the hidden SU(2) minus weak comparison. [V140 mode convention](SUSY_V140_DYNAMICAL_TENSOR_QUANTIZATION_AUDIT.md)

Truncate the cover to complete rotation orbits. In each broken-generator channel let D=diag(0,m₁²,…) and u₀=1. A single-site mass adds mV² u u†. Only the term from the zero-mode cofactor survives in the determinant, giving mV² times the product of the unperturbed nonzero m_n². For a pair of bulk chirals the mass block is a localized rank-one matrix plus diagonal KK pairings to the conjugate modes. Expanding along the conjugate rows and columns forces every massive pairing, leaving the zero-mode Higgs entry. Thus these mass mixings alone do not alter the logarithmic products. This assumes the supersymmetric projected quadratic operators and a common mode cutoff.

The theory does not supply a common regulator and subtraction condition, renormalized localized kinetic functions, wavefunction factors, a physical KK-to-wall scale ratio or normalized superpartner masses. The bulk and wall anomaly coefficients constrain topological couplings, but do not fix finite real kinetic terms. The following tests set unresolved residuals to zero unless explicitly varied. See the six-dimensional renormalization examples in [Ghilencea, Lee and Schmidt-Hoberg](https://arxiv.org/abs/hep-ph/0604215) and [Lee](https://arxiv.org/abs/hep-ph/0611196). Their boundary conditions are different. The shell and index calculations here use V143.

## Fit to the visible inputs

Use the V66 numerical inputs at MZ=91.1876 GeV, inverse electromagnetic coupling 127.930, MS-bar weak sine squared 0.23122 and strong coupling 0.1177. Use only the SM and MSSM matrices from V66. Its orphan spectrum is absent. One light Higgs doublet is assumed below MS, with the full MSSM above it. The gauge-neutral singlets and hidden light matter do not enter the visible one-loop running. [V66 inputs](SUSY_V66_SPIN11_GM_OVERLAP_UNIFICATION_REPAIR_AUDIT.md) · [PDG electroweak review](https://pdg.lbl.gov/2025/reviews/rpp2025-rev-standard-model.pdf)

Solve the two differences between the three values S_i(M)+L_i for log MS and log M, then take their common value. Use one universal superpartner scale MS and the MS-bar to DR-bar shift −C_adj/6 in S. All unfixed heavy ratios equal one in the reference run. The vector and Higgs eigenvalue multiples remain explicit. These scales are fitted parameters. A common gauge action plus the two fitted scales uses all three visible inputs.

| Running | Fitted MS (GeV) | Fitted M (GeV) | Common S_b | Matched hidden SU(2) exponent |
| --- | ---: | ---: | ---: | ---: |
| One loop | 422.3 | 1.5967e+16 | 144.8976 | 160.7925 |
| Two-loop gauge | 1.673e+04 | 7.5116e+15 | 155.9765 | 171.8714 |
| Two-loop gauge plus top | 1.476e+04 | 7.7412e+15 | 155.8655 | 171.7605 |

In log scale use dS_i/dlog μ=−b_i−(sum_j B_ij g_j²−c_i yt²)/(16π²), g_i²=8π²/S_i. The three tests retain the one-loop term, then gauge two-loop terms, then the top contribution with one-loop Yukawa evolution. The last assumes yt(MZ)=0.97 and tan beta=10 and divides by sin beta across MS. These are diagnostics. Weak-scale finite thresholds, bottom and tau Yukawas, a measured superpartner spectrum, and full two-loop high-scale matching are absent. [Martin and Vaughn](https://arxiv.org/abs/hep-ph/9311340) · [SM and supersymmetric top coefficients](https://arxiv.org/abs/hep-ph/9402266)

The last row gives a common inverse fine-structure constant of 24.807. The fitted MS is very sensitive to the loop order. The qualitative exponent mismatch is much larger than the difference between these tests.

Identify the V143 reference μ with M. Its targets require S_hidden2(light)=48 and S_hidden3(light)=80. With the default projected splittings, keeping the tree actions 48 and 80 already shifts the hidden SU(2) exponent. If the original target is held fixed, visible matching instead requires a large relative localized or finite correction. A universal change to the whole Spin(14) kinetic term cannot generate that splitting. Varying the input strong coupling by ±0.0009 is a sensitivity test only. With the original tree value 48 and unit free mass ratios the hidden exponent would be 63.895. With the visible fit, keeping the target instead needs δ_weak−δ_hidden2 ≈ 123.760 at the reference weak coupling.

At one loop with the stated scheme shift, S_weak increases with MS and decreases with M. Bound it on 1–100 TeV for MS and 10^15–10^17 GeV for M. Take each of rPhi, rD1, rD2 in [1/3,3], with no nonuniversal residual. The resulting interval uses only the weak input and the exact mass-log ratio. The bounds need no fit of the other two couplings and apply only in this specified box. The hidden exponent is bounded between 159.25 and 189.64.

## Two ways to change the inputs

### 1. Move the hidden target scales

The reference fitted S_b exceeds 80, so keeping S_h=80 gives no V143 interior solution. A different example keeps t=2 by taking S_h=5 S_b/3 and changing the area and both target scales. The hidden supersymmetric QCD description would require hidden-sector soft terms well below its much lower strong scales. The visible spectrum alone supplies no such protection. This trial gives A=16.5378, v₂=1.738 MeV and v₃=1.218 MeV. The smaller scale is only 8.25e-08 times the assumed visible supersymmetry threshold.

### 2. Keep the original targets with a new visible kinetic term

This is a new boundary condition. At the Higgs wall use a positive kinetic term on the unbroken visible algebra, with the same coefficient for the three normalized factors and zero on the hidden ones. On the orbit the stabilizer-invariant projectors can be transported with the Higgs representative. This tests the quadratic expansion at that vacuum. The coefficient does not follow from anomaly cancellation. Set the independent dual, six spectator 14 and two hidden-doublet mirror masses to one common multiple of M to cancel the hidden mass logs. Leave the other ratios at one. The power is 10+6+2=18. This is a tuning. The common mass ratio is 2.418271. This sets both logarithmic hidden matching factors to one.

A kinetic insertion on unbroken generators has metric I+r u u†. The nonzero generalized eigenvalue product of D relative to the unperturbed product is (1+r)/(1+r u†u), from the coefficient linear in the spectral parameter divided by the kinetic determinant. For N nonzero rotation orbits at a fixed point, u†u=1+3N. A massive vector has b=−2T, so the additional log C is C_adj log[(1+r(1+3N))/(1+r)]. Only visible nonabelian adjoints enter this particular insertion.

Use the same renormalized bulk actions as the chosen V143 example at M. Set the ratio of the localized to the unperturbed zero-mode kinetic term to r=delta/S_b. Fit the common positive delta, M and MS to the three visible inputs after including the kinetic determinant. Assume the first unperturbed KK mass is well above all heavy scales, for instance 30 M, and keep complete unperturbed shells. All remaining counterterms and finite conversions are set to zero at the matching point. These are finite-cutoff existence tests. Changing the cutoff changes the implicit boundary data.

| Cutoff / KK gap | Orbits | Wall action δ | MS (GeV) | M (GeV) | Shifted adjoint gap / KK gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1.5 | 2 | 124.4055 | 11324 | 6.335e+15 | 0.4332 |
| 2.0 | 6 | 125.1914 | 8186.8 | 4.9583e+15 | 0.3622 |

In the first trial the extra contribution to 1/g² is 1.5756, or 2.59 times the assumed common bulk kinetic coefficient. It is a leading input. With t=2 and A=16/π, the two strong scales are 3.892e+10 and 1.026e+10 GeV.

The separate SU(3) has formal b=0 above its six extra pairs and below the first KK shell. With no compensating counterterms the step approximation would give S_h(cutoff)=80−36 times the shell log sum. Its negative value by three KK units signals a breakdown of that extrapolation. It is not a regulator-independent upper bound on a microscopic theory.

## What remains stable

At fixed vanishing visible fields the supersymmetric potential has zero gauge D terms along the two neutral moduli. A positive visible kinetic term alone does not lift or destabilize them. For constant holomorphic matching factors or wall-only variations as in V143, the 34-field and 46-field rank arguments survive at any interior solution. For additional direct moduli dependence, write the constraint slope as q+∂_Z log C. The smallest singular value of q is sqrt(2). A spectral norm smaller than that for the correction suffices for invertibility when the wall superpotential is independent of Z. The actual slope is unknown.

To test sensitivity, freeze the massive walls and set the meson driver couplings and driver kinetic metric to one. Use the trial logarithmic metric K_iibar=F²/[4(Re Z_i)²] with F=2.435e18 GeV as an illustrative normalization. Minimizing over the other composites gives the quadratic potential sum_i v_i⁴ |q_i·δZ|²/N_i, N_i=2,3. The reported curvature scales are singular values of diag(v_i²/sqrt(N_i)) q diag(2 Re Z_i/F). These static curvatures do not determine pole masses. The actual normalization, thresholds, supersymmetry-breaking mediation and Kähler potential are unspecified.

As a separate example take the 12 visible gauginos to have common mass MS at the reference point and a modulus-independent numerator of their soft mass at that scale. Freeze all other masses and thresholds. At leading order S_i(MS) shifts by x=δS_b, so m_i(x)=MS/(1+x/S_i(MS)). Keep only the finite Weyl determinant at subtraction scale MS with no extra local potential in this test. [One-loop effective potential conventions](https://arxiv.org/abs/hep-ph/0111209)

The real S_b restoring term from the relaxed driver energy is v₂⁴ x²/2. Add MS⁴/(32π²) times the sum of n_i (2 log y_i+3/2)/y_i⁴, where n_i=(1,3,8) and y_i=1+x/S_i(MS). Solve the derivative equation at 65 digits and check the curvature by differentiating the energy. The determinant depends only on this real action in the trial. The other three real directions retain positive local curvature. The shift is far smaller than the precision of the underlying model. It only measures this particular loop in the stated subtraction convention. For the first wall fit the stationary point moves by δS_b ≈ 9.911125733e-30 and the fractional curvature change is +3.068403088e-31. The limited correction leaves the minimum intact. Other soft couplings, vacuum counterterms and gravity can dominate this effect.

For a hypothetical negative contribution −ε MS² times the canonical modulus norm squared, the first flat direction appears at ε=(smallest curvature scale/MS)². The sign and magnitude are chosen for a stress test only. No such term is inferred from running the visible couplings. Without a derived soft potential there is no physical stability verdict. For the first wall trial the smaller curvature scale is 1547.81 GeV. A negative curvature contribution of magnitude 0.0187 MS² would erase it under those assumptions. This example shows why the supersymmetric rank test alone is insufficient.

**G1–G8 remain open.** The minimal matching rules out retaining the benchmark in the tested limit. To evaluate the new wall option one needs the localized gauge kinetic functions, the regulated spectrum and the couplings transmitting supersymmetry breaking. The fits above neither predict the measured couplings nor establish the full vacuum.

Certificate SHA-256 core `92453326e131da8a61bc6f0657f2d69e1f9d617382c4bb43f1e58c2c8b2d62bb`.
