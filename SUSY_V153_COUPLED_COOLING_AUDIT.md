# V153. Cooling a populated supersymmetry-breaking sector

**The screened example returns close to the desired vacuum but leaves too many stable singlets under the specified late history.** The leading pressure calculation instead drives the field out of the tested region. Coupling the running to the top, bottom and tau Yukawas does not resolve the discrepancy. The theory still needs a mechanism for the fate of the singlets even if the pressure favors capture.

## What changed since V152?

Use the [V152 thermal model](SUSY_V152_THERMAL_SELECTION_AUDIT.md) with t=T/√f, x=−Re X/√f, p=b−κx and energies in f² units. Here √f=1.01108e+09 GeV. Keep the V151 cold potential, the frozen wall, the same compact volume and the [V150 active messenger assignments](SUSY_V150_VISIBLE_AND_HIDDEN_STABILITY_AUDIT.md). No flux or mass is refitted.

1. Evolve the gauge and Yukawa response to a displacement of the messenger mass at fixed ultraviolet inputs.
2. Couple the homogeneous X equation to six populations with decays, inverse decays and a set of pair reactions.
3. Follow a common starting point down to T=8.0887e+07 GeV or the first exit from 0.002≤x≤200. Check the remaining number of particles separately from the field position.

## Plasma pressure with third-family Yukawas

At the reference messenger mass 5.11145e+11 GeV start from the V150 values of z=(8π²/g_i²,y_t,y_b,y_τ). Run the same two-loop gauge and one-loop Yukawa equations below this threshold. The derivative D=∂z/∂ln p solves D′=(∂β/∂z)D. At the moving threshold its initial value is the difference of the beta functions just above and below the active multiplets. The color spectator remains fixed. The first three entries are −n−ΔB g²/(16π²) with n=(8.4,10,6) and ΔB=diag(20.16,120,108). The last three vanish there. They become nonzero below the threshold.

