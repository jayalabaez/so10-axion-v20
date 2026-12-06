# V115 The B0 defect response and the limits of ordinary inflow

On the closed split backgrounds of V114, the zeros of B0 support a quantized inverse of the residual order-two fermion phase. The existing doublet mass determines a rank-two defect index bundle and fixes the inverse eta phase on each oriented sheet. Two tests exclude responses built solely from the ordinary gauge data described below.

## The defect index fixed by the existing mass

Let Y be a closed spin five-manifold in the split product family. Use L=L₂ for the honest charge-two line, h=c₁(L), e=c₁(E_w), c=c₁(E_c), a=a_D and β=β₄(a). The charge-one flat line is ρ. Charge conjugation of H_dSigma gives the right Weyl bundle E_wρ⁻¹, while H_uB is a left Weyl in E_wL⁻²ρ⁻¹. The existing B0 vertex maps the left bundle to the right by multiplication by a section of M=L².

For a transverse section, write j:Z³→Y for its oriented zero locus with normal line M|Z. Its integral dual is 2h, including torsion. The specified root L|Z supplies the spin structure of the normal plane and hence induces a spin structure on Z. The two normal spinor weights compensate the left and right line powers by L and L⁻¹ respectively. Both restrict to the same rank-two defect bundle F=E_wL⁻¹, with finite charge −1 in the chiral index.

