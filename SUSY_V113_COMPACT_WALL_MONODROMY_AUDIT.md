# V113 Compact wall monodromy

The rank-nine V112 singlet mass tensor extends over a compact square-orbifold family with finite monodromy. A permutation already present in the frozen flavor matrices compensates the quarter-turn on translations. Composing the new lift with the inherited R symmetry preserves the selected supercharge on an explicit flat example.

## Compact lift of the singlet mass

Write A for the frozen quarter-turn of the torus and U,V for its frozen translation lifts. Set ζ=exp(iπ/4). On each of the 64 four-orbit H267 blocks, let C act by the same positive-half four-cycle P4 used in A and its conjugate on the negative half. It acts by the identity on all line blocks. The V112 diagonal circle commutes with C. The new quarter-turn is B=a(π/2) C.

On the four-orbit blocks, C sends U to V and V to U inverse. The line blocks also obey those relations. Outside H267 the two translations have identical Spin(11), H3 and external factors. Squaring one of those leaves the sign `KS=(0,0,1,0,0,0,1)` from Spin(11) and the external circle. The exact cover identities are

```text
[A,B]=1
B U B^-1 V^-1=1
B V B^-1 U=KS
A^4=KN, B^4=KN*KS, (A^-1 B)^4=KS
```

The inherited kernel identifies KN and KS with the identity. Consequently the two lifts commute, the new lift has order four, and it acts on the translations as the geometric quarter-turn. The internal generator D=A⁻¹B has zero normal angle and commutes with A,U,V. On two H267 probes with the same charge 6 and the same inherited R character, its phases differ by i. Their ratio detects all three nonidentity powers and rules out an identification with a common gauge, R or spin-center action.

For a spin wall M and principal C4 bundle P, start from P×R² and use the frozen U,V to identify the lattice translates. Divide by A in each fiber and by the deck generator of P accompanied by B. The relators give the inherited smooth-field bundles on the compact family. The quarter-turn fixes z00 and z11 and exchanges z10 with z01. In the covering torus family the marked normal line at z00 can have order-four Chern class. For M=S¹×L(4,1), take P=S¹×S³ with a deck generator of holonomy i. The exponential-sequence Bockstein identifies the generator of the lens-space character group with the generator of its integral H². The unmarked orbifold geometry is a product, as seen by replacing B with D after dividing by A. The new data there are the internal holonomy.

The original C preserves every frozen constant-mode projector. At z00 both Phi scalar phases under B are 1, the nine S scalar phases are i, and the W phase is −1. The two mass monomials transform as W. The S Weyl phases are 1, so the unchanged rigid mass block has rank nine when Phi_minus is everywhere nonzero. The normal derivative in the inherited bulk hypermultiplet pairing has phase i, which combines with the scalar-pair phase i to give the same W phase.

## Flat supersymmetric example with the inherited R lift

The primitive B gives θ phase i, which a spin-structure sign alone cannot cancel on a flat loop. The inherited Rtilde has order four, θ phase i and zero normal rotation. Its smooth-field matrices commute with B and the frozen space group. Hence B_R=B Rtilde⁻¹ implements the same quarter-turn and the same cover relators, with θ and W both invariant. Its internal generator D_R=A⁻¹B_R again has exact order four by the charge-six probes. The two Phi modes and all nine S multiplets are invariant under B_R, so the same mass and nonzero Phi_minus profile descend.

Take M to be a flat T⁴ with periodic spin structure and let P be the cover that multiplies one period by four. Using B_R on that loop makes the selected local supercharge parallel and equivariant for the inherited flat connections. This is a spinor and mass-tensor construction in the classical rigid sector. A nonlinear six-dimensional solution and the remaining localized representations require their own construction.

## Relative anomaly of the displayed light fermions

Use the ordinary group Spin × C4_D × S(U(3)×U(2)), with external and other finite background fields trivial. Compare the visible light determinant at a fixed Standard Model bundle to its value at trivial D holonomy. The gluino, wino and bino have charge +1 and the two higgsinos have charge −1. The chiral families are neutral. For D_R the inherited R characters precisely subtract the primitive D characters on all of these fermions, so the D_R-dependent relative phase of this spectrum is identically one.

For primitive D, let ρ be the charge-one flat line and let E3,E2 be the two bundles of the indicated ranks with det(E3)det(E2)=1. Write e=c₁(E3)=−c₁(E2). The charge −1 block E2 ⊕ E2* is self-dual. Pairing it with the same block at charge +1 permits an invariant vectorlike mass, so its relative anomaly is the negative of the +1 relative anomaly of that block. The determinant of interest therefore has the relative class (ρ−1)V, where

