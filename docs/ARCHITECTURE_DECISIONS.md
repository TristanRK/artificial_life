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
