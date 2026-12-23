# Version 0.2 · Why longer travel still fails to support recovery

The 64 m step fails because grazers can now reach the meals that 16 m animals left behind, then consume them. By the tissue floor the grazed landscape usually no longer holds a maintenance-sized meal. The ungrazed control still does. Travel cost is not the remaining limit.

The comparison keeps four founders, starvation at 14 days, and reproduction off, so births cannot explain the result. Vision and travel are both 16 m or both 64 m. An ungrazed branch of the same landscape is the forage control. A maintenance meal is 4.42 kg of edible dry matter in one cell, the adult ration used in the earlier forage studies.

| Measure at the tissue floor | 16 m | 64 m |
|---|---:|---:|
| Adults | 96 | 96 |
| Grazed landscapes with no maintenance meal | 17 of 96 | 72 of 96 |
| Median meal cells, grazed / ungrazed | 5 / 105 | 0 / 105 |
| Median richest cell, grazed / ungrazed | 5.87 kg / 7.45 kg | 3.79 kg / 7.32 kg |
| Median landscape edible forage, grazed / ungrazed | 259 kg / 1,079 kg | 313 kg / 1,077 kg |
| Ungrazed landscapes that still hold a meal | 96 of 96 | 96 of 96 |

At 16 m most collapsing adults still have maintenance meals on the landscape, typically beyond the daily step. At 64 m the median richest remaining cell is 3.79 kg, below the 4.42 kg meal, even though hundreds of kilograms of edible shoots remain spread across the grid. A 64 m adult step costs about 0.024 MJ against 33.35 MJ of daily maintenance, so the longer walk is affordable. The animals still die after emptying their stores, now with no full meal left to reach.

The same contrast appears before every founder has collapsed. On the 192 m landscape at day 240, median meal cells are 34 at 16 m and 2 at 64 m, against 156 on the ungrazed branch. By day 300 every 16 m run still holds at least one meal, while 11 of 12 runs at 64 m hold none. Ungrazed runs still hold meals on every landscape at those dates. Longer movement therefore converts a range problem into a landscape depletion problem. It does not create a seasonal surplus that can rebuild tissue.

This diagnosis does not change the 16 m default, maturation cost or starvation rule. The [dry-season budget](DrySeasonBudget.md) later found no shoot regrowth to offset grazing. Ungrazed shoots fall through the dry season, and herds still die while those controls hold maintenance meals.

Regenerate the [floor summaries](forage_recovery.csv) and [meal censuses](forage_meals.csv) with `python3 -m landscape.forage_recovery`.
