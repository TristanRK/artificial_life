# Version 0.2 · One-founder travel range

A 64 m step does not keep a lone founder alive for two years. It lets the animal reach and consume the meals that remain at 16 m. On the last dawn, every 64 m landscape holds no maintenance meal, while the ungrazed control still does.

The comparison repeats the [one-founder runs](FounderCount.md) with vision and travel both set to 16 m or both set to 64 m. Starvation stays at 14 days. Reproduction stays off. The founder starts in the first of the same placement cells. The 16 m rows reproduce the published one-founder census. The follow-up runs from day 60 to day 790. A maintenance meal is 4.42 kg of edible dry matter in one cell.

| Width | Range | Alive at day 180 | Alive at day 365 | Alive at day 425 | Two-year survivors | Median extinction day | Dry-season intake |
|---|---:|---:|---:|---:|---:|---:|---:|
| 96 m | 16 m | 12 of 12 | 0 of 12 | 0 of 12 | 0 | 285.5 | 329 kg |
| 96 m | 64 m | 12 of 12 | 0 of 12 | 0 of 12 | 0 | 290.5 | 351 kg |
| 192 m | 16 m | 12 of 12 | 1 of 12 | 0 of 12 | 0 | 318 | 475 kg |
| 192 m | 64 m | 12 of 12 | 4 of 12 | 0 of 12 | 0 | 345 | 593 kg |

Each row pools 12 runs. Across all 48 runs, survivors at day 425 and at day 790 remain 0. The latest death is day 386, still before the second-year entry date.

On 96 m the longer step barely delays death. Median extinction moves from day 285.5 to day 290.5. At day 240 all 12 founders are still alive at both ranges, but the median grazed meal count is already 0 at 64 m, against 6.5 at 16 m and 33 on the ungrazed branch. On the last dawn, all 12 of the 64 m landscapes hold no maintenance meal. Every ungrazed control still holds meals, with a median of 7.

On 192 m the longer step keeps more founders alive later in the first dry season. Four of 12 are alive at day 365, against one at 16 m. None reach day 425. Median grazed meal cells on day 300 are 5 at 64 m and 16 at 16 m, against 40 ungrazed. On the last dawn, all 12 of the 64 m landscapes again hold no maintenance meal, while every ungrazed control holds meals, with a median of 23.5. The four founders still alive at day 365 die between day 376 and day 386, with no meal left on the grazed landscape.

The earlier [travel-range sensitivity](TravelRange.md) used four founders. Those herds also failed at 64 m, after consuming the meals the longer step could reach. One founder shows the same depletion without a herd. The 16 m default, maturation cost and starvation rule stay unchanged. The [rain meal recovery check](RainMealRecovery.md) later found that the second-year rains do not restore a reachable maintenance meal before those late founders starve.

Regenerate the [run summaries](lone_travel.csv), [meal censuses](lone_travel_meals.csv) and [last-dawn forage](lone_travel_floors.csv) with `python3 -m landscape.lone_travel`.
