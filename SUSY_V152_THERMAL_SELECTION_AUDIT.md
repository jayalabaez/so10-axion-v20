# V152. Can the universe cool into the messenger vacuum?

**A cold start near the V150 minimum remains viable in a reduced model. Hot selection is unresolved.** For T up to 8.089e+07 GeV the projected minimum survives the specified range of thermal corrections. At higher temperatures the leading visible pressure correction removes the nearby minimum for a finite interval. The next gauge contributions reverse the pressure response in this expansion. This prevents a reliable hot exclusion or a reheating bound.

## Which fields were tested?

Start from the rigid model in [V151](SUSY_V151_MESSENGER_ESCAPE_AUDIT.md), with the [V150 spectrum](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md). On the uncondensed ray define x=−Re X/√f, t=T/√f, p=b−κx and U=F/f² where F is the free energy density. Here √f=1.011084e+09 GeV, b=505.56, κ=0.2, h=0.6 and m=2. The cold rigid barrier is at x=173.0209. The messenger mass vanishes at x=2527.7983.

Hold the geometry, wall, flux and ultraviolet couplings fixed. Use the V151 zero-temperature potential Z(x,p) without refitting. Treat the visible plasma as the relativistic MSSM in its gauge-symmetric phase. The broken-phase V150 Higgs mass matrix is not a finite-temperature spectrum. The following additions depend on the background X.

