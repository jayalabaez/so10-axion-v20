# V128. Fermion modes of the proposed wall mass

The z11 pair in V127 has a calculable compact Dirac operator. With one unit of flux its index forces two net complex chiral modes at every smooth mass profile in the stated quadratic action. Two explicit families attain this minimum. The modes reproduce the required closed anomaly. On an even-flux four-wall the candidate fermion determinant is nonzero in one presentation and zero in an equivalent presentation. This rules out the isolated dynamical pair as the invertible repair. The original microscopic action and gates G1–G8 remain open.

## The compact operator

Use a product geometry with a round unit sphere transverse to the wall modes. Fix trivial spectator holonomies on the sphere, the independent spin structure of the marked branch and determinant line L of degree n > 0. The conditional V123 Weyls have weights −1 and +3 and opposite order-four tags. Their cross mass s = t Φ₋B₀ is allowed by the reduced charges, with coupling and units absorbed into t. Diagonal masses have order-four tag two and require further charged coefficients. The comparison in this audit acts on both members of this selected pair. Its origin in a microscopic spin lift is still unknown.

Combine the first Weyl with the charge conjugate of the second. Their coefficient lines are F = L⁻¹ and G = L⁻³, so s is a map from F to G. With the chiral Dirac convention D⁻ = (D⁺)* the transverse block is

```text
T_s : (S⁺F ⊕ S⁻G) → (S⁻F ⊕ S⁺G)
       [ D_F⁺    s*   ]
       [  s    −D_G⁻  ] .
```

