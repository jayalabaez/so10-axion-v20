# V138. A hexagonal vacuum with a different singlet projection

V138 cancels the local anomaly polynomial at all three fixed points in a redesigned effective theory. It keeps the three projected families and one Higgs doublet pair of V134. The cost is a substantially larger wall sector and three new flat directions in the rigid vacuum. The original V137 exclusion still applies to its frozen boundary conditions. [V137 obstruction](SUSY_V137_HEXAGONAL_GEOMETRIC_NORMAL_ANOMALY_AUDIT.md) · [V134 wall action](SUSY_V134_UNTWISTED_GAUGE_HEXAGONAL_VACUUM_AUDIT.md)

## What changes at the fixed points

Keep the discrete R holonomy that preserves a supercharge on the flat torus. Hold its connection flat when varying the geometric normal connection. This changes the gauge coefficients by integers and leaves the V137 fractional obstruction in place. The decisive change is to switch two opposite-character pairs of existing singlet hypermultiplets of charge magnitudes 2 and 4. Pairing gives no new pure gauge anomaly. Their squared determinant charges add 5/3 to the coefficient of s h². Four neutral hypers, together with these four charged hypers, give eight nontrivial singlet characters.

Write s for the normal spin root, h for the determinant curvature at the site, ℓ for the integral Spinᶜ gauge class and λ for half the tangent Pontryagin class. Including the gravitino with its ghost subtraction, the tensorino, gauginos and hyperinos, the bulk fixed-point contribution at each site is

`s [−2ℓ − 173h² + (61/12)λ + (443/6)s²].`

The opposite-chirality tensor pair has the same geometric twist and cancels in this local polynomial. The calculation treats the curved normal as an anomaly probe. Supersymmetry is imposed in the flat vacuum. [Fixed-point anomalies](https://arxiv.org/abs/hep-th/0612212) · [Equivariant index and anomaly inflow](https://arxiv.org/abs/2608.23326)

## An explicit wall spectrum

The left-handed wall fermions contribute the exact negative of this polynomial. At each site add one external-neutral 11 of normal weight 1, three fields X₊, X₋, Z of fermion weights 1, −3, 1, and the singlets listed below. The determinant charge q is half the external charge. A pair has charges +q and −q and a common normal weight.

- One pair at q=1 has weight −9. Seven more pairs at q=1 have weight 3.
- Two pairs at q=4 have weight 5.
- Three neutral singlets have weights −1, 3 and 5.

The original Higgs wall also needs 48 dual components to cancel the normal anomalies of its orbit, breaking fields and drivers. The three family copies have zero fermion normal weight. On the two V137 spin CP³ probes and a trivial-gauge control, adding the new wall index changes the anomaly numbers from 82, −89 and 84 to zero in each case.

The product constraint Z(X₊X₋−v²) admits a flat solution with both X values nonzero. Powers of these fields permit invariant masses for all 34 spectator components at each site, the 48 dual components at the Higgs site, and the eight retuned bulk zero modes. The calculation assumes the displayed couplings are present and nonzero. The old Higgs bilinear retains rank nine. One complex X rescaling per site remains flat in the rigid analysis. The certificate lists the mass powers and the scope of the ordinary wall bordism check.

## Smooth and localized tensor checks

The new charged twist changes the smooth finite comparison. Scanning 81 tensor choices modulo three gives one solution to the coefficientwise divisibility test. In the V136 notation add 4ht+t² to each smooth source, where h here is the determinant before twisting and t the order-three compensator. On the nonliftable product probe the matter and corrected tensor each give 1/3 turn. The inherited correction alone gives 2/3 turn. [V136 Spinᶜ descent](SUSY_V136_SPINC_COMPENSATOR_DESCENT_AUDIT.md) · [Green–Schwarz quantization](https://arxiv.org/abs/1808.01334)

Applying that correction at the fixed points leaves t² in both magnetic sources on the marked torus. Add the localized class −t Eᵢ to both sources at each site, where Eᵢ is the integral class of the fixed section. This is a new torsion coupling. Its curvature is zero, and it restricts to zero off the sections. On the marked family t=N and E₀+E₁−2E₂=N, so the three terms sum to −t². Both integral sources then vanish, including on the unit-flux probe, with no additional signed sheets. [V133 section identity](SUSY_V133_SQUARE_REPAIR_AND_HEXAGONAL_VACUUM_AUDIT.md)

For a general marked section use spin root s₀−t and physical determinant h−2t. Self-intersection restricts the new localized class to −2t(s₀−t). Combining this with the tangent and gauge changes leaves only multiples of 3t in both sources. This cancels the extra differential charge from the marked twist for arbitrary underlying s₀ and h. The underlying smooth sources still obey their own Bianchi equations. [Normal Euler class and inflow](https://arxiv.org/abs/hep-th/9710206)

## A closed-cycle phase check

On closed spin eight-dimensional global quotients with the specified fixed components and bundle extensions, the invariant Dirac index is integral. The nonidentity contribution is the negative of an ordinary wall index on each closed fixed component. Subtracting those integers leaves an integer period for the bulk curvature term divided by three.

There is also a restricted seven-dimensional construction. Require separate spin normal lines, the specified central gauge isotropy and no extra independent finite bundle on the fixed components. The ordinary spin bordism group in degree five for Spinᶜ(11) × U(1) vanishes. Cap each fixed five-manifold with its underlying gauge and normal data. Replacing its tubular neighborhood by the normal circle bundle over that cap produces a free boundary. Transporting the smooth response from the free boundary using the bulk index integral divided by three gives a candidate phase. Equivariant APS and the integer wall periods give independence of the choice of caps on this domain. The certificate records the assumptions and the comparison argument. [Equivariant APS](https://academic.oup.com/imrn/article/2023/4/3138/6454154) · [Spin bordism and global anomalies](https://arxiv.org/abs/1910.11277)

The cover can be taken to be the principal order-three bundle of t itself. The primitive character acts freely on its three sheets over the local uniformizing chart. This includes the V134 horizontal and vertical twists when the action uses their sum. Cubing the candidate phase recovers the ordinary smooth response on this cover. An additional independent finite label would require a separate check.

## Decision

**Keep V138 as a conditional effective-theory candidate. G1–G8 remain open.** A local tensor action must reproduce the candidate closed-cycle phase, including torsion, and extend to the required finite holonomies. Stabilizing the three new directions, solving the compact equations with gravity, and determining the massive spectrum also remain open.

Certificate SHA-256 core `f0e03cdbc5265d65635ff96572fa49185d63197fe4082efd53df63cdb361a7f2`.
