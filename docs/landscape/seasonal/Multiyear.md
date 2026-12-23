# Version 0.2 · Two-year grazer persistence

The experimental lifecycle still does not regulate a seasonal herd. The [maturation sweep](Maturation.md) was repeated with the same four-grazer design, then followed for a second 365-day year. Mortality stayed at the 14-day starvation rule. Reproduction was compared on and off. Travel protection remained off. Defaults were unchanged.

| Width | Reproduction | Births | Deaths | Maturations | Survivors after year 1 | Survivors after year 2 | Mean extinction day |
|---|---|---:|---:|---:|---:|---:|---:|
| 96 m | Off | 0 | 48 | 0 | 0 | 0 | 195.5 |
| 96 m | On | 7 | 55 | 0 | 0 | 0 | 246.4 |
| 192 m | Off | 0 | 48 | 0 | 0 | 0 | 300.9 |
| 192 m | On | 46 | 94 | 0 | 2 | 0 | 395.7 |

Each row pools 12 runs. Year-1 births, deaths, maturations and survivors reproduce the published maturation census. On the 96 m landscape every herd was already gone by day 349. On the 192 m landscape with reproduction, two juveniles remained at day 425, one in weather 0 seed 1 and one in weather 1 seed 1. Both were still growing toward the 185 kg adult target, at 52.4 kg and 47.4 kg reference mass. They died of starvation on days 713 and 716. No juvenile matured. No second-generation birth occurred. No herd reached the end of the two-year window.

The longer follow-up therefore removes the remaining annual survivors without producing a breeding generation. Seasonal shortages still prevent the controlled-forage lifecycle from closing. The [juvenile diagnosis](JuvenileFailure.md) attributes that failure to dry-season forage depletion and meals beyond the 16 m travel range. The [travel-range sensitivity](TravelRange.md) shows that longer steps still do not keep a herd alive. The [dry-season budget](DrySeasonBudget.md) finds no shoot regrowth to offset grazing. The [wet-season budget](WetSeasonBudget.md) finds that four founders on the 96 m landscape eat through the seasonal shoot stock before the dry season. The [founder-count sensitivity](FounderCount.md) finds that one founder still dies in the first dry season. The [one-founder travel check](LoneTravel.md) finds that a 64 m step still leaves every lone founder dead before day 425. The [rain meal recovery check](RainMealRecovery.md) finds that the second-year rains do not restore a reachable meal before those late founders starve. The [partial rain intake check](PartialRainIntake.md) finds that the best cell within 64 m stays below a maintenance meal. The [shoot-spread check](ShootSpread.md) finds that grazing has cut those peaks below a meal. The [cell-recovery check](CellRecovery.md) finds that those peaks gain about 0.09 kg a day and cross a meal only after death. The [floor-occupancy check](FloorOccupancy.md) finds that the trapped founder stays in a different cell from the one that later holds a meal. Field calibration, the maturation cost and the starvation threshold remain experimental. Competing herbivores and predators should wait until one grazer population can persist under these rules.

Regenerate the [run summaries](multiyear_trials.csv) with `python3 -m landscape.multiyear_trials`.
