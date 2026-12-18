# Phase 0A engine benchmark

Run from the repository root on macOS with Python 3.12 and NumPy, Julia,
clang++ and rustc on PATH. On the original M1 use the pyenv Python explicitly.

```sh
~/.pyenv/versions/3.12.5/bin/python3 benchmarks/run.py
```

The runner compiles into a temporary directory and overwrites results/local.json
after all checks pass. Save earlier results under a different name before rerunning.
Keys are (side length, agent count, steps). Durations use seconds. Peak resident
memory comes from wait4 for the whole child process, including runtime and setup.

## Synthetic workload

Flatten a periodic square grid in row order. Start cell i with water i mod 17
and unit grass. Agent j starts at (7919j + j mod 13) mod cell count with 10 energy.
All indices start at zero. For every step starting at zero, perform these updates.

1. Mix half the local water with one eighth from each cardinal neighbour.
   Add one unit every fifth step including step zero. Retain 95% as water.
   Retain 97% of existing grass and add 2% of mixed water including rain.
2. In fixed agent order, move one row forward only if it has strictly more
   grass. Consume up to 0.1 grass, credit the bite and debit 0.05 energy.
3. Count unordered co-located pairs after movement using occupancy counters.
   Sum over time. This measures a simple encounter rule, not radius searches.

All implementations use double precision. NumPy vectorises the landscape only.
Sequential grazing makes the outcome depend on agent order. These dimensionless
rules exercise computation and have no ecological calibration.

## Interpretation

Use the median of the last three of four fresh simulations per process.
The internal timer excludes initialisation and checksums. Wall time includes
startup, all four simulations and validation output. Julia compilation can
contribute to wall time. Separate C++ and Rust build times include linking.
The worker test runs two copies of the largest case serially and concurrently,
including process startup. It does not measure multithreading within one world.

The runner checks repeatability, exact pair totals and a weighted state checksum
with relative tolerance 1e-12 against the first implementation for each case.
Plain Python is skipped on the larger grids. Checksums can miss offsetting errors.
