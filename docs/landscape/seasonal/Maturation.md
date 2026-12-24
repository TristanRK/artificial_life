# Phase 3H · Food-funded maturation

Juveniles can now grow and enter the breeding population. Growth uses the day's surplus energy after maintenance, liquid reserve refilling and tissue restoration. A juvenile can build at most 0.5 kg of reference mass per day at a cost of 12 MJ/kg. Its intake ceiling is 40% higher per kg than an adult's while it grows. As reference mass increases, maintenance and storage capacities rise in proportion. New reserve capacity begins empty, so growing does not create liquid energy or tissue energy.

The feeding ledger tracks growth expenditure separately from heat and tissue restoration. At the parent's adult reference mass, the offspring begins using the adult intake ceiling. It can breed after meeting the existing 60-day condition rule. The inspector distinguishes juveniles from adults. Older reproduction checkpoints load with the adult mass target inferred from the original 20% birth-size rule. New checkpoints save the remaining growth target explicitly.

## Verification and seasonal results

In the replenished forage control, an adult gave birth on day 60. We isolated its offspring and continued replenishing its cell. It matured on day 407 and produced a second-generation grazer on day 467. The automated test also inserts a day without forage and checks that growth stops, the full 148 kg of reference growth costs 1,776 MJ, and the offspring can breed once mature.

The [seasonal sweep](maturation_trials.csv) reuses the four-grazer experiment from the [initial reproduction study](Reproduction.md). Each row below pools 12 runs with mortality and reproduction enabled, starting on day 60 and ending 365 days later.

| Width | Births | Deaths | Maturations | Survivors |
|---|---:|---:|---:|---:|
| 96 m | 7 | 55 | 0 | 0 |
| 192 m | 46 | 92 | 0 | 2 |

Neither landscape supported maturation during this window. Even under replenished forage the tested juvenile needed 347 days from birth to maturity. The annual runs leave less time after birth, and seasonal shortages can halt growth. These results establish a working lifecycle under a controlled food supply. The [two-year follow-up](Multiyear.md) found no maturation and no surviving herd. The [juvenile diagnosis](JuvenileFailure.md) traces that failure to dry-season forage access. The [dry-season budget](DrySeasonBudget.md) finds no shoot regrowth to offset grazing. The [wet-season budget](WetSeasonBudget.md) finds that four founders on the 96 m landscape eat through the seasonal shoot stock before the dry season. The [founder-count sensitivity](FounderCount.md) finds that one founder still dies in the first dry season. The [one-founder travel check](LoneTravel.md) finds that a 64 m step still leaves every lone founder dead before day 425. The [rain meal recovery check](RainMealRecovery.md) finds that the second-year rains do not restore a reachable meal before those late founders starve. The [partial rain intake check](PartialRainIntake.md) finds that the best cell within 64 m stays below a maintenance meal. The [shoot-spread check](ShootSpread.md) finds that grazing has cut those peaks below a meal. The [cell-recovery check](CellRecovery.md) finds that those peaks gain about 0.09 kg a day and cross a meal only after death. The [floor-occupancy check](FloorOccupancy.md) finds that the trapped founder stays in a different cell from the one that later holds a meal. The [later-meal range check](LaterMealRange.md) finds that the first grazed meals lie outside 64 m of the trapped cell. The [starvation-duration check](StarvationDuration.md) finds that windows of 7 to 42 days still leave every two-year herd extinct. The [intake-ceiling check](IntakeCeiling.md) finds that ceilings of 5.18, 5.70 and 6.22 kg/day still leave every two-year herd extinct. Field calibration remains open. The growth cost, appetite multiplier, scaling and starvation threshold are experimental choices.

Regenerate the sweep with `python3 -m landscape.reproduction_trials`.
