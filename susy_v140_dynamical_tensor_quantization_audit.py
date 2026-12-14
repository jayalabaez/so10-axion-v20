"""Quantize the free dynamical U pair with V139 quotient-integral fluxes."""

import argparse
import json
from pathlib import Path

import susy_v139_branched_tensor_response_audit as previous
import v140_tensor_flux as flux
import v140_tensor_spectrum as spectrum


ROOT = Path(__file__).resolve().parent
STEM = "SUSY_V140_DYNAMICAL_TENSOR_QUANTIZATION_AUDIT"
OUT_JSON = ROOT / (STEM + ".json")
OUT_MD = ROOT / (STEM + ".md")
PARENT_CORE = "77b968bab1466a921c8b6ae3aba5f7ec2fe8f84e15485cf76c70ec9c586060c0"
CONE_CORE = "4a581af0dd4cfc6fd3f66ef1e3ea2801b9770c67822d984a02deb602865c0322"
common = previous.common


def build_report():
    parent = common.load_bound(previous.OUT_JSON,PARENT_CORE)
    cone = common.load_bound(ROOT/"SUSY_V91_SPINC_QUANTIZATION_TENSOR_CONE_FINITE_TORSION_AUDIT.json",CONE_CORE)
    for name,digest in parent["artifact_hashes"].items():
        if common.file_sha(ROOT/name) != digest:
            raise ValueError("V139 artifact changed: "+name)
    if previous.render_markdown(parent) != previous.OUT_MD.read_text(encoding="utf-8"):
        raise ValueError("V139 document changed")
    status = parent["terminal_decision"]
    if (status["unrestricted_divided_cup_passes"]
            or not status["local_even_U_background_response_for_coarse_integral_fields"]
            or cone["quantized_scout"]["H_V_T"] != [300,56,1]):
        raise ValueError("the tensor content or admissible periods changed")
    paths = [Path(module.__file__) for module in (flux,spectrum)] + [Path(__file__)]
    paths += [ROOT/("test_"+path.name) for path in paths]
    report = {
        "version":"V140","schema":"susy_v140_dynamical_tensor_quantization_v1",
        "parent_core_sha256":PARENT_CORE,"tensor_cone_core_sha256":CONE_CORE,
        "polarization":spectrum.tensor_polarization(cone["tensor_cone"]),
        "oscillators":spectrum.oscillator_certificate(),
        "harmonic_measure":flux.measure_certificate(),
        "compact_scalars":flux.compact_scalar_certificate(parent["branched_descent"]["coarse_sources"]),
        "thermal_trace":flux.thermal_certificate(),
        "nonlocal_vacuum_energy":spectrum.casimir_certificate(),
        "gaussian_sources":flux.gaussian_source_certificate(),
        "source_line":flux.response_certificate(),
        "torsion_gauss":flux.gauss_certificate(parent["coarse_kernel_control"]),
        "finite_flux_algebra":flux.torsion_heisenberg(),
        "terminal_decision":{
            "free_tensor_pair_quantized_on_marked_product":True,
            "ordinary_nonzero_mode_and_compact_measure_match":True,
            "inverse_background_line_checked_on_harmonic_loops":True,
            "physical_string_and_tensor_quantum_theory_complete":False,
            "orbifold_interacting_regulator_and_gravity_complete":False,
            "rigid_flat_directions":status["rigid_flat_directions"],
            "closed_gates":[],
        },
        "gate_ledger":parent["gate_ledger"],
        "artifact_hashes":{p.name:common.file_sha(p) for p in paths},
    }
    report["core_sha256"] = common.canonical_sha(report)
    return report


