# Experiment log

## Phase 0A · 18 December 2026 · Apple M1, 8 GB

[Baseline](ARCHITECTURE_DECISIONS.md) measured sequential grazing and whole
process costs. [Round two](../benchmarks/advanced/README.md) isolates decisions
and neighbourhood queries. Run report.py for all warm medians from the
[decision timings](../benchmarks/advanced/timings.json) and
[spatial timings](../benchmarks/advanced/spatial.json).

Milliseconds per pass, median of five after warmup. Each row uses four
evaluations per site. All 56 configurations across 14 cases agreed on
weighted checksums across implementations and worker counts for each input.

| Sites | Mode | Workers | C++ | Rust | Julia | Numba |
|---:|---|---:|---:|---:|---:|---:|
| 4M | Environment | 1 | 65.57 | 69.60 | 66.14 | 84.69 |
| 1M | Environment | 1 | 16.41 | 17.20 | 16.57 | 21.27 |
| 1M | Environment | 8 | 3.77 | 3.99 | 3.35 | 4.41 |
| 1M | With animals | 1 | 31.75 | 32.11 | 35.45 | 45.00 |
| 1M | With animals | 2 | 15.91 | 18.08 | 20.33 | 22.58 |
| 1M | With animals | 4 | 8.52 | 9.18 | 11.76 | 11.40 |
| 1M | With animals | 8 | 6.78 | 7.55 | 7.13 | 9.93 |

Spatial build plus queries in milliseconds, median of three. Per-point counts
matched for all available methods, including the periodic boundary fixture.

| Points / width | Grid | Hash | Tree | Brute force |
|---|---:|---:|---:|---:|
| 1k / 32 | 0.186 | 0.439 | 1.79 | 3.34 |
| 10k / 100 | 2.36 | 4.65 | 23.96 | 333.96 |
| 100k / 316 | 26.64 | 52.23 | 292.89 | skipped |
| 1M / 1000 | 404.40 | 1282.06 | 3831.96 | skipped |
| 10k / 2000 | 2.10 | 4.06 | 17.49 | 333.70 |

Different implementations and workloads make addition of these times invalid.
The uniform grid's advantage over brute force motivates early spatial indexing.
Confirm under clustering before projecting population limits.

## Phase 0B · 18 December 2026

[Linear analysis for L01](landscape/EXPERIMENTS.md) predicts spatial growth
only with both mechanisms enabled. At 1 m and 2 m, a fastest mode is (5,7)
with rate +0.026401/day. Numerical verification and nonlinear trials are pending.
