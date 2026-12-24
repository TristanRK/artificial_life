# Version 0.2 · Starvation-duration sensitivity

Longer starvation windows delay some extinctions. They do not keep a herd alive for two years, produce a maturation, or produce a second-generation birth. The 14-day default stays in place.

The [two-year lifecycle sweep](Multiyear.md) was repeated with starvation set to 7, 14, 28 or 42 consecutive unpaid days at the tissue floor. Vision and travel stayed at 16 m. Reproduction was compared on and off. Growth cost, intake, tissue reserves and the travel buffer were unchanged. The 14-day rows reproduce the published multiyear census.

| Width | Starvation days | Births | Deaths | Maturations | Survivors after year 1 | Survivors after year 2 | Mean extinction day |
|---|---:|---:|---:|---:|---:|---:|---:|
| 96 m | 7 | 7 | 55 | 0 | 0 | 0 | 240.8 |
| 96 m | 14 | 7 | 55 | 0 | 0 | 0 | 246.4 |
| 96 m | 28 | 7 | 55 | 0 | 0 | 0 | 258.5 |
| 96 m | 42 | 7 | 55 | 0 | 0 | 0 | 265.1 |
| 192 m | 7 | 46 | 94 | 0 | 3 | 0 | 384.9 |
| 192 m | 14 | 46 | 94 | 0 | 2 | 0 | 395.7 |
| 192 m | 28 | 46 | 94 | 0 | 1 | 0 | 362.9 |
| 192 m | 42 | 46 | 94 | 0 | 2 | 0 | 418.4 |

Each row pools 12 runs with mortality and reproduction enabled. Birth and death totals stay the same at every duration. With reproduction off, every duration still ends with 48 deaths and 0 survivors on both landscapes, and a longer window delays mean extinction. Across all 192 runs, year-2 survivors, maturations and second-generation births remain 0. The latest extinction is day 738, still inside the two-year window that ends on day 790.

On the 192 m landscape with reproduction, a longer window does not always delay extinction. Weather 0 seed 1 dies on day 713 at 14 days and on day 345 at 28 days. That run is the main reason the 28-day mean extinction is earlier than the 14-day mean. Year-1 survivors are 3, 2, 1 and 2 across the four durations. Extra days at the tissue floor therefore change which animals remain, and they can leave the herd grazing for longer, without creating a surviving herd.

A longer starvation window is therefore not sufficient for seasonal self-regulation under the current lifecycle rules. The 14-day threshold remains an illustrative assumption. The 16 m default, maturation cost and intake ceiling stay unchanged. The [intake-ceiling check](IntakeCeiling.md) later found that ceilings of 5.18, 5.70 and 6.22 kg/day still leave every two-year herd extinct.

Regenerate the [run summaries](starvation_duration.csv) with `python3 -m landscape.starvation_duration`.
