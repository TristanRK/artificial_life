# Version 0.2 · Tissue-reserve sensitivity

A larger tissue reserve delays some extinctions and leaves more animals alive at the end of the first year. It does not keep a herd alive for two years, produce a maturation, or produce a second-generation birth. The 10% default stays in place.

The [two-year lifecycle sweep](Multiyear.md) was repeated with mobilisable tissue at 5%, 10% and 15% of body mass, matching the enabled reserves in the earlier [condition experiment](Condition.md). Those pools hold 244, 488 and 731 MJ. Vision and travel stayed at 16 m. Starvation stayed at 14 days. Reproduction was compared on and off. Intake, growth cost and the travel buffer were unchanged. The 10% rows reproduce the published multiyear census.

| Width | Tissue reserve | Births | Deaths | Maturations | Survivors after year 1 | Survivors after year 2 | Mean extinction day |
|---|---:|---:|---:|---:|---:|---:|---:|
| 96 m | 5% | 8 | 56 | 0 | 0 | 0 | 235.4 |
| 96 m | 10% | 7 | 55 | 0 | 0 | 0 | 246.4 |
| 96 m | 15% | 7 | 55 | 0 | 2 | 0 | 299.5 |
| 192 m | 5% | 47 | 95 | 0 | 1 | 0 | 353.8 |
| 192 m | 10% | 46 | 94 | 0 | 2 | 0 | 395.7 |
| 192 m | 15% | 47 | 95 | 0 | 5 | 0 | 500.3 |

Each row pools 12 runs with mortality and reproduction enabled. With reproduction off, every reserve still ends with 48 deaths and 0 survivors on both landscapes. Mean extinction then moves from day 183 to day 201 on 96 m, and from day 288 to day 315 on 192 m, as the reserve rises from 5% to 15%. Across all 144 runs, year-2 survivors, maturations and second-generation births remain 0. The latest extinction is day 750, still inside the two-year window that ends on day 790.

The larger reserve mainly buys time after forage becomes scarce. On 192 m with reproduction, year-1 survivors rise from 1 at 5% to 5 at 15%, and mean extinction moves from day 354 to day 500. Those later animals still die before day 790. A larger tissue pool can therefore carry a depleted grazer further into the next dry season without restoring a reachable maintenance meal.

A larger tissue reserve is therefore not sufficient for seasonal self-regulation under the current lifecycle rules. The 10% reserve remains a scenario choice. The 16 m default, intake ceiling, maturation cost and 14-day starvation rule stay unchanged. The [maturation-cost check](MaturationCost.md) later found that costs of 6, 12 and 24 MJ/kg still leave every two-year herd extinct.

Regenerate the [run summaries](tissue_reserve.csv) with `python3 -m landscape.tissue_reserve`.