The Koszul complex M⁻¹→1 is exact away from Z. The complex normal Thom class is the spin Thom class tensored with L⁻¹, as its two normal spinor lines differ by M. Thus j_!^spin(F)=[E_w](1−[M]⁻¹). Put u=ρ⁻¹−1 in flat K theory. The V114 relative class is −j_!^spin(j*u F). Spin K-theory pushforward and the eta pairing then give the original relative phase exp(−2πi ξ_Z(j*u F)). The desired inverse has +ξ_Z. This identifies the normal mass symbol and its anomaly. Counting the same doublet defect modes again would count the parent anomaly twice. [Atiyah–Bott–Shapiro, §12](https://ncatlab.org/nlab/files/Bott-KTheory.pdf) · [Freed–Lott, eq. (2–33)](https://arxiv.org/pdf/0907.3508)

## Integral response on the zero set

There is a closed formula for the inverse eta phase. In dimension three the odd Clifford volume element is real, and charge conjugation makes ξ(ρ⁻¹−1) and ξ(ρ−1) equal. Their sum in the pairing is ξ((ρ⁻¹−1)(1−ρ)). Thus the ξ pairing with the rank-two F reduces to the flat u paired with the rank-zero class [F]−2−([ρ]−1). Its first Chern class is e−2h−β. On a three-complex the first Chern class determines the rank-zero class. The integral dual can be represented by embedded circles with normal Bott class, along which u pairs by the inverse holonomy of ρ. With the V114 orientation convention the inverse on each sheet is

```text
exp(2πi ⟨ j*a ∪ r₄(j*(β − e + 2h)), [Z]₄ ⟩ / 4).
```

Here r₄ reduces integral cohomology modulo four. Cupping the degree-three class with the section Thom class in H²(Y,Y minus Z;Z/4) gives a supported degree-five representative. This has a well-defined mod-four evaluation and extends across homotopies of transverse zero loci. On the full divisor the projection formula multiplies the integrand by 2h. It gives the same inverse as the simpler defect integrand −a r₄(c+β). Indeed h=e+c mod two from the quotient, so the difference of absolute exponents reduces to 2⟨āh̄²,[Y]₂⟩ mod four. It vanishes by the spin Wu formula since Sq²(āh̄)=āh̄², using the mod-four and integral lifts. A mod-two Thom class alone pushes forward to zero and loses the sign.

For S¹×S²×S² with h the first sphere generator, a degree-two B0 section can have two simple zeros on that sphere. The eta inverse is −i on each of the resulting sheets and their product is −1. The simpler representative gives +i on each sheet and the same full product. On L(4,1)×S² with L the primitive lens line, the zero link for M represents twice the integral torsion generator. Its product with S² gives the inverse −1 even though the charge-eight Phi lines are topologically trivial. The second V114 lens witness with trivial color bundle gives −1 from the Bockstein term alone.

## What the saved inflow would have to distinguish

V91 supplies an ordinary cocharacter test and a torsion choice on determinant-μ4 G8. V92 tests that choice on four ordinary seven-dimensional lens backgrounds. V93 supplies formal local polynomial descent. These results leave the equivariant restriction to the compensated compact family undetermined. Local curvature descent alone has no test of the flat finite torsion component. [V91](SUSY_V91_SPINC_QUANTIZATION_TENSOR_CONE_FINITE_TORSION_AUDIT.md) · [V92](SUSY_V92_PROJECTORS_LENS_WCS_COMPACT_DECK_ROOT_AUDIT.md) · [Monnier–Moore, Appendix B](https://arxiv.org/pdf/1808.01334)

On Y=S¹×S²×S² fix L₂=L_u, primitive a on S¹ and the same underlying complex vector E=L_v⊕L_(u−v)⊕1³ with canonical Spin^c lift and product connections. Take E_w=L_v⊕1 in the first reduction and E_w=1² in the second, with E_c the complement. Their required inverse phases are −1 and +1 respectively. The ordinary base Spin^c(11) bundle and its connection, a and tangent data coincide. Any response on those inputs must give the same answer. The frozen vertical W action distinguishes the reductions, so equivariant inflow can retain the missing input.

A second test addresses a phase that sees the reduced gauge bundle only through its twist by the central gauge component of D_R. That component is g=[qhat⁻¹,ζ] with g⁴=1 modulo the inherited central sign. It twists both E_w and E_c by ρ⁻¹ and L₂ by ρ. Any fixed response F evaluated on that bundle alone must give the ratio F(P star a)/F(P), whose two successive a ratios multiply to the 2a ratio. On the V114 Bockstein-only witness the three required ratios for (P,a), (P star a,a) and (P,2a) are −1,+1,+1. The first twist changes c to c−3β, so c+β becomes even in this example. The two factors multiply to −1, which disproves the required ratio identity. A response with independent finite, flavor or equivariant defect data lies outside this test.

## A response that retains the two order-four strata

The frozen Q at z00 selects the positive complex five-plane E_w⊕E_c. WQ at z11 selects E_w⊕E_c* since W changes the color sign. For each polarization, the spinor vacuum line has weight minus one half the sum of its five complex weights. Its Spin(11) central sign is −1. Tensoring with external charge one supplies the second −1 and descends to honest gauge lines K_+ and K_- at the respective strata. Switching the three color weights reverses their contribution. Thus K_- K_+⁻¹=det(E_c) as characters on the connected common centralizer. Equality of characters gives equality of the associated lines even on torsion backgrounds. [Frozen twists and strata](SUSY_V71_SPIN11_NORMAL_BUNDLE_EQUIVARIANT_GS_AUDIT.md)

With hats denoting degree-two differential characters of the lines, a quantized response on the split family is exp(2πi ∫_Y 2 ρ̂ L̂₂(K̂_- − K̂_+ + ρ̂)). The flat factor ρ̂ reduces the differential product to the cup pairing with its holonomy and the integral classes of the other factors. The factor of two gives exactly the V114 sign, which is its own inverse. The K̂_± terms therefore use distinguishable wall data with integer coefficients. If the central gauge twist is included in the wall connections, the relative vacuum line gains ρ⁻³=ρ, and the determinant line gains ρ as well. Equivalently one can use the twisted relative vacuum line directly and replace the twisted external line by its difference with ρ̂. [Hopkins–Singer, differential products](https://arxiv.org/abs/math/0211216)

## Status

The inverse cancels the relative fermion phase when supplied as a response on the closed split test backgrounds. The existing mass gives an index on a prescribed zero locus. A physical vortex core and a microscopic equivariant inflow or additional inverse defect sector still need a construction. At a smooth B0 zero the driver Phi_minus B0²/M*=v_B² with v_B nonzero leaves the fixed F-flat vacuum branch. G1–G8 remain open.

Certificate SHA-256 core `1a8854e3216455b3b2e399abe4bfe2305a508ad5b638c45631950fd2540f37e1`.
