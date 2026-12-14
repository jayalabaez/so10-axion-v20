# V143. Two independent gauge charges and a conditional isolated vacuum

**The redesigned four-dimensional model fixes the area, the tensor scalar and both tensor angles.** Its hidden and tensor mass matrix has rank 34/34. A separate test including 12 wall fields has rank 46/46. The scales and some couplings are inputs. A compact six-dimensional solution remains unproved.

[The V142 gauge sector](SUSY_V142_WRAPPED_WALL_INSTANTON_AUDIT.md) still leaves the shift (2,1) free. V143 changes the gauge group, matter content, symmetry breaking and wall interactions. The torus, its order-three quotient and the [V140 tensor polarization](SUSY_V140_DYNAMICAL_TENSOR_QUANTIZATION_AUDIT.md) are retained. Previous passes that depend on the group or spectrum require fresh verification.

## The second charge

Use a hidden SU(2) inside Spin(14) and a separate hidden SU(3). Denote by b the original instanton charge and by cH the additional one. The new SU(3) is distinct from visible color.

| Gauge instanton | Tensor charge | Angle coefficients | Pairing with (2,1) |
| --- | --- | --- | ---: |
| Hidden SU(2) | (2,−1) | (−1,2) | 0 |
| Hidden SU(3) | (−2,−1) | (−1,−2) | −4 |

Use the tree-level chiral coordinates Z=2π[A(t,1/(2t))+i(φ₁,φ₂)] with period-one angles. A includes a common positive tension unit. For an integral instanton use exp(q·Z), q=(Q₂,Q₁). The real actions are S_b=2πA(t−1/t), S_h=2πA(t+1/t). The ratio of the two angular metric entries for a logarithmic product metric agrees with V140. This is an effective holomorphic normalization. A full Kähler reduction and threshold calculation have not been performed.

The angle matrix has determinant 4. For positive real matching factors and targets the solutions in period-one coordinates are (0,0), (0,1/2), (1/2,1/4) and (1/2,3/4). For dimensionless actions satisfying 0<S_b<S_h the inverse is t²=(S_h+S_b)/(S_h−S_b) and A=sqrt(S_h²−S_b²)/(4π). Nonzero complex thresholds shift the angle solutions. The four representatives count solutions on the original torus for fixed phases, before additional identifications or interactions.

## Why these sectors can generate a potential