Write c=∂(F/T⁴)/∂ln p. Use the local term c t⁴ ln(p/b) with c evaluated at the reference point. For the relativistic visible plasma retain the two-loop interaction free energy and separately the electric and scalar ring terms. The expressions follow [Kawasaki, Takahashi and Takesako, Eqs. 23, 26 and Appendix](https://arxiv.org/pdf/1211.4921) and the [supersymmetric screening masses](https://arxiv.org/pdf/hep-ph/9606438). The dependence on X here comes from the messenger threshold.

    F₂/T⁴ = Σ d_i(C_i+3R_i) g_i²/64 + 3(6y_t²+6y_b²+2y_τ²)/64
    F₃/T⁴ = −Σ d_i E_i^(3/2)/(12π) − Σ d_j S_j^(3/2)/(6π)
    E_i = (C_i+R_i)g_i²/2
    S_j = Σ C_ji g_i²/2 + Σ N_jk y_k²/4

The adjoint dimensions d_i, Casimirs C_i and matter indices R_i use V152 conventions. Each d_j counts complex scalars. N_jk counts Yukawa contractions per component. For example Q₃ has (1,1,0), U₃ has (2,0,0) and H_d has (0,3,1). The thermal pressure has the opposite sign to F. In the tables, **hard** uses F₂ and **screened** uses F₂+F₃.

At t=0.75 the running gives (y_t,y_b,y_τ)=(0.67571, 0.10728, 0.09612). The rows give contributions to c at renormalization scale μ.

| μ/T | Gauge | Yukawa | Hard | Electric | Scalar | Screened |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.5 | 0.121433 | 0.002681 | 0.124115 | -0.106901 | -0.068947 | -0.051733 |
| 1 | 0.118661 | 0.002381 | 0.121042 | -0.103495 | -0.066687 | -0.049140 |
| 2 | 0.116047 | 0.002090 | 0.118137 | -0.100301 | -0.064561 | -0.046725 |
| 6.283 | 0.112051 | 0.001631 | 0.113682 | -0.095452 | -0.061317 | -0.043087 |

As a check, rerun the equations with a finite threshold shift from the cold minimum to x=200. The two secant slopes at μ=T are 0.120501 and -0.048745. The leading slope exceeds the [V152 threshold](SUSY_V152_THERMAL_SELECTION_AUDIT.md) 0.036244 for a downhill equilibrium potential. The screened slope lies below it. The corresponding sampled threshold in the classical gas approximation used below is 0.047967. Both comparisons agree on the ordering.

Scale variation is smaller than the change between perturbative orders. The pressure sign remains uncontrolled. Finite matching, higher thermal loops, corrections to kinetic terms, field dependence of other thresholds and the MSSM–hidden energy transfer are omitted.

## The kinetic calculation

Use the [V145 superpotential](SUSY_V145_RADIATIVE_WALL_AND_BREAKING_AUDIT.md) fX+hXA²/2+mAB, with h=0.6 and m/√f=2. All singlet masses below are in √f units. In each real scalar block use diagonal entries m²+h²x²±h and m², with off-diagonal −mhx. Drop ±h for the two fermions. Track the four real scalars and two Weyl fermions separately, assuming adiabatic mass eigenstates, Maxwell–Boltzmann momentum shapes at T and independent number densities. This replaces V152's prescribed occupations. X quanta and the rigid massless goldstino are assumed to be equilibrated reservoirs.

Let u be physical time in units of 1/√f, ℋ=H/√f, N=ln(T_start/T), q_i=n_i/T³ and z_i=M_i/t. For fixed g★=240, dN/du=ℋ and q_i^eq=d_i z_i² K₂(z_i)/(2π²). The Lorentz factor averaged over the classical distribution is L_i=K₁(z_i)/K₂(z_i). See the [decay and inverse decay relation](https://arxiv.org/pdf/2507.10664#page=39). The field equation is

    d²x/du² + (3ℋ+γt) dx/du =
        −[Z′(x) − c t⁴/(b/κ−x) + t³ Σ q_i L_i ∂M_i/∂x] / 2.

Z is the zero-temperature V151 potential along the ray. The one-half follows from the canonical √2 Re X. The last term differentiates each particle energy at fixed momentum. Its equilibrium limit agrees with the derivative of −t⁴ Σ q_i^eq. There is no second equilibrium singlet potential added to this force. Real messenger populations are exponentially suppressed throughout this chart. The extra damping γT is a sensitivity parameter.

**Conversions.** For every scalar–fermion pair take the heavier member i to decay to the lighter j plus a goldstino. With A probabilities P_i, the real-scalar coupling squared is h²P_iP_j/2. The two-helicity width in √f units is that coupling squared times M_i(1−M_j²/M_i²)²/(8π d_i), with d_i=1 or 2. Subtract the following current from dq_i/du and add it to dq_j/du.

    Γ_ij L_i [q_i − (q_i^eq/q_j^eq) q_j]

It vanishes at common fugacity. **Even instantaneous conversions cannot by themselves reduce Σ q_i.**

**Pairs.** For each of the four real scalar eigenstates include identical initial pairs into RR and II, where X=−x+(R+iI)/√2. The tree final particles are massless. The net source for dq_i/du is −t A_i(q_i²−(q_i^eq)²), A_i=T²⟨σv⟩. The identical incoming pair factor cancels against the loss of two particles. Use the [relativistic Maxwell–Boltzmann average](https://arxiv.org/pdf/1810.01428#page=33). With w=√s/T, β=√(1−4z_i²/w²) and the angular mean over the scattering angle,

    A_i = ∫[2z_i,∞] dw w² β K₁(w) Σ_final ⟨|𝓜|²⟩ / [128π z_i⁴ K₂(z_i)²].

Each final pair is identical. In units of √f the contact amplitude is h²P_i. Add both exchange terms g_ij²[(t_M−M_j²)⁻¹+(u_M−M_j²)⁻¹] for each internal state. The Mandelstam invariants t_M,u_M are in f units. The R vertex is −∂M²/∂x divided by √2 within each block. The I vertex between opposite blocks is the antisymmetric matrix with off-diagonal magnitude mh/√2. Rotate both to the mass basis. Independent checks recover the constant-amplitude answer and compare two integration orders.

### Why the light scalar rate falls quickly

For x large the light state has A amplitude m/(hx) at leading order. The contact amplitude is m²/x². The heavy exchange coupling has magnitude mh/√2 to leading order and its mass squared approaches h²x². The two propagators together give −m²/x² at fixed momenta. The leading terms cancel. In this channel the remaining amplitude scales as x⁻⁴ and the thermally averaged rate coefficient falls approximately as x⁻⁸ at fixed t.

| x at t=0.75 | Light scalar block | T²⟨σv⟩ | Fraction of contact-only result | n_eq⟨σv⟩/H |
| ---: | ---: | ---: | ---: | ---: |
| 10 | + | 4.755e-08 | 0.03653 | 2.573 |
| 10 | - | 3.997e-08 | 0.02573 | 2.241 |
| 50 | + | 9.118e-13 | 0.0001576 | 5.731e-05 |
| 50 | - | 5.773e-13 | 9.791e-05 | 3.637e-05 |
| 200 | + | 1.693e-17 | 6.868e-07 | 1.073e-09 |
| 200 | - | 1.029e-17 | 4.166e-07 | 6.522e-10 |

This cancellation applies to the displayed pairs. Mixed pairs, fermion annihilation, other scattering, thermal widths, Bose enhancement, Pauli blocking, possible coherence near degeneracy and energy feedback into the baths remain outside the calculation. The assumption of kinetic equilibrium itself can fail at large x.

## Does the field return?

Start at t=0.85, x=0.1, zero velocity, thermal singlet densities and γ=1. Integrate with the implicit Radau method. The independent BDF comparison tests the two central trajectories. The maximum x is the largest solver sample. The chart ends at x=200, beyond the cold saddle near x=173. An exit leaves the subsequent destination undetermined.

| Pressure | Treatment | Max x | Stop t | Stop x | Σ q | Status |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| hard | pairs | 200 | 0.814672 | 200 | 0.32774 | exit at 200 |
| hard | decays | 200 | 0.814963 | 200 | 0.33673 | exit at 200 |
| hard | equilibrium | 200 | 0.817067 | 200 | 0.40512 | exit at 200 |
| screened | pairs | 46.2 | 0.08 | 0.089719 | 0.0020203 | inside |
| screened | decays | 47.39 | 0.08 | 0.34255 | 0.33673 | inside |
| screened | equilibrium | 52.54 | 0.08 | 0.089184 | 1.5368e-09 | inside |

The pairs calculation includes conversions and the specified pair reactions. The decays control uses conversions alone. The equilibrium control resets every abundance to its instantaneous thermal value.

**The hard trajectory exits at T=8.237e+08 GeV.** The screened trajectory moves out to x≈46.2 and ends at **x=0.0897187**, close to the cold stationary point x=0.0891906. These two continuations start from the same conditions. The latter has a large population excess relative to chemical equilibrium by the time it reaches the cold neighborhood.

| t | x, screened pairs | Σ q | Σ q in equilibrium at this x |
| ---: | ---: | ---: | ---: |
| 0.84 | 0.0131396 | 0.33206 | 0.33119 |
| 0.83 | 0.0434787 | 0.32649 | 0.32558 |
| 0.82 | 28.2186 | 0.32139 | 0.39746 |
| 0.80 | 45.6412 | 0.32139 | 0.40201 |
| 0.79 | 45.2071 | 0.32139 | 0.40187 |
| 0.75 | 43.3186 | 0.32139 | 0.40118 |
| 0.70 | 40.6385 | 0.32139 | 0.39997 |
| 0.65 | 37.6514 | 0.32139 | 0.39818 |
| 0.60 | 34.4164 | 0.3214 | 0.39546 |
| 0.55 | 30.9895 | 0.3214 | 0.39119 |
| 0.40 | 19.8502 | 0.32154 | 0.35088 |
| 0.25 | 5.62784 | 0.2588 | 0.069747 |
| 0.15 | 0.0962517 | 0.0072449 | 5.1997e-05 |
| 0.10 | 0.0903938 | 0.0028446 | 1.3844e-07 |
| 0.08 | 0.0897187 | 0.0020203 | 1.5375e-09 |

### How much do the starting conditions matter?

The fraction multiplies all six initial classical equilibrium densities. For the runs starting at t=0.80, x=10, use the displaced initial condition suggested by the V152 decoupling test. Some controls stop at t=0.55. The last two rows artificially multiply the four pair rates to test sensitivity to missing number-changing processes.

| Pressure | Start t | Start x | Fraction | γ | Pair multiplier | Max x | Stop t | Stop x | Σ q | Status |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| hard | 0.85 | 0.1 | 1.0 | 0.1 | 1 | 200 | 0.828531 | 200 | 0.32777 | exit at 200 |
| hard | 0.85 | 0.1 | 1.0 | 10.0 | 1 | 200 | 0.661891 | 200 | 0.32748 | exit at 200 |
| hard | 0.85 | 0.1 | 0.25 | 1.0 | 1 | 200 | 0.814669 | 200 | 0.32767 | exit at 200 |
| hard | 0.8 | 10.0 | 1.0 | 1.0 | 1 | 200 | 0.784591 | 200 | 0.3595 | exit at 200 |
| hard | 0.8 | 10.0 | 0.25 | 1.0 | 1 | 28.72 | 0.08 | 0.089672 | 0.0017582 | inside |
| screened | 0.85 | 0.1 | 1.0 | 0.1 | 1 | 46.38 | 0.08 | 0.089719 | 0.0020203 | inside |
| screened | 0.85 | 0.1 | 1.0 | 10.0 | 1 | 45.09 | 0.08 | 0.089719 | 0.0020201 | inside |
| screened | 0.85 | 0.1 | 0.25 | 1.0 | 1 | 46.2 | 0.08 | 0.089719 | 0.0020203 | inside |
| screened | 0.8 | 10.0 | 1.0 | 1.0 | 1 | 48.3 | 0.55 | 33.235 | 0.35951 | inside |
| screened | 0.8 | 10.0 | 0.25 | 1.0 | 1 | 22.1 | 0.08 | 0.089649 | 0.0017574 | inside |
| hard | 0.8 | 10.0 | 0.4 | 1.0 | 1 | 53.3 | 0.55 | 19.341 | 0.14441 | inside |
| hard | 0.8 | 10.0 | 0.41 | 1.0 | 1 | 200 | 0.756803 | 200 | 0.1474 | exit at 200 |
| hard | 0.8 | 10.0 | 0.25 | 1.0 | 1000 | 31.87 | 0.55 | 26.369 | 0.2256 | inside |
| hard | 0.8 | 10.0 | 0.25 | 1.0 | 100000 | 200 | 0.780441 | 200 | 0.23368 | exit at 200 |

At the displaced starting point a quarter population allows a return for both pressure choices. Starting earlier near x=0.1 with the same fraction still gives an exit on the hard branch. There the reactions can replenish the population before the field moves far. The displaced hard runs with fractions 0.40 and 0.41 also have different outcomes. These examples cannot fix a universal critical abundance or a temperature for reheating.

## The stable singlet constraint

The written superpotential and canonical kinetic terms are invariant under (A,B)→(−A,−B), all other fields even. In this truncation the lightest odd state is stable. The symmetry is accidental until the microscopic action is specified. Its cold tree mass is M=1.86003e+09 GeV. A heavier odd state decaying into a lighter one preserves one odd particle. This allows a separate abundance test even when X returns.

At t=0.08 the screened pairs run has Y=n_odd/s=1.9191e-05 with s=2π²g★T³/45. The [observed dark matter energy per entropy](https://arxiv.org/pdf/1806.07396#page=83) is approximately 0.44 eV. Allowing the whole budget to these singlets requires Y≤2.366e-19. Simply conserving the population from this point would exceed that budget by a factor of 8.112e+13.

**Can further annihilation fix this?** Test a specific late history inspired by [partial-wave unitarity](https://doi.org/10.1103/PhysRevLett.64.615). Assume a fixed cold mass, no entropy injection or odd-particle decay, radiation expansion, fixed g★ and kinetic equilibrium. For z=M/T≥z₀=22.9954, impose the deliberately generous effective s-wave envelope ⟨σv⟩≤16√(πz)/M² on the total population. It corresponds to averaging 16π/(M²v_rel) with a nonrelativistic relative Maxwell distribution. This is a stated cap for this test, with extra normalization allowance. It does not bound arbitrary long-range forces, additional partial waves or a different velocity distribution.

Drop inverse production to maximize depletion. Integration of d(1/Y)/dz≤s⟨σv⟩/(Hz) gives

    1/Y_final ≤ 1/Y₀ + [(2π²g★/45)/√(π²g★/90)] (M_Pl/M) 32√(π/z₀).

The assumed history leaves **Y_final ≥ 3.14e-12**, at least **1.33e+07 times** the entire dark matter budget. A separate quadrature checks the integral. Holding g★ fixed to late times is a comparison model. The inequality is conditional on the rate and expansion assumptions. Earlier production, the actual late distribution, additional reactions and the survival of the parity in the compact theory are still undetermined.

## Decision

**Reject the populated, stable-odd-particle history with the stated late cap.** The compact theory has not been excluded. The cold return is a field trajectory in a reduced kinetic model. It does not transfer the V152 equilibrium tunneling bound to a nonthermal population or prove a lifetime. Neither pressure truncation determines the true hot history. All eight gates remain open.

The most direct next test is to identify the lowest allowed interaction odd in A or B using the actual wall and discrete charges. If a decay is allowed, compute its width and induced tadpoles and repeat the cold stability test. If the parity is exact, a viable alternative would need a quantitative production or dilution history, including the independent colored spectator relic.

Certificate SHA-256 core `6fecfb889578374db6e3cf7e48e848670ca61bdd8f41e772b77a682347427705`.
