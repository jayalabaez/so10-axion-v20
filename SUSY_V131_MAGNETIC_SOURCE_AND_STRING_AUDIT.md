# V131. Which strings can cancel the full lens-space tensor charge?

The V130 current at the origin cancels the torsion charge seen by integration over the torus. It leaves a second contribution tied to the determinant flux through the sphere. On the smooth cover, a signed combination at two fixed sections cancels the entire integral source with the known SO(11) instanton-string charge. At the orbifold fixed points the inherited tensor class has a component that no stack of those strings can cancel. A formal solution on a spin double cover requires extra charge. [V130 calculation and hypotheses](SUSY_V130_LENS_TENSOR_AND_ATLAS_AUDIT.md)

## Full source on the smooth seven-manifold

Use the primitive compensated deck, zero independent horizontal tag and unit sphere flux. Write f for the sphere class, u for the generator of H²(L(8,1);ℤ) of order eight, and d for the order-two Wilson line on both torus translations. The product gauge background has one weak sphere line and three color planes carrying d. The combined deck acts trivially on the five positive vector planes and by the primitive eighth root on the charge-one vacuum line. Thus the latter has class u up to d, and the external determinant has class f+2u+d. Keeping the deck action matters even though it disappears from the fibre integral. [Compensated deck](SUSY_V113_COMPACT_WALL_MONODROMY_AUDIT.md) · [Fixed-point vacuum characters](SUSY_V116_STRATUM_PUSHFORWARD_AND_VORTEX_AUDIT.md)

For the inherited even hyperbolic lattice U, the two integral degree-four source classes are

`Y₁=4fu,     Y₂=6fu+fd+d².`

These follow by substituting the five roots (f,0,d,d,d) and vacuum class k into ℓ=−c₂(E)−2c₁(E)k−2k², then Yᵢ=λ−bᵢℓ+τᵢh′² with b=(2,−1), τ=(−60,−18). Here λ=0 because the spin normal contributes 2u² pulled back from a three-manifold. The tensor source uses the integral half-class before evaluating torsion. [Frozen tensor factorization](SUSY_V119_RETUNE_AND_RESPONSE_COMPATIBILITY_AUDIT.md)

Let E₀ and E₁ be the Thom classes of the origin and opposite quarter-turn fixed sections. E₂ denotes the single orbit consisting of the two order-two points, with degree two on the torus. The quarter-turn normal has class N. Fibre degrees and restrictions at the two sections give N=E₀+E₁−E₂ and d=2E₁−E₂. The sections are disjoint and Eᵢ²=N Eᵢ. On the lifted family N=2u these formulas imply d²=4u E₀. Independently, on the five-dimensional lens-torus factor, the Poincaré dual of d² has deck component four and translation component zero. The latter follows from the spin Wu formula applied to the fifth power of the mod-two translation character.

In the convention Y+bW=0, one complete signed current is

`W=4u E₀+f(E₁−E₀).`

Indeed W=Y₂ and 2W=−Y₁. Both tensor equations hold before fibre integration. The result uses only the charge b=(2,−1), realized in the local SO(11) three-vector instanton-string subsector. At odd sphere flux the fd term cannot come from any ordinary integral current on the coarse quotient. The coarse sphere's point class pulls back to 4E₀, whereas d is an independent order-two class. [V83 instanton-string construction](SUSY_V83_CYCLIC_PARENT_WCS_INSTANTON_STRING_AUDIT.md) · [Del Zotto and Lockhart](https://arxiv.org/abs/1804.09694)

## What changes at the orbifold stabilizers

To test an equivariant extension, pull the vertical C4 rotation back to C8, where the geometric spin and gauge lifts exist. Keep the frozen ordinary Green–Schwarz characteristic on this pullback. Write v for the vertical generator, w=u+v for the half-normal root and N=2w. The five plane classes acquire 2v, and the vacuum line acquires 3v. The same integral polynomial now gives

`Y₁ = 4fu+4fv+4uv+6v²,     Y₂ = 6fu+2fv+4uv+4v²+fd+d².`

Two restrictions test different requirements.

