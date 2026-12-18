# Phase 0A advanced workloads

From this folder with Python 3.12, Apple clang++, rustc and Julia on PATH, use an
isolated environment. Rerunning replaces the two JSON measurement files.

```sh
python3 -m venv /private/tmp/alife-phase0a
source /private/tmp/alife-phase0a/bin/activate
python -m pip install -r requirements.txt
python run.py
python spatial.py
python report.py
```

## Decision kernels

Each of n² sites has a deterministic moisture value. Each evaluation mixes
north and south water on a periodic grid, limits infiltration by soil class,
subtracts evaporation, limits growth by water and nutrients, and scores the
remaining resources. Animal mode adds one agent per site, five species,
a species-dependent detection distance, a signed move, metabolic cost,
death and reproduction eligibility. The score includes the wrapped destination.

These are independent evaluations of a frozen snapshot across changing rain
and age inputs. No state carries over. A mortality decision scores zero.
The code neither creates offspring nor resolves conflicting moves. It measures
decision costs without determining a biological update order. Values are
synthetic integers. The number of evaluations per site is max(4, floor(4e6/n²)).
Compare languages within a row. Total work varies across rows.

The runner shuffles cases and implementations with seed 42. Each fresh process
performs six timed passes. Discard the first for compilation and warmup. Times
include work distribution and synchronisation. C++ and Rust create scoped
workers each pass, Julia and Numba reuse runtime workers. Allocation of the
main arrays and checksums is outside the timer. Exact weighted sums must agree
across all six passes, languages and thread counts. This does not prove
elementwise equality. Thread counts specify requested workers, without affinity.

## Spatial algorithms

Use seeded uniform coordinates on a periodic square of the stated width.
Each query includes the point itself and all points at Euclidean distance
at most one. Compare per-point counts exactly, including a hand-checked
boundary, duplicate and exact-radius case. Count unordered pairs without self
in the saved data. Time construction and all queries together three times
in shuffled order after warmup. Brute force stops at 10,000 points. Larger
runs compare a dense linked grid, hashed bins and SciPy cKDTree.
The first two and brute force use Numba. This compares indexing strategies
and implementations independently of the language benchmark.
