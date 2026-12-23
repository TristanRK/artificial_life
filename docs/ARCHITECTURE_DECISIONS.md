# Phase 0A initial engine comparison

18 December 2026. Apple M1, 8 GiB, macOS arm64. Python 3.12.5,
NumPy 2.1.2, Julia 1.12.2, Apple clang 21 and Rust 1.85.
See [method](../benchmarks/README.md) and [measurements](../benchmarks/results/m1-phase-0a.json).

Median warm simulation times in milliseconds follow. Dashes mean skipped.

| Grid, agents, steps | Python | NumPy | Julia | C++ | Rust |
|---|---:|---:|---:|---:|---:|
| 32², 2000, 12 | 15.27 | 23.53 | 0.277 | 0.268 | 0.336 |
| 100², 1000, 50 | 825.55 | 117.02 | 5.47 | 3.65 | 9.84 |
| 500², 0, 50 | — | 208.51 | 105.51 | 93.72 | 177.95 |
| 500², 100000, 50 | — | 8669.65 | 134.36 | 122.25 | 174.49 |

All checks passed. The largest case produced 880547 co-location pairs.
C++ and Rust builds took 2.41 and 3.38 seconds respectively.

| Largest case | Peak MiB | One process, four runs (s) | Two serial (s) | Two concurrent (s) |
|---|---:|---:|---:|---:|
| NumPy | 59.9 | 36.14 | — | — |
| Julia | 282.1 | 2.11 | 2.63 | 2.15 |
| C++ | 9.2 | 0.52 | 1.25 | 0.84 |
| Rust | 12.7 | 0.74 | 2.02 | 1.31 |

Use C++ as the provisional performance reference and Python for experiment
orchestration. Keep Julia as the main challenger. Its largest warm run was
within 10% of C++, so long-lived workers could make it attractive. Measure
memory again with larger populations before extrapolating process counts.

These are single-machine observations with fixed test order and three warm
samples. Process timing includes startup and varies between launches.
C++ uses narrower indices than Rust and Julia. NumPy's sequential grazing
loop runs in Python. No Numba, GPU, within-world parallelism or sustained
throughput tests were performed. Before locking the engine choice, compare
radius-based neighbour queries against a brute-force reference, standardise
index widths and repeat with randomised order across larger populations.

## Decision after round two · 18 December 2026

Select C++ for the headless engine and Python for experiment configuration,
batch control and analysis. Start with coarse calls across that boundary
(run a batch, read a snapshot), contiguous arrays and a uniform spatial grid.
Keep the frontend independent. No engine or binding has been implemented yet.

The [experiment log](EXPERIMENT_LOG.md) shows C++ led all tested animal cases
and the largest landscape, with low process memory in round one. Julia led
the eight-worker environmental test. Rust was competitive on single-worker
decisions and offers stronger compile-time memory safeguards. Numba made
Python viable for prototypes. The choice prioritises consistent throughput
and memory headroom. Small margins could change across machines. GPU,
distributed execution and long-term maintainability remain unmeasured.

### Extensibility review

This is source inspection, without a timed change exercise. All four kernels
hardcode species counts and decision rules. Adding species currently changes
the species calculation. A heritable trait or environmental variable requires
new state, initialisation, update and checksum logic. None includes inheritance.
Separate these responsibilities in the engine.

| Change | Design for Phase 1 | Verification |
| --- | --- | --- |
| Species with existing rules | Parameter table entry | Existing species still replay |
| Feeding or behaviour rule | Select a compiled policy per group | Density sweep or scripted encounter |
| Environmental field | Typed grid with explicit units and budget | Conservation test |
| Heritable trait | Individual array with reproduction and checkpoint support | Parent-offspring and resume tests |

Julia functions and multiple dispatch simplify adding alternative rules.
Rust's disjoint slices constrain shared mutation. Numba requires compiled
types in hot loops, illustrated by the optional hash index failure. C++
requires explicit lifetime and race checks. Use owned containers, immutable
inputs and separate outputs, with sanitizers and deterministic reference
tests before optimising. Revisit the index for clustered, sparse or variable
radius workloads. Validate the C++ port against the same boundary fixture.

## Spatial responsibilities · 22 December 2026

Retain C++ for measured engine bottlenecks, Python for reference experiments
and a separate browser client. The current catchment and hybrid plant models
use different state representations. Preserve the running catchment reference
while establishing a common exchange of water in litres and plant mass in grams.
Record physical area, time step, pool ownership and random state explicitly.
Observation labels cannot change biological state. Animal positions, plant
territories and water cells may have different spatial supports.

Before selecting the Phase 2D plant representation, hold area and water input
fixed, vary grid spacing and compare pre-drought bud availability and recovery
of rare and total vegetation. Test a heterogeneous water map separately. Require
mass and water closure and compare spatially aggregated outputs. Reject a default
whose demographic unit silently changes when the water grid is refined.

## Phase 2D plant representation · 22 December 2026

The [2C.6e comparison](landscape/seasonal/SpatialRepresentation.md) closes
the spatial investigation. Use density fields for the integrated reference
and keep the existing H04 catchment as the regression control. Retain discrete
buds in separately sized biological territories for demographic experiments.
Do not interpret fractional persistence as evidence against local extinction.
Neither a universal grid width nor a universal territory size was established.

For the first integration increment, run a single headless catchment with
a selectable plant update. Use the catchment's existing seasonal forcing.
Compute requests from pre-update plant state, ration each layer at source,
return actual uptake to the plants, and account for litter and respiration.
Do not charge evaporation twice. Test no-plant and legacy equivalence,
water-limited growth, daily conservation and uninterrupted versus resumed
trajectories before connecting new controls to the lab.

## Phase 3E engine boundary · 23 December 2026

Keep C++ for native landscape and water routing. Python owns the integrated
reference model, animal rules and experiment orchestration. React presents
snapshots from the local lab server. The Ecosystem service holds two instances
of the same grazer trial, each with its plant world, and writes one paired
checkpoint. [Phase 3I measurements](landscape/seasonal/GrazerPerformance.md)
found no reason for a broad native port at the current lab scale.
