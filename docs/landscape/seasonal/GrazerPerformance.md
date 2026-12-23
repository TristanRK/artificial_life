# Phase 3I · Grazer workload profile

The largest workload saved a two-year paired run with 64 active grazers in **5.4 MB**, down from **38.8 MB**, retaining every feeding record. Median save time fell from 1.56 s to 1.24 s. Simulation time changed much less, from 3.92 s to 3.87 s.

| Grid | Grazers | Days | Simulation before / after | Checkpoint before / after |
|---|---:|---:|---:|---:|
| 12 × 12 | 4 | 30 | 35 / 34 ms | 295 / 199 kB |
| 24 × 24 | 16 | 365 | 726 / 678 ms | 5.55 / 1.22 MB |
| 48 × 48 | 16 | 730 | 2.25 / 2.17 s | 11.27 / 2.54 MB |
| 48 × 48 | 64 | 730 | 3.92 / 3.87 s | 38.78 / 5.40 MB |

The Python profile for 365 days on the 48 × 48 grid with 64 active grazers attributed about 1.10 s to movement and 1.05 s to feeding under profiling. Those were the largest substeps of the grazer simulation. Loading and saving spent substantial time on feeding history serialization and archive I/O. The largest binary frame was about 623 kB and took about 9.5 ms to construct and pack. The timing excludes transport and browser rendering.

Movement now computes a grazer's feeding request and travel budget once per decision, and feeding reuses the best food-value multiplier. The checkpoint compresses its JSON member at ZIP level 1. It uses the same archive structure and deserializer, with no history removed. The 48 seasonal lifecycle outcomes reproduced the previous results.

At 64 grazers, peak traced Python allocations across the complete workload and checkpoint round trip rose from 16.3 MiB for 30 days to 95.6 MiB for 365 days. These are allocation peaks measured with tracemalloc. Operating-system process memory and native allocations were outside that measurement. Retaining full feeding records is likely to matter more for extended runs than the cost of rendering a single frame.

## Scope and reproduction

Each measurement is the median of three fresh paired worlds on the development Mac. The active world has grazers and the control has none. Mortality and reproduction are disabled to keep workload size stable. Sixteen is the current release limit in the UI. For the 64-grazer stress run the benchmark seeds grazers directly into the lab's simulation state. The measurements start after landscape initialisation and include one frame and a checkpoint round trip. Small changes in simulation timing are indicative. End-to-end browser latency, sustained workloads and multiple concurrent sessions remain unmeasured.

Run `python3 -m lab.grazer_benchmark` for timings, use `--profile` for call costs or `--memory` for a separate traced Python allocation sample. See the [baseline](grazer_benchmark_before.csv) and [optimised results](grazer_benchmark_after.csv).
