# Version 0.2 · Harvest-matched plant growth and dry-season forage

Doubling plant growth brings the current-rule Hatfield harvest mean to the field mean. It does not keep a reachable maintenance meal through the dry season, and it does not keep a herd alive for two years. Year-2 survivors and second-generation births remain 0. The kept plant and animal defaults stay in place.

The [Hatfield comparison](FieldRealism.md) left the current plant rule at a mean simulated harvest of 37.1 g/m² against a mean field harvest of 94.8 g/m². This check raises growth only as far as that mean requires, then repeats the [two-year lifecycle](Multiyear.md) on the same 96 m and 192 m grids, four founders, 16 m directed movement, 14-day starvation and optional reproduction. The current plant rule is the control. Animal defaults are unchanged.

## Rates used

The Hatfield current rule uses efficiency 2.5 g per unit of water taken up and a restart rate of 0.12. The density landscape uses shoot growth of 3.0 g/mm for the fast strategy and 2.5 g/mm for the saver strategy. The scan below keeps the published harvest protocol and changes only those rates.

| Growth scale | Hatfield efficiency | Restart | Mean simulated harvest | Mean field harvest | Mean absolute error |
|---:|---:|---:|---:|---:|---:|
| 1.00 | 2.5 | 0.12 | 37.1 g/m² | 94.8 g/m² | 58.9 g/m² |
| 1.25 | 3.125 | 0.12 | 53.0 g/m² | 94.8 g/m² | 46.1 g/m² |
| 1.50 | 3.75 | 0.12 | 69.6 g/m² | 94.8 g/m² | 38.1 g/m² |
| 1.75 | 4.375 | 0.12 | 84.6 g/m² | 94.8 g/m² | 35.1 g/m² |
| 2.00 | 5.0 | 0.12 | 94.9 g/m² | 94.8 g/m² | 37.0 g/m² |
| 2.25 | 5.625 | 0.12 | 104.5 g/m² | 94.8 g/m² | 42.2 g/m² |
| 1.00 | 2.5 | 0.24 | 37.3 g/m² | 94.8 g/m² | 58.4 g/m² |
| 1.00 | 2.5 | 0.48 | 37.9 g/m² | 94.8 g/m² | 57.8 g/m² |

Growth scale 2.00 is the scanned setting whose mean simulated harvest is closest to 94.8 g/m². The lifecycle treatment therefore uses fast growth 6.0 g/mm and saver growth 5.0 g/mm. Raising restart from 0.12 to 0.24 or 0.48 moves the default-growth harvest mean only to 37.3 and 37.9 g/m², so dry-season recovery stays at the kept 0.12. Scale 1.75 has a lower mean absolute error and remains 10.3 g/m² below the field mean. Matching the mean does not reproduce every season: at scale 2.00 the four ambient harvests are 131.0, 194.3, 62.5 and 67.6 g/m², against field means 74.4, 216.4, 65.9 and 125.7 g/m².

## Two-year lifecycle

| Width | Plant growth | Births | Deaths | Maturations | Survivors after year 1 | Survivors after year 2 | Second-generation births | Mean extinction day |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 96 m | control | 7 | 55 | 0 | 0 | 0 | 0 | 246.4 |
| 96 m | harvest-matched | 37 | 85 | 0 | 4 | 0 | 0 | 407.1 |
| 192 m | control | 46 | 94 | 0 | 2 | 0 | 0 | 395.7 |
| 192 m | harvest-matched | 79 | 127 | 2 | 4 | 0 | 0 | 434.4 |

Each row pools 12 runs with mortality and reproduction enabled. The control rows reproduce the published multiyear census. The harvest-matched rows reproduce the earlier double-growth census. With reproduction off, every setting still ends with 48 deaths and 0 survivors on both landscapes. Across all 96 runs, year-2 survivors and second-generation births remain 0. The two maturations are the same doubled-growth adults already diagnosed: they die on days 698 and 742. The latest extinction is day 742.

## Dry-season meals

A maintenance meal is about 4.42 kg of edible dry matter in one cell. Dry-season distance is the nearest such meal from each living grazer's dawn cell. The dry windows are days 180–364 and 545–729.

| Width | Plant growth | Dry-season dawns with a meal within 16 m | Median of run dry-season meal distances | Floor animals with a meal within 16 m | Median of run floor meal distances |
|---|---|---:|---:|---:|---:|
| 96 m | control | 383 / 958 | 25.3 m | 1 / 55 | 51.3 m |
| 96 m | harvest-matched | 3,165 / 6,587 | 11.3 m | 3 / 85 | 35.8 m |
| 192 m | control | 5,588 / 10,091 | 11.3 m | 1 / 94 | 64.5 m |
| 192 m | harvest-matched | 11,025 / 16,410 | 8.0 m | 5 / 127 | 56.6 m |

The reproduction-on rows above use the same 12-run pools as the lifecycle table. Harvest-matched growth brings more dry-season dawns inside 16 m, and the median dry-season distance falls. At the tissue floor the meal is still usually outside 16 m. On 192 m, 5 of 127 floor animals have a meal within 16 m, against 1 of 94 in the control.

Ungrazed edible forage still falls through the first dry season. Median ungrazed edible forage on day 180 to day 365 is 991 kg to 45 kg on 96 m and 3,940 kg to 209 kg on 192 m in the control, and 1,732 kg to 64 kg and 6,973 kg to 293 kg at the harvest-matched rate. On day 300 the median grazed meal-cell count is 0 on 96 m and 3 on 192 m at the harvest-matched rate, while the ungrazed controls still hold meals. Reachable forage therefore does not remain through the dry season on the grazed landscapes.

Matching the Hatfield harvest mean is not sufficient for seasonal self-regulation under the current lifecycle rules. The 16 m default, intake ceiling, tissue reserve, 12 MJ/kg growth cost, 1.4 appetite multiplier, 20% newborn scale, 0.5 kg/day growth cap, 10 g/m² residual, default shoot-growth rates, 0.12 restart, 60-day breeding window and 14-day starvation rule stay unchanged.

Regenerate the [Hatfield comparisons](harvest_recovery_hatfield.csv), [rate scan](harvest_recovery_scan.csv), [lifecycle summaries](harvest_recovery.csv) and [forage censuses](harvest_recovery_forage.csv) with `python3 -m landscape.harvest_recovery`.