```text
V = End₀(E3) + End₀(E2) + 1 − E2 − E2*,  rank(V)=8,  c₁(V)=0.
```

The pure rank term 8(ρ−1) has zero ordinary Spin × C4 anomaly on every closed spin five-manifold. For the actual charge multiplicities 12 and 4 at charges +1 and −1, the linear and cubic moments are both 8. The two coordinates of the ordinary finite anomaly are (10,4) modulo integers. [Hsieh, equation (2.31)](https://arxiv.org/pdf/1808.02881)

Subtracting the rank introduces the determinant-one virtual class V−8. The splitting principle gives the integral identities

```text
−c₂(V−8)   = 2e² − 6c₂(E3) − 2c₂(E2)
p₁(V11_R)  = 2e² − 2c₂(E3) − 2c₂(E2)
−c₂(V−8) − p₁(V11_R) = −4c₂(E3).
```

Here the real Spin(11) vector V11_R restricts to the realification of E3⊕E2 plus a real line. For End(Ej), summing the squared differences of the Chern roots gives its degree-four class. For E2⊕E2* the corresponding class is e²−2c₂(E2). Each bundle in the difference has zero first Chern class, so these are identities for integral second Chern classes even on torsion backgrounds.

For a closed spin five-manifold Y, the flat class uρ of ρ−1 in K⁻¹(Y;R/Z) pairs with the spin Dirac fundamental class. Multiplication by V−8 uses its underlying ordinary K class because the flat factor has zero curvature. This pairing gives the reduced relative eta invariant. [Freed–Lott, Proposition 2–31 and equation (2–33)](https://arxiv.org/pdf/0907.3508)

On a five-complex, a rank-zero class with c₁=0 is determined integrally by c₂. Indeed the stable BSU has π₄=Z detected by c₂ and its other homotopy groups through degree five vanish. Represent the Poincaré dual of −c₂(V−8) by disjoint embedded oriented circles j:γ→Y. Their oriented rank-four normal bundles are trivial. The normal Bott pushforward `j_!(1)` has rank and c₁ zero. On the Thom space, its −c₂ is the integral Thom generator, as is seen by restricting to a fiber S⁴. Pullback by the collapse map to Y gives exactly the integral dual to the circles, so `j_!(1)=V−8` even when this class is torsion. [Atiyah, Bott and Shapiro, sections 11–12](https://ncatlab.org/nlab/files/Bott-KTheory.pdf)

The Thom projection formula reduces the Dirac pairing of uρ(V−8) to the pairing of j*uρ on the circles. The relative circle phase is its flat holonomy, with the same answer for either spin structure. Fix the overall sign by the positive fundamental instanton index. If a_D in H¹(Y;Z/4) represents the character of ρ, the complete relative light phase on these ordinary backgrounds is

```text
exp(2πi ⟨ a_D ∪ (p₁(V11_R) mod 4), [Y] ⟩ / 4).
```

The reduction uses the integral difference −4c₂(E3). Thus one universal Spin(11) characteristic class suffices for the inverse five-dimensional response on this subgroup. The response has order two because p₁ is even on these bundles and a primitive D loop times a unit color or weak instanton gives exponent 2 modulo four. The test E3=L⊕1⊕1, E2=L⁻¹⊕1 with c₁(L)² evaluating to 2 on S²×S² gives exponent 0. Trivial gauge bundle on K3 gives exponent 0 as well.

For a torsion test take Y=L(4,1)×S² with the charge-one line T on the lens space and a degree-one line F on the sphere. Use E3=T⊕F⊕(T F)⁻¹ and trivial E2. If u=c₁(T) and v=c₁(F), then p₁=2uv, a torsion class. The primitive character pairs with the dual of u by a unit modulo four, so the predicted phase is −1. Independently the twisted sphere Dirac index leaves T−T⁻¹ on the lens space, using T²=T⁻² there. Inserting T−1 gives T²−1−T+T⁻¹. Extend T as the generator line on the spin disk bundle of Euler number −4, with a flat connection at the boundary. The generator's rational self-pairing is −1/4 and the degree-four Chern character of the relative class is twice its square. The reduced relative eta invariant is therefore 1/2 modulo integers, giving the same −1. [Freed–Lott, equation (2–34)](https://arxiv.org/pdf/0907.3508)

G1–G8 remain open. The inverse phase is a target response for the relative four-dimensional light anomaly. A microscopic completion still needs its full compactified determinant and inflow on the allowed quotient backgrounds, the other localized tensors and the six-dimensional dynamics.

Certificate SHA-256 core `b3763f3e8430243d707649a3d34e97b700f7111fac1dc6095c7a812de80023d7`.