- For the O’Raifeartaigh singlets A,B take the eigenvalues of the two real mass matrices with diagonal entries m²+h²x²±h and m² and off-diagonal magnitude mhx. Drop ±h for the two Weyl masses. The optional screening test adds h²t²/4 to the first scalar entry, a high-temperature sensitivity check only.
- For each real degree use the signed [thermal free energy](https://arxiv.org/abs/hep-ph/9901312) t⁴ J(s), s=mass²/T². Integrate y² log(1−exp(−√(y²+s)))/(2π²) for bosons and −y² log(1+exp(−√(y²+s)))/(2π²) for fermions. The implementation uses a small-s expansion through s¹³ and a Bessel sum elsewhere. Tests integrate the original functions and their mass derivatives.
- The seven charged singlet pairs, five weak adjoints and two active color adjoints give 45 complex components. Use the leading degenerate messenger gas 90 t⁴[J_B(p²/t²)+J_F(p²/t²)]. In the main search 0≤x≤200, p/t exceeds 490 throughout 0.55≤t≤0.95. The small split has negligible effect there. The third color adjoint is independent of X. No determinant with a tachyonic mass is used.

At asymptotically high temperature the ideal gas contributes t²(h²x²+45p²)/8 up to constants. Its minimum tends to x=2106.499, far beyond the cold barrier. That limit would cross a hidden Yang–Mills scale of 2.443e+11 GeV. It checks the multiplicities but cannot specify an initial condition for this compactification.

## Visible pressure from heavy messengers

Even when real messengers are absent, their threshold changes the coupling of the light plasma. In gauge order U(1), SU(2), SU(3), use S_i=8π²/g_i² and evolve the V150 10 TeV values at one loop with b_i=(6.6,1,−3). For fixed ultraviolet couplings, ∂S_i(T)/∂ln p=−n_i where n=(8.4,10,6). The inactive color adjoint contributes no derivative. Expand locally about the V150 mass and drop field-independent constants. The additional term is c t⁴ ln(p/b).

For adjoint dimensions d=(1,3,8), adjoint Casimirs C=(0,2,3) and matter indices R=(6.6,7,6), the order g² [supersymmetric gauge pressure](https://arxiv.org/pdf/hep-th/9510045#page=4) gives

    F₂/T⁴ = Σ d_i (C_i+3R_i) g_i² /64
    c₂ = Σ d_i (C_i+3R_i) n_i g_i⁴ /(512π²).

A positive c pulls X toward lighter messengers. Test the perturbative order by differentiating the gauge part of the ring free energy, with the [supersymmetric thermal masses](https://arxiv.org/pdf/hep-ph/9606438). For each MSSM chiral species j let d_j count complex components and C_ji denote its quadratic Casimirs, including 3Y²/5 for hypercharge.

    F₃/T⁴ = −[Σ d_i ((C_i+R_i) g_i²/2)^(3/2)
               + 2 Σ d_j (Σ C_ji g_i²/2)^(3/2)] /(12π)

At t=0.75, **c₂=0.111060**. Adding just the electric modes gives 0.014763. Including the gauge contribution to scalar screening gives **-0.042838**. These are successive truncations. The sign change shows that the leading result is sensitive to screening. The expansion omits Yukawa contributions, higher orders, finite matching, and other background dependence of the plasma. The negative value is insufficient evidence to infer a reversed cosmological trajectory.

![Free energy slope for three pressure approximations at t=0.75](SUSY_V152_THERMAL_SELECTION_AUDIT.svg)

At this temperature the ideal gas has a local minimum near x=61. The order g² pressure removes it. Including gauge rings gives 53.94 (min) in the same search interval. The plot shows the slope, so negative values drive x toward larger values in the absence of other forces.

## Where the local minimum disappears

Let U₀ contain the cold potential and the two gases. At fixed t the derivative of the added log is −ct⁴/(b/κ−x). Therefore U decreases throughout 0≤x≤200 if

    c > c_crit(t) = max [(b/κ−x) ∂U₀/∂x] / t⁴.

Refine the local peaks numerically, including the endpoints, and locate the two crossings with c₂. For fully populated singlets the leading-pressure model has **no stationary point in this interval between 6.522e+08 and 8.433e+08 GeV**. The low-temperature pair of extrema merges at x=72.04, the upper pair at x=0.6975. The table lists stationary points on this ray. Following a changing minimum requires a separate dynamics calculation.

| t | Ideal gas x | With c₂ x | c_crit | c₂ |
| ---: | --- | --- | ---: | ---: |
| 0.20 | 0.090596 (min), 172.09 (max) | 0.091142 (min), 171.13 (max) | 465 | 0.11636 |
| 0.33 | 0.46548 (min), 4.857 (max), 11.289 (min), 170.3 (max) | 0.48681 (min), 4.8136 (max), 11.378 (min), 163.44 (max) | 7.8386 | 0.11428 |
| 0.50 | 33.074 (min), 166.3 (max) | 34.338 (min), 134.4 (max) | 0.59153 | 0.11262 |
| 0.60 | 43.657 (min), 162.83 (max) | 49.894 (min), 102.84 (max) | 0.18291 | 0.11191 |
| 0.70 | 54.83 (min), 158.22 (max) | none | 0.061978 | 0.11132 |
| 0.75 | 60.861 (min), 155.34 (max) | none | 0.036244 | 0.11106 |
| 0.80 | 67.354 (min), 151.92 (max) | none | 0.02082 | 0.11082 |
| 0.85 | 0.04023 (min), 2.4559 (max), 74.522 (min), 147.77 (max) | 0.11568 (min), 2.4039 (max) | 1.2248 | 0.11059 |
| 1.00 | 0.0031714 (min), 8.0108 (max) | 0.014461 (min), 7.9718 (max) | 17.643 | 0.10998 |
| 5.00 | 8.1939e-06 (min), 135.81 (max) | 0.017316 (min), 83.603 (max) | 35.468 | 0.10442 |

Search for a missing minimum over 0.55≤t≤0.95. A singlet weight of zero removes the A,B thermal population while keeping its cold determinant. The screening column switches on the extra scalar mass described above.

| Scale multiplying c₂ | Singlet weight | Screening | Interval in t with downhill slope throughout |
| ---: | ---: | ---: | --- |
| 1.00 | 1 | 0 | 0.645087 to 0.834036 |
| 0.25 | 1 | 0 | 0.774457 to 0.832147 |
| 0.00 | 1 | 0 | none found |
| 1.00 | 0 | 0 | none found |
| 1.00 | 1 | 1 | 0.644351 to 0.835626 |

## Messenger instability and population

The heavy log is never applied at p=0. There, estimate the sign of the lightest messenger scalar mass at tree level plus leading thermal screening. Run the active messengers down to T by adding n_i ln(p_ref/t) to the reference S_i, with p_ref evaluated at the cold minimum. Use

    m_light²/f ≈ −κ + [C_i(r) g_i²/2 + κ²/4] t².

The fundamental hypercharge factor is 3/5 for |Y|=1, and the two adjoints have Casimirs 2 and 3. For comparison retain only the vector contribution C_i(r)g_i²/4 in the gauge term. These high-temperature estimates assume thermal superpartners for the full coefficient. See [thermal gauge mediation](https://arxiv.org/abs/1012.3157) for the competing messenger phase.

| Field | Sign change t | T (GeV) | Vector-only gauge term t |
| --- | ---: | ---: | ---: |
| Y=1 | 1.5428 | 1.5599e+09 | 2.0517 |
| weak adjoint | 0.7880 | 7.9673e+08 | 1.0902 |
| color adjoint | 0.5188 | 5.2458e+08 | 0.7266 |

On cooling, hypercharge would become unstable first at this endpoint. The later entries are independent mass tests on the same unsolved background. The calculation does not continue the uncondensed gas through that instability or locate a final charge-breaking phase.

Use H=√(π²g★/90) T²/M_Pl with reduced M_Pl=2.435e+18 GeV and fixed g★=240 as a [radiation-era estimate](https://pdg.lbl.gov/2024/reviews/rpp2024-rev-bbang-cosmology.pdf). This illustrative count neglects changes in the number of light species. At p=0 and t=5, the proxy α_Y² T/H is 1.459e+04. In the inner interval at t=0.75, p/t≥620.7 makes real equilibrium messengers exponentially rare.

For the light A,B fermion the magnitude of the derivative of its mass is y=h(1−hx/√(h²x²+4m²))/2. Use y⁴ T/(16π) as a dimensional scattering estimate. It tests one coupling and omits other channels and threshold effects.

| x at t=0.75 | Light mass/T | y | Scattering estimate/H |
| ---: | ---: | ---: | ---: |
| 1 | 2.2965 | 0.2555 | 53063 |
| 10 | 0.8074 | 0.050385 | 80.251 |
| 80 | 0.11092 | 0.0010363 | 1.436e-05 |
| 200 | 0.044432 | 0.00016653 | 9.5762e-09 |

### What if the singlets decouple?

Prescribe equilibrium up to t_d=0.80 and x_d, then conserve comoving occupations of either the light eigenstates or both sets. Assume constant entropy degrees and adiabatic eigenvectors. With s_i the current mass squared over T² and s_id its value at decoupling, the derivative of the energy at fixed occupations per degree is

    t² (∂m_i²/∂x) ∫ dy y² n_i(√(y²+s_id)) / [4π² √(y²+s_i)],

where m_i² is in units of f. This reproduces the equilibrium derivative at decoupling. At t=0.75 and leading pressure, look for zeros that change the derivative from negative to positive on x_d≤x≤200.

| x_d | Light states frozen, heavy in equilibrium | Both frozen | Smallest tested heavy width/H at decoupling |
| ---: | ---: | ---: | ---: |
| 10 | none | 18.717 | 6.383e+05 |
| 15 | none | 47.318 | 5.015e+05 |
| 20 | none | none | 4.009e+05 |

A conserved heavy population can oppose the tilt. Its persistence is suspect. The rigid vertex −h A ψ_X ψ_A permits decays to the massless goldstino and a lighter state. Rotate to mass eigenstates. For a real scalar and fermion the squared coupling is h² times their two A probabilities divided by two. For one helicity take the squared coupling times M(1−m_light²/M²)² divided by 16π for a scalar parent and 32π for an unpolarized fermion. The table gives the minimum of three vacuum partial widths over H, one for each heavy real scalar and one for the heavy fermion. They exceed H by many orders, though they may compete with faster field motion. Inverse decays, expansion, plasma corrections and energy deposited in daughter particles require kinetic equations.

## Is there enough time to leave the neighborhood?

For a homogeneous canonical X starting with 0≤x≤200 and nonnegative velocity, let u be cosmic time in units of 1/√f. The factor of two follows from the canonical field √2 Re X. Assume radiation cooling, constant entropy degrees, no noise and 0≤Γ_X≤γT.

    x'' + (3H+Γ_X) x'/√f = −U_x/2
    Δu = (0.70⁻²−0.80⁻²) / [2H(t=1)/√f]

On the fully populated c₂ branch, the smallest sampled −U_x in the rectangle 0.70≤t≤0.80 and 0≤x≤200 is 4.8378e-06. Two meshes agree within 0.1%. Assume a uniform acceleration floor a equal to 90% of half this value. With D=3H(0.80)/√f+0.80γ the comparison distance while still inside is at least a[Δu−(1−exp(−DΔu))/D]/D.

For γ=0.1, 1 and 10 the distances are 3055, 305.5, 30.55. The first two would force exit past the cold barrier under these assumptions. The last comparison is inconclusive. This calculation uses a numerical floor, a stipulated friction bound and one choice of pressure. It predicts neither a destination after exit nor a capture probability.

## A colder result insensitive to the pressure sign

Restrict to t≤0.08, |c|≤0.2 and a constant A,B gas weight between zero and one, without the optional screening term. This is a sufficient test for an initially cold basin. The coefficient bound is an assumption. At low temperatures the relativistic MSSM approximation eventually fails, so the inequality applies to the specified potential and any continuation satisfying its bounds.

1. At fixed r=|X|/√f the smallest p is on the negative real ray. The V151 messenger term has derivative with respect to ln p at least 45κ²/(16π²) in the ball, from its convergent mass-splitting series and positive winding slope. This dominates the worst negative c t⁴. The messenger gas only increases with p.
2. On 0≤r≤1 the A,B squared masses are at least 2.2 by the row bounds on their matrices. For y=√s the absolute first and second derivatives of J are bounded by y K₁(y)/(4π²(1−exp(−y))) and K₀(y)/(8π²(1−exp(−y))). These follow by bounding the Bessel sums by geometric series. For each trace use Tr M²″=0.72 and ‖(M²)′‖²_F≤3.4. Divided differences of J′ obey the same bound as J″. Counting four traces costs less than 4.65e-10 in curvature. Including the heavy gas and log leaves curvature above 0.0001104, with negative slope at zero and positive slope at one.
3. Use [V151 monotonicity](SUSY_V151_MESSENGER_ESCAPE_AUDIT.md) on 69 intervals spanning 1≤r≤200. Compare to the cold minimum evaluated at the same T. The cold excess exceeds 5.45e-05 f². The two chiral singlets can lower it by at most π²t⁴/12 in f² units. The messenger gas has p/t>5819. The log costs less than 6.76e-07. **The annulus stays above the inner minimum by more than 2e-05 f².** Numerical endpoint bounds use a small pad and do not enclose omitted operators.

### Thermal nucleation

Take a static canonical O(3) bounce in this projection, or an extension where the other fields cannot lower the inner bound. Assume every exterior point lies at most D f² below the thermal minimum. A lower center needs a canonical excursion of at least √(2f) × 199. The [three-dimensional action inequality](https://arxiv.org/pdf/1707.01099#page=3) gives

    S₃/T ≥ (4π/3)(√3/π)^(3/2) (√2 × 199)³ / (√D t).

To see the normalization, write J=∫ρ²‖Φ′‖² dρ and E=2∫‖Φ′‖² dρ/ρ for a radial bounce. Its energy loss E equals the potential drop at the center. Cauchy–Schwarz with weight ρ²+J/(Eρ) gives ‖ΔΦ‖²≤(π/√3) J^(2/3) E^(1/3). Dilation gives S₃=4πJ/3.

For **D=10 the conditional bound exceeds 1.51e+08**. For D=1000 it exceeds 1.51e+07. The exterior depth, the projection and the static bounce assumption matter. No all-field rate, prefactor, time-dependent bounce or gravity correction was computed.

## Decision

All eight gates remain open. The cold result protects an already occupied local minimum against this reduced thermal channel. It does not explain how the initial field was placed there. The hot result identifies a sensitive threshold in the plasma response. A useful next test is to determine the pressure derivative with the actual coupled gauge and Yukawa plasma, assess perturbative uncertainty against c_crit and evolve the singlet occupations with decays and inverse decays. Reheating, the spectator relic, hidden transitions, compact flux selection and radiative vacuum energy remain independent inputs or open problems.

Certificate SHA-256 core `02bdf3bb68478870a1645b4c52571c9a534fcc459eb538058fbcc4c8b206a67c`.