1. **At a fixed point**, χ(p,q)=p+2q kills the entire instanton-string charge direction. Yet χ(Y)=3λ−96h′²=6w². At a quarter-turn fixed point with the horizontal background restricted to a point, this is 6v² in H⁴(BC8;ℤ)=ℤ/8. At an order-two point it is 2v² in ℤ/4. Both are nonzero. Moreover H⁴(BC4) pulls back to multiples of 4v² on BC8. An ordinary unlifted stabilizer counterterm cannot supply the required 2v². A change to the equivariant tensor prescription would itself require a derivation.
2. **Away from the fixed points**, choose any regular point of the torus and a horizontal deck accompanied by the inverse vertical rotation. The point is fixed by this combined action, so it defines a test copy of S² × L(8,1) disjoint from all the fixed strata. There v=−u, d=0 and the integral source restricts to (0,4fu). The Künneth formula gives fu order eight. Every current supported only on fixed strata vanishes on this copy. For an additional horizontal tag of weight a the second component is 4(1+a)fu. This particular bulk obstruction disappears for odd a, including the countertwisted V130 test.

These obstructions apply to the stated inherited characteristic and spin-cover pullback. A genuine microscopic orbifold theory also needs its regulator, source couplings and a prescription for descent. [Green–Schwarz terms on topologically nontrivial backgrounds](https://arxiv.org/abs/1808.01334)

## An integral solution on the spin cover

For the frozen horizontal tag, take b=(2,−1) and e=(1,0) in U. The currents below give Y+bW_b+eW_e=0 in integral cohomology.

```text
W_b = 4fu + f(E₁−E₀) + (2f+2v)N + 4w E₀
W_e = −3w N
```

The divisor formula for N puts the terms involving N on fixed strata. The bulk term 4fu supplies the regular-point restriction. The equality follows by substituting W_b=Y₂ and 3wN=χ(Y). For horizontal tag a, replace 4fu by 4(1+a)fu and add 2auN to W_b. The same W_e works in all four tag choices.

The extra charge has a candidate interpretation in the conditional V91 geometry. With reversed orientation, −e is the fibre of the Hirzebruch surface F₄ and has positive tension 1/(2t) in its chamber t>1. A curve mS+nF has χ=−n. At a quarter-turn point a supported unit Thom current has Euler factor 2v, so supplying 2v² requires an odd fibre coefficient in at least one contributing charge. The fibre is the simplest such candidate. Its realization as a string of this compact model and its equivariant worldsheet action are open. [V91 lattice and cone assumptions](SUSY_V91_SPINC_QUANTIZATION_TENSOR_CONE_FINITE_TORSION_AUDIT.md)

## String phase and remaining physics

On the V130 origin representative, the sphere times a class-four lens loop, the ordinary tensor inflow polarized along b has linear class −Y₁+2Y₂=λ+4ℓ+24h′². Its phase and the normal Euler self-term both equal +1 for the product connections. The extra reference sign in the two α=1 sectors therefore requires another contribution on this representative. A marked worldsheet model realizes it with two complex fermions of each chirality. Their virtual bundle (Mˡ−1)(L−1) isolates the mixed index l c₁(M)c₁(L), where M is the chosen normal root and L the determinant. Its determinant line supplies gluing on marked spin boundaries. This construction proposes additional worldsheet matter. Its identification with an inherited string, and its descent at unmarked boundaries and junctions, remain open. [String anomaly inflow](https://arxiv.org/abs/1608.05894) · [Dai–Freed determinant lines](https://arxiv.org/abs/hep-th/9405012)

The complete smooth current distinguishes two existing gauge determinants that give the same sign on the origin cycle alone. The additional signed sheets are copies of L(8,1) at z11 and z00. On them d restricts to 4u and 0 respectively. For a determinant class r f+s u+t d, the unit-level mixed exponent on the three sheets sums to r/2+(s+4t)/8−s/8, or (r+t)/2 turns. Coupling to the physical external determinant h′=f+2u+d gives **+1** on the complete current. Coupling to the weak determinant det(Ew)=f gives **−1** at odd level and reproduces the two V130 reference signs. The frozen Wilson lines distinguish the weak plane on this marked family. The ordinary polarized bulk inflow agrees on the two lens sheets and cancels in their signed sum. Possible quadratic interactions between sheets and junction phases remain undetermined.

In fact every one-dimensional character of the connected Spinᶜ(11) gauge group is a power of h′. Spin(11) has no nontrivial character, and the diagonal central quotient requires even external weight. Hence every mixed coupling built only from the root and first Chern classes of complete ambient gauge representations with commuting root charge gives +1 on this cycle. The successful weak-determinant coupling uses the Wilson-line reduction of the gauge group.

G1–G8 remain open. V131 solves the smooth integral magnetic-charge problem on the lens test and rules out a completion using only the known instanton charge for the tested equivariant extension. The remaining physical question is whether the candidate fibre string and its fixed-point couplings can arise from the same six-dimensional action.

Certificate SHA-256 core `286584f12827aecd23522f51324d5188377d76a9ec013a6e84bdbeca3aba807f`.
