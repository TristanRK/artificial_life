# Version 0.2 · Residual-biomass sensitivity

A lower residual floor raises some births and brings extinction forward. A higher floor leaves more juveniles alive at the end of the first year and reduces births. Neither floor keeps a herd alive for two years, produces a maturation, or produces a second-generation birth. The 10 g/m² default stays in place.

The [two-year lifecycle sweep](Multiyear.md) was repeated with the residual biomass floor at 5, 10 and 20 g/m². Those floors are half the experimental default, the default itself, and twice the default. Vision and travel stayed at 16 m. Starvation stayed at 14 days. Reproduction was compared on and off. Intake, tissue reserves, growth cost, the juvenile appetite multiplier, newborn scale, the 0.5 kg/day growth cap and the travel buffer were unchanged. The 10 g/m² rows reproduce the published multiyear census.

| Width | Residual floor | Births | Deaths | Maturations | Survivors after year 1 | Survivors after year 2 | Mean extinction day |
|---|---:|---:|---:|---:|---:|---:|---:|
| 96 m | 5 g/m² | 6 | 54 | 0 | 0 | 0 | 211.9 |
| 96 m | 10 g/m² | 7 | 55 | 0 | 0 | 0 | 246.4 |
| 96 m | 20 g/m² | 4 | 52 | 0 | 0 | 0 | 198.4 |
| 192 m | 5 g/m² | 49 | 97 | 0 | 0 | 0 | 342.5 |
| 192 m | 10 g/m² | 46 | 94 | 0 | 2 | 0 | 395.7 |
| 192 m | 20 g/m² | 38 | 86 | 0 | 3 | 0 | 407.6 |

Each row pools 12 runs with mortality and reproduction enabled. With reproduction off, every floor still ends with 48 deaths and 0 survivors on both landscapes. Mean extinction with reproduction off is day 188.4, 195.5 and 183.9 on 96 m, and day 300.7, 300.9 and 290.1 on 192 m, at 5, 10 and 20 g/m². Across all 144 runs, year-2 survivors, maturations and second-generation births remain 0. The latest extinction is day 716, still inside the two-year window that ends on day 790.

The lower 5 g/m² floor lets grazers take more of each cell. On 192 m with reproduction it raises births from 46 to 49 and leaves no animal alive at day 425. Every 5 g/m² herd is gone by day 421. Extra intake therefore empties the landscape sooner without leaving a surviving herd.

The higher 20 g/m² floor leaves more uneaten stubble. On 192 m with reproduction it reduces births from 46 to 38 and leaves three juveniles alive at day 425, in weather 1 seed 0, weather 2 seed 0 and weather 2 seed 1. Those herds end on days 681, 704 and 691. The two late juveniles that survive the first year at the 10 g/m² default, in weather 0 seed 1 and weather 1 seed 1, die on days 367 and 300. Mean extinction on 192 m with reproduction rises from day 396 to day 408, while the latest extinction falls from day 716 to day 704. A higher floor therefore changes which juveniles remain without keeping a herd alive for two years.

A change in residual biomass is therefore not sufficient for seasonal self-regulation under the current lifecycle rules. Whether 10 or 20 g/m² should remain the default is a judgment call: 20 g/m² leaves more year-1 survivors and a later 192 m mean, while 10 g/m² keeps the published baseline and the latest extinction. The 10 g/m² floor remains an experimental choice. The 16 m default, intake ceiling, tissue reserve, 12 MJ/kg growth cost, 1.4 appetite multiplier, 20% newborn scale, 0.5 kg/day growth cap and 14-day starvation rule stay unchanged. The [residual-juvenile diagnosis](ResidualJuveniles.md) later found that those three juveniles survive the first dry season as lone animals and then starve in the second dry season, with meals outside 16 m. The [shoot-growth check](ShootGrowth.md) later found that half, default and double rates still leave every two-year herd extinct. The [doubled-growth adult diagnosis](DoubledGrowthAdults.md) later found that the two doubled-growth adults hold breeding condition for only 12 and 10 days, then starve with meals outside 16 m. The [breeding-window check](BreedingWindow.md) later found that windows of 30, 60 and 120 days still leave every two-year herd extinct. The [tissue-energy check](TissueEnergy.md) later found that tissue densities of 13.18, 26.36 and 52.72 MJ/kg and storage efficiencies of 0.35, 0.7 and 1.0 still leave every two-year herd extinct. The [plant-rate check](PlantRates.md) later found that half, default and double water demand, stress loss and reserve allocation still leave every two-year herd extinct. The [field calibration](FieldCalibration.md) later found that the female stocking estimates match the reference grazer, while newborn mass, the growth cap and the Hatfield harvests do not match the retrieved field quantities. The kept defaults stay.

Regenerate the [run summaries](residual_biomass.csv) with `python3 -m landscape.residual_biomass`.
