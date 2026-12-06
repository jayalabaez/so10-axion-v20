# V116 Stratum inflow and the B0 vortex

A seven-dimensional wall-supported response is available on locally frozen compensated orbifold families. Its integral normalization recovers the V115 inverse on split tests. The smooth lens probe leaves a phase beyond the frozen ordinary tensor response. The rigid vortex equations give numerical stationary profiles for one normalized choice of couplings.

## Descent of the two wall lines

Use oriented local square-orbifold charts with the frozen lifts and the selected R-line reduction, over a closed spin five-manifold Y with an independent flat order-four D_R class a. The charge-two external line has stabilizer phase +1 at z00 and −1 at z11. Inversion of the stabilizer generator preserves these signs, so monodromy preserving the frozen line fixes both strata.

On the cover the charge-one spinor vacuum lines K_+, K_- of V115 have phases ζ³ and ζ on A and U*A, where ζ=exp(iπ/4). These use weights with (a_weak,b_color)=(2,3),(2,0) and the external translation phase at z11. The selected R factor r has phase ζ⁻¹ at both. Therefore κ00=r³ K_+ and κ11=r K_- have trivial local isotropy. The Spin(11) sign cancels the external sign in KS, and the odd R powers compensate it in KT and KN. Both lines descend to the ordinary strata. The physical external line L₂′ descends at z00.

On the split background D_R has trivial R component. The physical external line is L₂′=L₂⊗ρ, and the corrected relative line κ11 κ00⁻¹ is det(E_c)⊗ρ. The factor ρ comes from twisting three color planes by ρ⁻¹. These are identities of lines, including on torsion backgrounds.

## Unit Thom response in seven dimensions

Let X be the closed orbifold family, h′=c₁(L₂′|z00), β=β₄(a) and k_j=c₁(κ_j). Identify the two ordinary strata with Y. The response on the coarse seven-dimensional space is the exponential of 2πi/4 times the evaluation of

```text
i11_!(2 a r₄(h′−β) r₄(k11)) − i00_!(2 a r₄(h′−β) r₄(k00)).
```

Here r₄ is reduction modulo four and i_j! uses the unit oriented Thom class of the ordinary coarse normal disk. In locally unitary charts its coordinate is w=z⁴. Thom projection evaluates each wall term once. The split substitutions h′=h+β and k11−k00=c₁(E_c)+β recover the V115 inverse. The response is defined on the stated families with descended lines. Matching the off-split fermion phase is open. [Hopkins–Singer, oriented Thom pushforward](https://arxiv.org/abs/math/0211216)

Pulling back the coarse Thom class along z→z⁴ multiplies it by four, so its equivariant mod-four pullback is zero. A globally marked torus cover with a fiberwise C4 action instead has unit equivariant Thom classes on the two fixed sections of the Borel torus bundle over Y×BC4. Projection after either section Gysin map is the identity, recovering the same phase by ordinary surface-family integration. The normalization of the weighted orbifold WCS action still needs a derivation. [Atiyah–Bott, equivariant pushforward](https://www.math.stonybrook.edu/~mmovshev/MAT570Spring2008/BOOKS/atiyahbott_moment.pdf)

The flux witness S¹×S²×S² with bounding spin on the circle also rules out a universal fourth-root bordism character of the split inverse. Four copies bound the product of the two spheres with a four-holed sphere. The gauge data come from the two spheres, and primitive C4 holonomy on all four oriented boundaries extends because their sum is zero modulo four. The fourth power of any bordism character on this witness is one, while the required phase is −1.

## Smooth lens restriction

On L⁷(4;1,1,1,1) realize the deck action as left multiplication by i on the unit sphere in the quaternions squared. Right multiplication by i and j gives invariant orthonormal tangent fields. They frame the normal plane and induce a spin structure on its complement for either total spin lift. This gives a smooth normal-split test of the inherited internal D_R action.

The frozen matrices give hyper multiplicities (254,6,26,14) and vector multiplicities (26,5,20,5), counted in complex halves of the quaternionic representations. The V92 chirality convention gives relative fermion exponents 1/16 and 9/16, also recovered by direct fixed-point arithmetic. The canonical Spin^c half class is 2u² when the determinant class is u, computed on the free cocharacter before restriction. The V91 flat gauge source (−4,4)u² vanishes modulo four. Ordinary integral degree-four refinements of the standard even U action give only quarter-integral exponents and cannot match either lens phase.

For D_R² on RP⁷ the odd hyper-minus-vector multiplicity 10 gives exponents 5/8 and 3/8, outside the even U values 0 and 1/2. A microscopic parent admitting these smooth backgrounds needs an additional response on them. The orbifold wall terms have empty support there. The smooth lens probes have no established realization as frozen compact torus-orbifold families. [Monnier–Moore, finite lens phases and WCS](https://arxiv.org/abs/1808.01334)

## Rigid vortex witness

Finite energy around a vacuum annulus forces the driver products to have zero winding. For B0 winding n and X winding m, the windings of (Phi_+,Phi_−,B0,X,Xbar) are (2n,−2n,n,m,−m). The angular holonomies divided by 2π are n/4 and (m−3n/2)/10 in the original charges. Every disk spanning such a loop with n nonzero contains zeros of both Phi fields. At a smooth B0 zero the SB auxiliary term is nonzero because v_B² is nonzero. The usual rigid N=1 magnetic string projector requires F_i=0, so this core breaks that supersymmetry. [Dvali–Kallosh–Van Proeyen, F-term strings](https://arxiv.org/abs/hep-th/0312005)

For a numerical sample choose n=1, m=0, canonical scalar kinetics, a unit Abelian kinetic matrix in the charge-two external and determinant X coordinates, and unit driver couplings and vacuum products. The five scalar and two angular gauge profiles solve the radial Euler–Lagrange equations at three pairs of inner and outer cutoffs (0.0001,8), (0.0001,12), (0.00001,16). Use leading regular-core powers and exact outer vacuum data. Each run gives dimensionless tension 23.49151 to five decimals, relative collocation RMS at most 10⁻⁷, and integrated magnetic–potential scale balance error below 10⁻⁴. Stability, the exact infinite-domain limit and the microscopic six-dimensional couplings remain open.

G1–G8 remain open. The wall response recovers the split anomaly inverse. Matching the off-split fermion phase, supplying the smooth inverse in a microscopic parent, and solving the six-dimensional core still require separate constructions.

Certificate SHA-256 core `ccd590e0072b2cd9822306f14803bed6bfd047e4ecabdcab3d458fa0fed05a68`.
