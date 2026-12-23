# Version 0.2 · Second-year rains and the late 192 m founders

The second-year rains do not restore a reachable maintenance meal before the late 192 m founders starve. Ungrazed controls already hold meals at day 365. On the grazed landscapes, a meal either remains out of range or returns only after the founder has died.

The check repeats the [one-founder runs](LoneTravel.md) on the 192 m landscape at 16 m and 64 m. Starvation stays at 14 days. Reproduction stays off. Day 365 is the start of the second model year. From that day to day 425, each dawn records meal cells on the grazed landscape, on an ungrazed control, and on a branch that stops grazing at day 365. A maintenance meal is 4.42 kg of edible dry matter in one cell. Five founders are still alive at day 365: one at 16 m and four at 64 m. None is alive at day 425.

| Range | Weather | Seed | Condition at day 365 | Death day | Grazed meals at day 365 | Nearest meal while alive | First grazed meal | First meal if grazing stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 16 m | 0 | 0 | 0 | 372 | 4 | 40 m | already present | already present |
| 64 m | 0 | 0 | 0.22 | 384 | 0 | none | 404 | 391 |
| 64 m | 0 | 1 | 0.21 | 386 | 0 | none | 400 | 387 |
| 64 m | 2 | 0 | 0 | 376 | 0 | none | 404 | 404 |
| 64 m | 2 | 1 | 0 | 376 | 0 | none | 401 | 401 |

The 16 m founder is already at the tissue floor on day 365. The grazed landscape still holds 4 meal cells, rising to 7 by day 371, and the ungrazed control holds 25. The nearest meal stays 40 m away. No cell within 16 m holds a meal. The richest cell within range rises only from 0.96 kg to 1.27 kg. Rain intake after day 365 is 0.27 kg in total. Edible forage rises, and the animal still starves on day 372.

The four 64 m founders have no maintenance meal anywhere on the grazed landscape while they remain alive. Two still hold about a fifth of tissue capacity at day 365 and eat partial rations for several days, at most 2.67 kg in a day. The other two are already at the tissue floor and take only crumbs. In every case the first grazed meal returns between day 400 and day 404, after death on day 376 to day 386. Stopping grazing at day 365 does not close that gap: the first meal on the stopped branch returns between day 387 and day 404, still after those deaths. By day 425, after the founders are gone, grazed meal cells have returned.

The rains therefore rebuild forage. They do not put a maintenance meal within reach before starvation ends the late founders. The 16 m default, maturation cost and starvation rule stay unchanged. The [partial rain intake check](PartialRainIntake.md) later found that the two founders still holding tissue eat the richest cell in range, and that cell stays below a maintenance meal.

Regenerate the [run summaries](rain_meal_recovery.csv) and [daily rain censuses](rain_meal_days.csv) with `python3 -m landscape.rain_meal_recovery`.
