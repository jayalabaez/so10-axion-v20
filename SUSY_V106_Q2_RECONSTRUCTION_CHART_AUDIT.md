# SUSY V106: Q2 reconstruction charts

Status: V106_Q2_ELL4_LINEAR__ZERO_SLOPE_AND_CHART4_CONFINED_NOT_EXCLUDED__ALL_GATES_OPEN

Core SHA256: 86725919141794239e1d8bf96bda76897ecb25a09baba325dee1668644b530dc

All G1-G8 remain OPEN. This checkpoint uses the corrected V105 ell/mu atlas. It does not solve Q2, exclude Q2, construct a physical target, or complete the theory.

## ell_4 is genuinely linear on all of Q2

Write ell_4 = a4 h + b4. Exact division gives a4 = 4353564672 t^9 M^2. On Q2 both t and M are nonzero, so a4 never vanishes. The locus a4=0 is therefore empty on Q2, and ell_4 is a genuine linear polynomial in h at every Q2 point. This is an identity of sparse polynomials, not a specialization.

## Zero-slope chart: unique h, then a proper (t,p) subvariety

The sixth V105 chart requires all five ell_i and all five mu_i to vanish. Then ell_4=0 determines a unique h=-b4/a4. Vanishing of ell_3 and mu_4 becomes two h-free polynomial conditions, the resultants Res_h(ell_4,ell_3) and Res_h(ell_4,mu_4). After clearing already-nonzero t and M powers they have universal p-degrees 7 and 12. Their explicitly assembled 19-by-19 Sylvester determinants are 1,80,6,52 modulo 101 at t=2,3,5,7 with those degrees attained.

Thus that determinant is a nonzero polynomial in t. Distinct values show it is not a constant. A nonconstant polynomial does not exclude its own roots, so the zero-slope chart is confined to a proper subvariety of the (t,p) plane and is not excluded. The remaining conditions ell_2=ell_1=ell_0=0 and mu_3 through mu_0=0 are not imposed here.

## Regular chart 4: four nonzero projection polynomials

On ell_4 nonzero, q=-mu_4/ell_4 and the five equations R4=C43=C42=C41=C40=0 are necessary and sufficient. The M-cleared cores retain h-degrees 4,3,4,4,4. Each h-resultant with R4 is a nonzero specialized determinant at the V105 witnesses, recovering 81,14,16 for C43 and giving 25,24,3; 56,89,74; 9,49,48 for C42, C41, C40. Chart 4 therefore lies in the common zeros of four nonzero polynomials in (t,p). That common zero is not proved empty. Regular charts 3,2,1,0 and Q1 are untouched.

## Unchanged physics and next obligation

Original rank bounds 0..11, torsion order 1, both height-37/148 target systems, and the normal-covariance/anomaly obstructions retain their previous scope. No original nonzero section, vacuum, inflow or complete microscopic parent is constructed.

F107_REMAINING_Q2_CHARTS_ZERO_SLOPE_TAILS_Q1_AND_COVARIANT_ACTION_REPAIR

Impose the remaining zero-slope conditions ell_2=ell_1=ell_0=0 and mu_3=...=mu_0=0 on the confined (t,p) locus, or compute a fixed-degree resultant chain for the four chart-4 projection polynomials, or open regular charts 3,2,1,0 or Q1 by the same method. Retain t=0 and M=0 as already-excluded Q2 boundaries; a nonconstant t-resultant does not exclude its own roots. No isolated modular no-point search or equation count certifies emptiness.

The full physics obligation remains unchanged: construct actual globally normal-covariant tensors or a lifted diagonal structure, then a same-action QK/F/D vacuum, full Gammahat anomaly/inflow and Higgs-zero matching. Solve the height37/148 global tails with primitivity and complete the soft spectrum, unification and cosmology. A formal tensor line or inverse eta character is not a constructed physical repair.

## Primary sources

- [Chapter4 gives the Sylvester resultant. V106 uses an explicit 19x19 determinant in p for two h-free zero-slope cores of fixed degrees 7 and 12, and explicit h-resultants for the four chart-4 cross-conditions, not a modular affine no-point search.](https://math.berkeley.edu/~bernd/cbms.pdf)
- [The V105 ring conversion and sparse monomial ordering are reused unchanged. V106 only extracts h-coefficients and clears already-nonzero t,M powers.](https://docs.sympy.org/latest/modules/polys/internals.html)
- [The inherited elliptic-surface height and globally integral degree framework is retained. This step confines two Q2 reconstruction charts and does not change rank, height targets, or physical gates.](https://arxiv.org/pdf/0907.0298)