For N flavors of supersymmetric SU(N) gauge theory the moduli obey a quantum constraint. This provides dependence on an instanton factor even when extra zero modes prevent an ordinary superpotential from a single instanton. [Seiberg, §4](https://arxiv.org/abs/hep-th/9402044) · [Intriligator and Seiberg, §4](https://arxiv.org/abs/hep-th/9509066)

In the decoupled four-dimensional N=1 supersymmetric QCD limit use Pf(V)=Λ₂⁴ for four SU(2) doublets and det(M)−B Btilde=Λ₃⁶ for three SU(3) flavors. Add W=sum_i κ_i D_i (I_i−I_i*) with nonzero couplings. Here D_i denote new singlet chiral drivers, I_i the six V entries, nine M entries and two baryons. The star labels fixed target parameters. Use V12=V34=v₂², M=v₃² times the identity and all other entries zero. Both targets are on smooth quantum branches at the scales they fix. A field-independent constant in W is set to zero. These interactions and target scales are new model inputs.

In particular, the two target equations are

    v₂⁴ = μ⁴ C₂ exp(−Z₁+2Z₂)
    v₃⁶ = μ⁶ C₃ exp(−Z₁−2Z₂).

Here Z labels the four-dimensional chiral coordinates. The coefficients C₂,C₃ absorb matching factors. The constraints are imposed on the quantum moduli spaces. The selected nonzero Pfaffian and determinant with vanishing baryons would be impossible on the classical spaces.

Write Λ₂⁴=μ⁴ C₂ exp(q_b·Z), Λ₃⁶=μ⁶ C₃ exp(q_h·Z). Take μ above both strong scales and below the extra charged thresholds. With positive target values and unit matching constants, choose v₂/μ=exp(−12), v₃/μ=exp(−40/3). These are chosen benchmarks, not predictions. In general S_i=log|C_i|+2N_i log(μ/|v_i|). Choosing target ratios outside the chamber invalidates this solution.

The example gives S_b=48, S_h=80, **t=2.0 and A=16/π ≈ 5.0929581789407**. These values demonstrate existence for selected couplings. There is no prediction of a dimensionful compactification scale.

Independently rescale the two target ratios and two absolute matching factors within [1/f,f]. S_b varies by at most 5 log f and S_h by 7 log f. The smallest t and largest area occur at minimum S_b and maximum S_h. The opposite corner reverses both extrema. This checks an open range of constant inputs. It does not bound actual compactification thresholds. For f=2 the extrema are approximately t=1.791 to 2.312 and A=4.358 to 5.748. Every point in that box stays inside the positive cone.

### Checking the minimum

Normalize each composite by its target scale and use local variations of Z. In the constraint Jacobian the columns of v12 and m0 form the identity. Eliminate these two variables on the smooth chart. At zero drivers W and all first derivatives vanish. The remaining 17 independent coordinates include both moduli. Their map to all 17 composites has determinant of magnitude four in normalized units. The holomorphic mass pairs these coordinates with 17 drivers. This gives 34 massive chirals, with no auxiliary constraint multipliers counted. At a supersymmetric W=0 point any regular positive Kähler metric preserves the rank and positivity in this block, also in a four-dimensional supergravity truncation without extra sources.

For a numerical-coordinate check take unit driver couplings and canonical kinetic terms on this chart. Minimize the quadratic energy over the other 15 composite variations. The two diagonal SU(2) entries share the first constraint variation and the three SU(3) diagonals share the second. The result is q transpose diag(1/2,1/3) q. This checks readjustment of the hidden composites. The matrix entries are not predicted physical masses. In this diagnostic the matrix is [[5/6,−1/3],[−1/3,10/3]], with determinant 8/3 and positive trace. It acts on the complex moduli and therefore tests the angular and real directions.

For a joint 4D test take the V141 normalized 12-field wall superpotential with constant holomorphic coefficients at its reference point. Write P_i=X+ and M_i=X−. Allow the hidden matching factors to vary as P₀² M₀¹⁴ M₁² M₂² and M₀⁸ M₁⁵ M₂⁵. These are deliberately chosen mixing tests with the mass-insertion powers, not computed thresholds. All factors are one at the benchmark.

The linearized constraints now contain the two threshold gradients in the wall columns. The 17 driver equations still force all composite variations to zero. The invertible 17 by 17 composite Jacobian in the other hidden equations first forces all driver variations to zero. The wall Hessian then fixes the 12 wall variations. Finally the rank-two gauge matrix fixes both complex moduli. Hence arbitrary finite first derivatives of nonvanishing wall-only matching functions preserve rank in this ansatz. Direct holomorphic dependence of the wall superpotential on the moduli would require a new check. The normalized holomorphic determinant is -1296.

The V141 exchange calculation at fixed geometry gives a physical L^(-3) coefficient. Freezing holomorphic coefficients in a four-dimensional chart is an additional assumption. A dimensional reduction must determine field normalizations and moduli dependence. The 46-field test excludes visible matter, other light singlets, gravity and the massive tower. [V141 wall exchange](SUSY_V141_DYNAMICAL_STRING_AND_VACUUM_AUDIT.md)

## Six-dimensional candidate

Use Spin-c(14) times a separate simply connected SU(3). Write u=ch2 of its fundamental, equal to minus c2. All bulk hypermultiplets are full. Each complex triplet entry denotes one hyper with its conjugate understood. Opposite external charges remove the SU(3) cubic times U(1) anomaly. Three new neutral 14s cancel the irreducible Spin(14) quartic together with the original three charged vectors. The extra triplets replace charged singlets at fixed abelian moments. Only the neutral bin adjusts H−V.

| Field | External charges and multiplicities |
| --- | --- |
| Spin(14) vector hypers | 6, 4, 6, 0, 0, 0 |
| Hidden triplet hypers | six at +8, six at −8, thirty neutral |
| Singlet hypers at 0, 2, 4, 6, 8 | 56, 3, 16, 5, 54 |

Counting with representation dimensions gives (H,V,T)=(344,100,1) and H−V+29T=273. The two abelian moments are 7440 and 419136. Let h be the determinant class, ℓ=(p₁(V₁₄)−h²)/2, λ=p₁(T)/2 and d the [V139 branch class](SUSY_V139_BRANCHED_TENSOR_RESPONSE_AUDIT.md). The proposed coarse sources are

    Y₁ = λ + 2ℓ − 58h² − 2u − 4d²
    Y₂ = λ −  ℓ − 19h² −  u − 4d².

The old vector b=(2,−1) is orthogonal in U to the primitive direction cH=(−2,−1). This is necessary without fields charged under both simple groups. The sign is chosen by j·cH=t+1/t. The new product term is u(−3λ+96h²)+2u². Equating the λu and u² coefficients selects 42 triplets. The h²u term then requires the sum of external charge squares to be 768. The class u is integral and cH belongs to the old even lattice. The simply connected SU(3) count obeys 42−6=0 modulo six. This is a polynomial and charge test, without a complete global anomaly or ultraviolet construction. [Anomaly equations](https://arxiv.org/abs/1111.2351) · [Quantization](https://arxiv.org/abs/1711.04777) · [Six-dimensional global tests](https://arxiv.org/abs/2012.11622)

### Projection and wall cancellation

Keep the hexagonal V138 inverse-spin compensator, trivial translations and trivial simple-group gauge twists. Keep the original three vector phase pairs (0,2),(1,1),(2,0). Give all three new vectors and 42 triplets (1,1) so they have no constant chiral field. Switch 42 neutral singlets and the same two conjugate pairs of determinant powers 1 and 2. Nontrivial-character hyper rank rises from 30 to 74, exactly the increase of the gaugino rank. The retuned singlet zero modes have the same allowed X+ bilinears as V138.

The geometric bulk index at each fixed point is

    s [−4ℓ − 165h² − 10u + (61/12)λ + (443/6)s²].

At each site replace the weight-one 11 by two weight-one 14s. Add 15 neutral fermions and a pair of determinant powers ±3, all of weight −1. Taking all 17 neutral would leave +9 s h². Add a 3 and conjugate 3 of the new SU(3), both of weight five, and six neutral fermions of weight −5. Keep the original singlet packet and X drivers. The positive-weight blocks admit X− and X−^5 masses, respectively, and the negative-weight blocks use X+ and X+^5. The new light hidden fields and their massive partners below cancel pairwise in the wall index.

Use the same localized −tau E term as V138. The new SU(3) has trivial stabilizer and its new integral class is pulled from the quotient. The V139 difference of sources is unchanged. The smooth order-three and horizontal product comparisons check coefficient divisibility for flat characters. They do not certify a full equivariant determinant or a microscopic string sector for the enlarged group. The certificate records the cleared differences and the three local sums. [Original V138 projection](SUSY_V138_HEXAGONAL_SINGLET_REDESIGN_AUDIT.md)

### Symmetry breaking and light matter

At the Higgs site take the complex adjoint orbit of v diag(J,J,2J,2J,2J,3J,3J), with J the real plane rotation generator. The centralizer has unitary blocks of sizes 2,3,2. The compact representative commutes with its adjoint. The orbit has 74 tangent directions, all on broken complex gauge orbits. The V134 bilinear with H−iv now has rank 12 of 14. Both kernel components are in the first block. The two original line pairs and a new determinant pair for the last U(2) have nonzero fixed products, equal magnitudes within each pair and three independent abelian charges. Their product drivers and the extra line pair have the same dual-partner construction as V138. The last U(2) leaves a hidden SU(2).

In the unitary centralizer let w,c,r be the three determinant characters and h the external determinant line. Taking the spin lift of the three real unitary blocks together with the external plane gives a root z with z²=w c r h. Project to the V134 group by keeping the first two matrices and z, replacing h_old by h r. Pull back the family and mirror couplings along this map. A bulk Higgs of external charge ±6 uses h^(±3) rather than (h r)^(±3), so dress it by the corresponding power of the new determinant breaking line when it occurs in a pulled-back Yukawa. The new breaking lines have scalar normal weight zero. At r=1 the reduced group is the old group times SU(2) with no further identification. This preserves the three light families and one weak Higgs pair at the projected level. [V134 breaking and family construction](SUSY_V134_UNTWISTED_GAUGE_HEXAGONAL_VACUUM_AUDIT.md)

Add both hidden sectors at the Higgs site. For U(2) use two fundamental and two dual chirals. For the separate SU(3) use three flavors of triplets and antitriplets. All these light quarks have scalar normal weight zero. Give every chiral a partner in the dual representation with the opposite fermion weight. Only the partners receive the symmetric evaluation mass dressed by X−. For each independent composite coordinate introduce a gauge singlet driver of scalar weight two and its opposite-fermion-weight partner with an X+ mass. Operators fixing a hidden U(2) baryon to zero use the opposite determinant breaking field to make the operator neutral. All driver terms then have weight two. The SU(3) baryon terms require inverse powers of a mass scale. The trial sets other superpotential terms to zero.

Each added chiral and partner has opposite full wall index. The two hidden SU(2) descriptions have even doublet count before and after removing partners. Both gauge groups are vectorlike in the light theory. The original family cancellation pulls back with the group map. These are checks of the effective wall fields at the orbit and the usual doublet parity, without an all-background bordism proof.

For the last SU(2) the 14 has two doublets, so the embedding has unit index. The 24 gaugino modes leave four. The dual orbit consumes ten X− factors, the six spectator 14s six, the hidden quark mirrors two and the bulk Higgs block two X+ factors. For the separate SU(3) the three spectator pairs and the quark mirrors require 15+3 X− factors. The UV weights −32 and −36 agree modulo three with −8 and +24 from integrating the two tensor couplings over the sphere. The mass insertions restore zero horizontal weight in both low-energy blocks. Each has 2N gaugino and 2N matter modes, consistent with a quantum constraint. These powers test phases and do not normalize the strong scales.

## Decision and next falsification test

**G1–G8 remain open.** The redesign supplies an independent charge and an isolated supersymmetric stabilization sector for explicit effective inputs. It does not establish that the assumed holomorphic matching, absence of competing operators and regular kinetic terms follow from the same six-dimensional action. In particular the hidden SU(2) shares its parent coupling with color and weak interactions. A decisive test is to compute the heavy thresholds and check whether both hidden strong scales, the visible couplings and the proposed wall matching can coexist below the compactification scale. The full global anomaly, string and defect sectors, visible flat directions and gravitational equations remain open.

Certificate SHA-256 core `c3a9cf71b19b08e7a9fafaca171767a37401b3578adf50f6f584d2227918d3e0`.
