# Version 0.2 · Maturation-cost sensitivity

A cheaper or costlier growth cost changes births, year-1 survivors and extinction timing. It does not keep a herd alive for two years, produce a maturation, or produce a second-generation birth. The 12 MJ/kg default stays in place.

The [two-year lifecycle sweep](Multiyear.md) was repeated with juvenile growth at 6, 12 and 24 MJ/kg. Those costs are half the experimental default, the default itself, and twice the default. Vision and travel stayed at 16 m. Starvation stayed at 14 days. Reproduction was compared on and off. Intake, tissue reserves, the juvenile appetite multiplier and the travel buffer were unchanged. The 12 MJ/kg rows reproduce the published multiyear census.

| Width | Growth cost | Births | Deaths | Maturations | Survivors after year 1 | Survivors after year 2 | Mean extinction day |
|---|---:|---:|---:|---:|---:|---:|---:|
| 96 m | 6 MJ/kg | 7 | 55 | 0 | 0 | 0 | 239.5 |
| 96 m | 12 MJ/kg | 7 | 55 | 0 | 0 | 0 | 246.4 |
| 96 m | 24 MJ/kg | 7 | 55 | 0 | 0 | 0 | 248.5 |
| 192 m | 6 MJ/kg | 45 | 93 | 0 | 0 | 0 | 317.3 |
| 192 m | 12 MJ/kg | 46 | 94 | 0 | 2 | 0 | 395.7 |
| 192 m | 24 MJ/kg | 46 | 94 | 0 | 3 | 0 | 427.4 |

Each row pools 12 runs with mortality and reproduction enabled. With reproduction off, every cost still ends with 48 deaths and 0 survivors on both landscapes, and mean extinction stays at day 195.5 on 96 m and day 300.9 on 192 m. Across all 144 runs, year-2 survivors, maturations and second-generation births remain 0. The latest extinction is day 725, still inside the two-year window that ends on day 790.

The cheaper cost does not produce a seasonal maturation. On 192 m with reproduction, 6 MJ/kg removes both year-1 survivors from weather 0 seed 1 and weather 1 seed 1. Those two runs end on days 334 and 335, against days 713 and 716 at 12 MJ/kg. Mean extinction on that landscape moves from day 395.7 to day 317.3. A lower growth cost therefore changes juvenile timing and grazing without leaving a surviving herd.

The costlier 24 MJ/kg runs leave three year-1 survivors on 192 m, in weather 1, 2 and 4, all at seed 0. Those later animals still die before day 790. Weather 0 seed 1 and weather 1 seed 1 then end on days 341 and 361. Extra growth time for some juveniles therefore still does not close the lifecycle.

A change in maturation cost is therefore not sufficient for seasonal self-regulation under the current lifecycle rules. The 12 MJ/kg cost remains an experimental choice. The 16 m default, intake ceiling, tissue reserve and 14-day starvation rule stay unchanged. The [juvenile appetite check](JuvenileAppetite.md) later found that multipliers of 1.0, 1.4 and 1.8 still leave every two-year herd without a maturation.

Regenerate the [run summaries](maturation_cost.csv) with `python3 -m landscape.maturation_cost`.