Multiplication by a smooth mass is an order-zero perturbation. The Fredholm index on the closed sphere is deg F − deg G = 2n. A single complex mode here counts one longitudinal complex Weyl channel. At t = 0 the kernel has dimension 3n and the cokernel has dimension n. This follows directly from holomorphic spin sections on the sphere with spin line O(−1). The index alone leaves room for additional opposite-chirality pairs. [Dolan, Dirac operator with monopole flux](https://arxiv.org/abs/hep-th/0304037)

## Exact counts with coincident and separated Higgs zeros

First take B₀ = B holomorphic in L² with simple roots, Φ₋ = (B*)², and t > 0. The star denotes the Hermitian dual on this smooth test background. The windings of (Φ₋, B₀, s) at a root are (−2, +1, −1), as required by V116 on a vacuum annulus. Write R = B : G → F and f = t|B|², so s* = fR. For a cokernel vector (u,v), the equations are D_F⁻u = −fRv and D_G⁺v = fR*u. Holomorphicity implies D_F⁺(Rv) = R D_G⁺v. Pair the first equation with Rv and integrate by parts on the closed sphere. This gives

`∫ f ( |Rv|² + |R*u|² ) = 0.`

Both vectors vanish off the roots, hence everywhere. The kernel has **exactly 2n** complex modes of the same chirality at every t > 0 in this profile. At large t the square of the self-adjoint transverse operator is H₀² + tW + t²|s₀|², where W is a bounded multiplication operator involving the derivative of the fixed profile s₀. For a normalized zero mode, probability outside any neighborhood of all roots is bounded by ‖W‖/(t inf |s₀|²), with the infimum taken on the complement. This proves concentration near the union of the cores. Individual assignments of modes to roots would require more information.

For separated roots take homogeneous sphere coordinates (x,y), B = x^(2n) + y^(2n), Q = x^(4n) + y^(4n), and s = ε B Q*. The two root sets are simple and disjoint. There are 2n positive and 4n negative simple mass zeros. Projecting the first-order mass between the massless kernel and cokernel gives the matrix of pairings ⟨Q vᵢ, B qⱼ⟩. Here vᵢ and qⱼ are monomials of degrees n−1 and 3n−1. With y exponents from 0 to n−1, the first n columns form a positive diagonal minor by angular orthogonality. Its squared normalized diagonal entries are

`3 n² binom(n−1,i) binom(3n−1,i) / [(5n)² binom(5n−1,i)²].`

The unit-radius monopole Dirac gap on the orthogonal complement is at least one and ‖BQ*‖∞ ≤ 1. Eliminating this complement by a Schur complement bounds the correction to the projected matrix, after division by ε, by ε/(1−ε) for 0 < ε < 1. At ε = 1/16 the bound 1/15 is below every diagonal entry for n = 1 and n = 2. Hence the full operator has precisely two complex modes in the six-zero example and four in the twelve-zero example. This calculation controls an infinite-dimensional operator with an analytic bound on the omitted subspace. The scalar backgrounds in both families are off shell. No six-dimensional vortex field equations were imposed.

## The straight string in the V116 gauge background

The vortex plane lies in the four-dimensional spacetime of the z11 wall, transverse to the string. One unit of B₀ winding carries half a unit of determinant flux on this noncompact plane. In regular gauge the angular gauge field is a(r)dθ. Smoothness gives a = O(r²) at the origin and V116 gives a → ½ at infinity. The product mass is s = M(r) exp(−iθ), with M = O(r³) at the origin and a positive vacuum limit m after a constant rephasing. For the two radial fermion components the equations are

`u′ = (a/r)u − Mv,     v′ = −(3a/r)v − Mu.`

Their coefficients are regular at the origin. At infinity the limiting matrix has eigenvalues ±m, so its one-dimensional decreasing subspace supplies a normalizable chiral radial solution. If M is real and nonnegative, the multiplicity is exactly one. To see this, decompose T into integer angular channels ℓ in a smooth Cartesian spin frame. Write I = exp(∫₀ʳ 2a(x)dx/x). In each channel the derivative of I Re(u*v) is −I M(|u|²+|v|²). For ℓ ≠ 0 both regular components vanish at the origin. The boundary term at infinity vanishes by exponential decay. In the adjoint channels with angular labels (ℓ+1, ℓ−1) the analogous derivative has the positive sign with weight r²/I, which vanishes at the origin for every regular solution. These identities eliminate all remaining kernels. This proof assumes a smooth whole-plane profile with vacuum mass at infinity. The certificate also gives a smooth finite-energy example with an exact radial solution by quadrature. [Weinberg, fermion index in a vortex background](https://doi.org/10.1103/PhysRevD.24.2669)

For a numerical check I used the canonical V116 scalar and gauge equations and set the candidate Yukawa coupling to one. All three annular reconstructions recover V116's dimensionless tension 23.49151. The positive vacuum mass is 1.05704732. Holding the exterior at that vacuum gives the exact decreasing solution u ∝ exp(−mr)/√r, v/u = 1 + 1/(mr). Integrating inward from outer radii 8, 12 and 16 gives annular root-mean-square radii **0.9964836, 0.9964867, 0.9964867** in V116 units. Including the matched vacuum tail, the largest run gives **0.9964867**. The wavefunction radius uses the two-component density r(|u|²+|v|²). The certificate records the effect of varying the terminal component ratio and the omitted tail probability. The inner disk is omitted. Cutoff agreement tests the numerical estimate within this rigid model. Existence and stability of a stationary vortex on the full plane remain open. [V116 vortex backgrounds](SUSY_V116_STRATUM_PUSHFORWARD_AND_VORTEX_AUDIT.md)

## Closed anomaly and four-dimensional amplitude

On round RP³ × S² the positive transverse singular values pair in the self-adjoint product spectrum. The compact kernel contributes the index times the difference between the reduced eta values of the two flat sign lines on RP³. In the V125 orientation this difference is ¼. The exponent is n/2 modulo one, recovering the required minus sign at unit flux. The sign used here is the comparison sign at fixed physical parity. [V125 product normalization](SUSY_V125_BULK_PHASE_AND_WALL_DESCENT_AUDIT.md)

For the amplitude use T² × S² with **two** units of determinant flux, a singly decorated sector activating z11, effective parity zero and trivial order-four spectator. The V121 finite wall factor equals 2 for both representatives. At odd flux that factor vanishes. Keep spatial spin periodic and temporal spin antiperiodic. A primitive temporal comparison sign makes the candidate pair periodic along both torus cycles. The squared kinetic operator splits into the two nonnegative torus momentum squares plus the transverse operator squared. Antiperiodic time excludes a zero. With both cycles periodic there are four complex zero modes on either explicit profile at its certified coupling. The uninserted fermion determinant of the pair therefore vanishes in precisely one presentation. A unit-modulus phase cannot restore that amplitude. Other sectors of the full theory could have their own zero modes, so this is a statement about the specified pair and the separate finite wall factor.

There is an interaction-level constraint on this interpretation. Assume that the temporal comparison is an ordinary internal involution U on one physical Hilbert space, commuting with a Hamiltonian having a finite, positive thermal trace. Let Z₊ and Z₋ be its thermal weights in the two eigenspaces. The untwisted and twisted traces are Z₊ + Z₋ and Z₊ − Z₋. Their magnitude difference is 2 min(Z₊,Z₋). It is strictly positive whenever both eigenspaces contain physical states of finite energy. Interactions may lift the precise zero while leaving this inequality intact. For four free complex zero oscillators there are 8 even and 8 odd states. The trace of U vanishes. Gauge projection, a change in the definition of the Hilbert space, or a response defined only together with the bulk requires separate treatment. [Temporal symmetry insertion in the torus trace](https://doi.org/10.1103/PhysRevD.101.106026)

## A finite symmetry extension

Unit flux through S² reduces the relative five-dimensional sign to (−1) raised to ∫λ³ on a closed three-manifold. The primitive sign on RP³ detects it. A C₄ lift trivializes the pulled-back cocycle. In a flat C₄ cochain write the low bit as λ and the high bit as b. Binary addition gives δb = λ ∪ λ, hence δ(λ ∪ b) = λ³. The primitive RP³ sign itself does not lift through C₄ because an element of order two in C₄ reduces to zero. [Wang, Wen and Witten, symmetry extension](https://arxiv.org/abs/1705.06728)

On a two-torus every sign lifts. Summing the lift with the two-dimensional boundary phase and the factor 1/2 for constant kernel gauge transformations gives 2 at trivial λ and zero at each of the three nonzero λ. The cancellation follows from the intersection pairing with the possible kernel holonomies. Adding an absolute spin bordism character of the C₄ surface preserves these zeros. In degree two the spin bordism spectral sequence allows at most two factors of order two. The independent torus invariants Arf(spin) and Arf(spin + λ) − Arf(spin) attain that bound and both depend only on the low bit. This construction realizes the pulled-back anomaly with extra boundary states. Its gauged amplitude depends on the lift comparison. This is a test of the unit-flux reduced sign and has a different dimension and flux from the even-flux four-wall test above. [Finite-group spin bordism](https://arxiv.org/abs/1812.11959)

V128 locates ordinary gapless fermions in the proposed quadratic model and computes their anomaly and amplitude on explicit compact backgrounds. To turn the V126 effective response into microscopic physics, the original action would need to explain how a change of spin lift acts on physical states, including any projection or bulk contribution. The calculations here do not establish such an action or a physical discovery.

Certificate SHA-256 core `ebf895aaf6fa7f9f0da634ce6400e89f3c941a3019feae6e053a8a4a0ce68517`.