def render_markdown(report):
    trace = report["thermal_trace"]
    vacuum = report["nonlocal_vacuum_energy"]
    return f"""# V140. Quantizing the free tensor pair on the hexagonal quotient

The self-dual and anti-self-dual tensor fields admit a joint Gaussian quantization with the V139 flux rule. The construction gives a positive Hamiltonian, the compact flux Hilbert space, the projected oscillator spectrum and the measure for the free pair. It assumes a fixed product metric, a constant tensor modulus, quotient-integral periods and the invariant smooth-cover Laplacian. Localized tensor kinetic terms and interactions with dynamical strings would change this problem. [V139 flux prescription](SUSY_V139_BRANCHED_TENSOR_RESPONSE_AUDIT.md)

## One integral polarization

The charge lattice U has two primitive null generators with pairing one. On the V91 cone take j=(−t,−1/(2t)) with t>1 and define K=1/(2t²). The metric is diag(K,1/K). Lorentzian twisted self-duality gives H₂=K ⋆H₁. The two chiral combinations are √K H₁ ± H₂/√K. The electric polarization uses one compact two-form B with period one and H₁=dB locally at zero source. The quantized lattice belongs to the original U basis. [V91 cone](SUSY_V91_SPINC_QUANTIZATION_TENSOR_CONE_FINITE_TORSION_AUDIT.md) · [Six-dimensional tensor conventions, §2.1.3](https://arxiv.org/abs/1711.04777)

In temporal gauge H₁=dt∧E+M. The momentum in units of 2π is D=K ⋆₅E, and Gauss requires d₅D=0. The Hamiltonian is π(K‖M‖²+‖D‖²/K). It is positive throughout the stated cone. On a spatial three-torus times the hexagonal quotient, the underlying space is T³ × S². Its four magnetic fluxes m and four electric momenta n are integral. The Hilbert space is a direct sum over m of square-integrable functions on four holonomy circles, tensored with the transverse oscillator Fock space. Fourier transformation on the circles gives n. [Flux quantization and Heisenberg groups](https://arxiv.org/abs/hep-th/0605200)

## Oscillators and gauge measure

For cover side L, the quotient area is A=√3 L²/6. The rotation leaves **two massless four-dimensional modes** in this sector, one from the four-dimensional two-form and one from the internal surface integral. The mixed vector components have no constant mode. Each nonzero orbit of three internal momenta supplies six polarizations with

`mass² = 16π² (m² + mn + n²) / (3L²).`

The first shell contains two opposite orbits, giving 12 oscillator polarizations. Covariant gauge fixing gives the determinant powers −1/2, +1, −3/2 for two-forms, one-forms and scalars. This counts two propagating modes in the zero internal sector and six in a nonzero orbit, matching transverse quantization. The scalar factor accounts for the gauge redundancy of the one-form gauge parameter. [Gauge determinants and torsion measures, §2](https://arxiv.org/abs/1611.05920)

Write V=l₁l₂l₃ for the external spatial volume. In the unit-period basis the spatial two-form Gram matrix G₂ has entries A lᵢ²/V and V/A. Its Poincaré dual has G₃=G₂⁻¹. Each flux state has energy π(K mᵀG₃m + nᵀG₃n/K). On a Euclidean circle of length β the gauge volume and the pure temporal determinant give the prefactor (K/β)²√det G₂. Poisson summation of the Euclidean winding sectors produces precisely this normalization in the inverse transformation. The arbitrary measure scale cancels.

## Reproducible thermal test

For β=L=l₁=l₂=l₃=1 and t=√2, the canonical and winding computations both give log Z_flux = **{trace['log_flux_canonical']}**. The normal-ordered oscillator contribution is {trace['log_oscillators']}. Together these give **Z = {trace['partition']}**. The estimated upper bound on omitted terms in log Z is {trace['log_truncation_bound']} before display rounding. This is a dimensionless finite-volume test of the measure.

On noncompact flat four-space, subtracting the zero winding gives the tensor pair's nonlocal one-loop energy per external spatial volume

`V_tensor(L) = −8 ζ(3) / (27 L⁴) ≈ {vacuum['L4_times_energy']} / L⁴.`

The heat trace equals two scalar cover towers. A direct sum over the hexagonal winding lattice checks the analytic value. This single contribution is monotonic in L. Other supermultiplet fields, counterterms and gravity are required to evaluate the total potential.

## Two periodic four-dimensional fields

The integral of B over the internal sphere gives a period-one field φ₁. Dualizing the remaining four-dimensional two-form gives a second period-one field φ₂. With angles θᵢ=2πφᵢ and kinetic terms normalized as ½ fᵢ²‖dθᵢ‖², their scales are

`f₁² = K/(2πA),    f₂² = 1/(2πK A).`

The two fields couple to Z₂ and Z₁, respectively. On external spin four-manifold probes, the integral charges for ℓ, h²/2 and λ/24 are (−1,2), (−38,−116) and (24,24). The common shifts preserving these couplings form an order-24 group generated by (2,1)/24 in period-one coordinates. This arithmetic concerns the bulk probe terms only. Establishing a physical axion potential or an exact symmetry would require the defects and other interactions.

## Coupling to the V139 sources

For topologically trivial differential sources choose three-form representatives C₁,C₂. In the inverse-line convention the Euclidean exponent is −πK‖F+C₁‖² − 2πi∫F∧C₂, with F the normalized integral curvature. The Gaussian integral over exact fluctuations can be performed at nonzero source curvature. The certificate gives the resulting Hodge decomposition and polarization exchange formula.

For a unit harmonic intersection pair (u,v) the flux sum transforms by exp(2πiv) under u→u+1. The compatible connection gives loop holonomies exp(−2πiv) and exp(2πiu). These invert the V139 cup on the two generating loops. The numerical check uses u=1/5 and v=1/3. A complete treatment of nontrivial defect amplitudes still needs the electric worldsheet coupling. [Green–Schwarz anomaly lines](https://arxiv.org/abs/1808.01334)

On the V139 spatial lens control the two sources are j times an order-three class. A compensating current of class w with charge (2,−1) leaves magnetic and electric residues j+2w and j−w. Summing over the three temporal torsion sectors gives zero unless the electric residue vanishes. The magnetic source also has to admit a trivialization. Only **(j,w)=(0,0),(1,1),(2,2)** satisfy both conditions. In particular the original untwisted vacuum passes without a string insertion. For the other two sectors this is a charge constraint on a prospective string theory.

## Scope

**G1–G8 remain open.** V140 quantizes the free tensor sector under the stated assumptions. The finite vacuum-energy term and the charge projector give checks for the interacting completion. The dynamical string sector, the coupled orbifold regulator, gravity and the three pre-existing rigid flat directions remain unresolved.

Certificate SHA-256 core `{report['core_sha256']}`.
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    result = build_report()
    if args.write:
        OUT_JSON.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n",encoding="utf-8",newline="\n")
        OUT_MD.write_text(render_markdown(result),encoding="utf-8",newline="\n")
    print(json.dumps({"version":result["version"],"core_sha256":result["core_sha256"],
                      "closed_gates":result["terminal_decision"]["closed_gates"]}))
