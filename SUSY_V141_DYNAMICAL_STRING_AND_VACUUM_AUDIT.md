# V141. Instanton strings and the vacuum of the hexagonal model

**The charge-b string has a local dynamical candidate. The full vacuum remains unstabilized.** The smooth string passes the anomaly tests below. Wrapping this charge leaves an axion direction untouched. A separate change to the wall superpotential lifts the three V138 rescalings in a regulated rigid model. The change uses previously present fields. None of these calculations establishes a compact quantum gravity vacuum.

## A dynamical string with both tensor couplings

Use the [V140 polarization](SUSY_V140_DYNAMICAL_TENSOR_QUANTIZATION_AUDIT.md) and b=(2,−1) from the [corrected V132 branch](SUSY_V132_BULK_SIGN_AND_FIBRE_VIABILITY_AUDIT.md). The smooth instanton string uses the known (0,4) Sp(k) gauge theory for k Spin(11) instantons with three vector hypers. We specialize it to the current charges, orbifold projection and source sign. [Del Zotto and Lockhart, Fig. 19 and App. D](https://arxiv.org/abs/1804.09694) · [Shimizu and Tachikawa, §2](https://arxiv.org/abs/1608.05894)

| Multiplet | Sp(k) representation | Other action |
| --- | --- | --- |
| Vector | symmetric | left fermions in the normal R and six-dimensional I doublets |
| Hyper | antisymmetric including the singlet | right fermions in the normal L and I doublets |
| Half hyper | fundamental times 11 | right fermions in the I doublet |
| Three complex left Fermi fields | fundamental | determinant powers (3,2,3), net finite weights (−1,0,1) |

Use the two-derivative (0,4) Sp(k) gauge theory with positive kinetic terms, the ADHM moment-map potential and its gauge Yukawas. In a complex structure B1,B2 are symplectic self-adjoint endomorphisms and Q has size 2k by 11. For symplectic form J use [B1,B2]+Q Q^T J=0 and the compact Sp(k) real moment map (project the sum of [Bi,Bi†] and Q Q†). The three complex fundamental Fermi fields have kinetic gauge coupling and zero additional E,J interactions at vanishing bulk hyper backgrounds. This is the usual smooth instanton branch. No FI resolution or small-instanton prescription is assumed.

For one string take the two Q rows to be (1,i,0,0,…) and (0,0,1,i,…). At k=1 B1,B2 are scalar translations. The two Q rows obey QQ^T=0 and QQ†=2 I, hence traceless real moment map zero. They are independent, with free Sp(1) action. Rescaling both by a nonzero real radius preserves the constraints. The holomorphic constraint and orbit ranks give 16 centered complex dimensions plus two translations.

In units of a positive tension scale, the area term is k(t−1/t) Area. In the B1 polarization impose dH1=Z1+2k J, with J the integral Thom current. The electric factor is exp(−2 pi i k integral_sheet B1), defined as holonomy with the inflow line. A unit-period large gauge shift drops out. The magnetic singularity and the electric factor belong to the same stack. The inverse bulk line cancels the positive sheet index in these conventions. In particular the two order-three tests give j+2k=0 and j−k=0 modulo three, precisely the permitted stack residues of V140. These are charge tests. The original untwisted product needs no string.

## Comparing the fermions with the tensor response

Insert the Thom class J in the [V139 cup](SUSY_V139_BRANCHED_TENSOR_RESPONSE_AUDIT.md). The change in (Z₁+2kJ)(Z₂−kJ) gives k(2Z₂−Z₁) on the sheet and −2k² times the normal Euler class by self-intersection. Let cL,cR,cI denote second Chern classes, with e(N)=cR−cL. Take λΣ=p₁(TΣ)/2, p=p₁(V), and h the underlying determinant. The required sheet polynomial is

    k(λΣ − 2p + 22h² − 4d²) + (2k²−k)cL − (2k²+k)cR.

The signed complex Weyl rank is −12k. In fundamental units the Sp(k) anomaly is 2(2k+2)−2(2k−2)−11+3=0. The fermions give exactly the displayed polynomial with −4k d² replaced by 9k cI + 2k τ², where τ is the order-three compensator. The mixed hτ term vanishes. In the split free region d=−τ and cI=−τ². The difference −3k τ² vanishes as a differential character. This uses a flat finite R twist.

The independent relative Dirac eta calculation on L(3,1) gives **0, 2/3, 2/3 turns** for one string at twists 0,1,2. This matches −4j²/3 modulo one for each of the three determinant holonomies. The certificate also checks stacks two and three. The area term, charge projection, index and lens comparisons leave global gluing, small instantons and intersections with the walls unresolved.

## What a wrapped string can do

Wrap the internal quotient once with stack k, periodic spin on the covering torus, no vertical flux and trivial Sp(k) lift. Use V139 horizontal transport. A positive chiral spinor uses the square root of the canonical line, hence phase +1 modulo three, and the opposite spinor has −1. Keep the constant modes when this weight plus the internal character vanishes. The real Pfaffian counts each kept component once, since the opposite-spin conjugate has opposite horizontal weight. Nonzero eigenmodes are paired in the index. The two surviving Fermi components have opposite determinant powers ±3.

The signed horizontal weight is −14k. On the product with d=H+a and basic normal and gauge bundles, sphere integration of k b·Z−2k² e(N) gives −8k a. The difference −6k a vanishes. On the smooth instanton branch the gauge constraints and quotient remove the vector count from the right movers. The remaining 18k and 4k agree with the 4D indices of one Spin(11) adjoint Weyl field and two vector chirals. This projection omits mass insertions and independent wall intersection fields. It provides no nonzero superpotential prefactor. Even at k=1 the free zero-mode measure has many more modes than the two superspace modes.

Even granting a nonzero amplitude, the topological phase for k wrappings is 2πk(−φ₁+2φ₂). Every harmonic preserves the shift (φ₁,φ₂) → (φ₁+2ε,φ₂+ε). With ungauged angles and no additional shift-breaking operators, a full-rank vacuum Hessian is impossible. In tension units the real action is k A(t−1/t). Dependence on that real combination alone also leaves a real flat direction, though prefactors could depend on both A and t.

## Testing a second charge

The conditional V132 fibre charge (−1,0) would couple to −φ₂. The combined angle matrix has determinant one and the real actions A(t−1/t), A/(2t) have Jacobian −A/t. This identifies a possible independent source.

Take the V132 level-one current sector and eight transverse bosons, four translations and four compact scalars on two hexagonal tori. Use two right-moving real quartets. The translation fermions transform as L times I, the internal fermions as R times a spectator doublet. The finite I rotation acts on the internal bosons by opposite cube roots, with spectator action trivial. These are free (0,4) multiplet assignments. The left currents have the V132 Spin(11) embedding and net shift s=(1,−1,0,0,0,0,0,1,1,0) on the last ten fermion planes. This is an extra flavor choice after including the external twist. The lift has even sum, squared norm four and zero inner product with the determinant charges.

For the fibre the target is −Z₂. The current sector gives p/2+37h²/2+2τ². The right quartets supply cL+cR−τ², and the gravitational coefficient is −λΣ. Thus on the free complement the difference from −Z₂ is −3τ². This only matches a relative anomalous sector with inflow. Gauging the internal rotation alone as an ordinary free heterotic orbifold would require (||s||²−2)/6 integral. Its residue is 1/3, so that standalone construction fails. This control does not include the geometric tangent action or a compensating bulk line. [Heterotic modular constraint, eq. 27](https://arxiv.org/abs/1012.3350)

For periodic covering fermions before a spin-structure sum, four left and two right components survive. Their weight 4−2 agrees with the sphere pushforward +8 modulo three. More generally let n count shifted planes. The relative anomaly requires n/2−1=4 modulo three. Each shifted plane gives one left constant component, so n=1,4,7,10. The census counts all 3^10 labeled residue assignments subject to this condition and zero total invariant determinant charge. None has only the two right modes. This leaves insertions or different dynamics necessary in this test. Of 59,049 assignments, 6 have one surviving left component, 328 have four and 1,148 have seven after both tests. Ten would give an odd signed sum of determinant charges.

This trial tests free fields only. Removing extra currents, computing the global spin-structure sum, recovering the compact spectrum and coupling to the branches remain open. In particular the torus trial does not supply the six-dimensional V138 matter content or evade V132's smooth K3 exclusions. It yields no physical fibre amplitude.

## Vacuum energy of the free bulk

Use the free periodic bulk tower at zero flux with a flat product metric, trivial translations and the supersymmetric V138 rotation. The count includes the physical helicities of gravity. The constant gravity and tensor bosons are two graviton helicities, the area, two tensor modes and the tensor scalar. Hyper constants are two elevens plus eight singlets. All nonzero orbits are free triples. The signed trace vanishes at each eigenvalue. Thus the V140 tensor-only Casimir term cancels in this spectrum for a supersymmetric subtraction. This count excludes wall mixing, interactions, localized terms and SUSY breaking. The count is 1,440 bosonic and 1,440 fermionic polarizations per nonzero orbit, with 178 of each at zero internal momentum. The attractive tensor term alone cannot be used as the potential of the supersymmetric vacuum. [Six-dimensional orbifold Casimir calculations](https://arxiv.org/abs/hep-th/0506164)

## A proposed lift of the three wall rescalings

The original [V138 wall action](SUSY_V138_HEXAGONAL_SINGLET_REDESIGN_AUDIT.md) still has its three complex rescalings. The following modification is an explicit trial at fixed geometry and finite wall width. It keeps the field content and the ordinary charges. [Bulk hypermultiplets in four-dimensional superspace](https://arxiv.org/abs/hep-th/0101233)

At each site i use P=X+, M=X−, driver Z and the neutral spectator S of fermion weight −1. Retain Z(P M−v²) and m P S²/2. Choose three independent neutral bulk hyper pairs H_i,Hc_i from the 140 that retained their original projection, with rotation phases (1,1) and no constant modes. Write z=x+iy, ∂=(∂x−i∂y)/2 and dbar=(∂x+i∂y)/2. Add Hc_i dbar H_i in the bulk, a_i S_i P_i and beta_i S_i P_i² partial H_i at site i, and gamma_i P_j² partial Hc_i at j=i+1 cyclically. The first bulk term denotes the existing kinetic superpotential in cover normalization. The new wall terms are hypotheses. For dimension-one wall fields and dimension-two bulk fields, a,beta,gamma have mass dimensions 1,−3,−2. All couplings are external-gauge neutral.

The local monomials have normal weight two and invariant total rotation phase. With P of weight two, S of weight zero and ∂ of weight −2, each derivative vertex has weight 4−2=2. Define ω=exp(2πi/3), p=1/(1−ω). The three sites are 0, −pL and −2pL modulo the hexagonal lattice.

The phase-one fields obey H(omega z)=omega H(z), so partial H is allowed at a fixed site and the constant-mode ambiguity is absent. Vary Hc_i to obtain dbar H_i=gamma_i P_j² partial delta_j. The solution is H_i=gamma_i P_j² partial G(z−z_j), while Hc_i vanishes at S=0. The Schur complement adds c_i S_i P_i² P_j² with c_i=beta_i gamma_i K(p L). The odd kernel would cancel for identical symmetric sources. Here the two sources are distinct and each oriented link uses its own hyper. Its spin-normal weight −6 supplies the needed frame dependence.

In cover units L=1 put omega=exp(2 pi i/3) and p=1/(1−omega). Use the cover-normalized action with constant quotient factors absorbed into the couplings. For dbar G=delta−1/Acov the periodic inverse gives K(z)=partial² G(z)=(2/pi) sum_(m,n) (z+m+n omega)^(-3). This follows by differentiating the periodic completion of the Weierstrass zeta function twice. At p the rational sum records Im(sum)/sqrt(3). The omitted max-norm shell r has 8r terms, each denominator base larger than 3r/4. Thus the tail is at most 8(4/3)^3/N before the factor 2/pi. The magnitude of the partial imaginary part exceeds the tail bound. At −p the kernel reverses sign and at physical L it scales as L^(-3). At cutoff 8 the partial imaginary part before 2/π is -14.33038988, with absolute tail at most 64/27. A separate Fourier evaluation gives Im[L³K(pL)] ≈ -9.1195889999. [Weierstrass lattice sums](https://dlmf.nist.gov/23.2)

Use smooth, radial wall profiles of unit integral with nonoverlapping supports on the cover, projected by the rotation. The separated holomorphic kernel is unchanged by radial averaging at either end by the mean value property. No same-site exchange occurs at tree level for these independent hypers. The sourced field itself is singular in the zero-width limit. The construction uses finite width and leaves profile-dependent kinetic terms, ultraviolet matching and gravity open. The Fourier comparisons use square cutoffs 48 and 56 and heat times 0.001 and 0.0005 as numerical controls only.

The resulting rigid superpotential in each cyclic summand is

    Zᵢ(Pᵢ Mᵢ−vᵢ²) + mᵢ Pᵢ Sᵢ²/2 + Sᵢ Pᵢ(aᵢ+cᵢ Pᵢ Pⱼ²).

With Z_i=S_i=0, solve P_i M_i=v_i² and P_i P_j²=−a_i/c_i. Every nonzero choice of the three ratios has nine solutions on (C*)³ because the logarithmic exponent matrix I+2 cycle has determinant nine. The driver gradients are independent and the three S gradients add this invertible block after row and column rescaling. Consequently the 12 by 12 holomorphic Hessian is invertible for nonzero inputs, even with the S masses. W and all first derivatives vanish. At v=m=a=1,c=−1 and P=M=1 the certificate gives the exact mass check. Positive kinetic metrics preserve rank. The neutral fields do not change the gauge D-terms. At the normalized point the other spectator and Higgs bilinears retain their V138 coefficients because P=M=1 and S=0.

The normalized holomorphic mass matrix has rank **12/12** and determinant **81**. At a supersymmetric point the scalar mass matrix with canonical kinetic terms is its Hermitian square. For a dimensionless length L relative to the benchmark, Pᵢ=L and Mᵢ=1/L solve the full wall F-equations at every L. The certificate checks the null tangent including motion of the wall fields.

This is a rigid tree-level test at fixed geometry. Couplings are free, so neither the VEV scale nor the physical masses are predicted. The three ratios adjust for any L. In the branch just constructed the on-shell W is identically zero. No radion force follows from the L dependence of the exchange. A dynamical supergravity completion of these derivative terms is not assumed.

## Decision

**G1–G8 remain open.** Keep the smooth instanton dynamics and the proposed wall deformation as conditional results. A decisive next test is to construct an independent charged string in the same compact model, or derive another allowed source of the second angle dependence, and calculate the wall interactions that could saturate the wrapped fermion modes. Radius and tensor stabilization require the resulting potential and a coupled gravitational solution.

Certificate SHA-256 core `d211ac9bac0dcd5b64bb35fbdfe684e1782a8722f79918c250370a203a45433a`.
