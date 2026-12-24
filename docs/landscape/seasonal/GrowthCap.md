# Version 0.2 · Daily growth-cap sensitivity

A slower daily growth cap leaves one juvenile alive at the end of the first year. A faster cap ends both late juveniles before the second year opens. Neither cap keeps a herd alive for two years, produces a maturation, or produces a second-generation birth. The 0.5 kg/day default stays in place.

The [two-year lifecycle sweep](Multiyear.md) was repeated with the juvenile daily growth cap at 0.25, 0.5 and 1.0 kg. Those caps are half the experimental default, the default itself, and twice the default. Vision and travel stayed at 16 m. Starvation stayed at 14 days. Reproduction was compared on and off. Intake, tissue reserves, growth cost, the juvenile appetite multiplier, newborn scale and the travel buffer were unchanged. The 0.5 kg rows reproduce the published multiyear census.

| Width | Growth cap | Births | Deaths | Maturations | Survivors after year 1 | Survivors after year 2 | Mean extinction day |
|---|---:|---:|---:|---:|---:|---:|---:|
| 96 m | 0.25 kg | 7 | 55 | 0 | 0 | 0 | 254.8 |
| 96 m | 0.5 kg | 7 | 55 | 0 | 0 | 0 | 246.4 |
| 96 m | 1.0 kg | 7 | 55 | 0 | 0 | 0 | 246.4 |
| 192 m | 0.25 kg | 46 | 94 | 0 | 1 | 0 | 358.2 |
| 192 m | 0.5 kg | 46 | 94 | 0 | 2 | 0 | 395.7 |
| 192 m | 1.0 kg | 46 | 94 | 0 | 0 | 0 | 332.0 |

Each row pools 12 runs with mortality and reproduction enabled. With reproduction off, every cap still ends with 48 deaths and 0 survivors on both landscapes, and mean extinction stays at day 195.5 on 96 m and day 300.9 on 192 m. Across all 144 runs, year-2 survivors, maturations and second-generation births remain 0. The latest extinction is day 716, still inside the two-year window that ends on day 790.

The slower 0.25 kg cap delays some 96 m extinctions. Mean extinction on 96 m with reproduction rises from day 246 to day 255. On 192 m with reproduction it leaves one animal alive at day 365, in weather 0 seed 1. That herd ends on day 674. The other late juvenile that survives the first year at the 0.5 kg default, in weather 1 seed 1, dies on day 316.

The faster 1.0 kg cap leaves no year-1 survivor on either landscape. On 192 m with reproduction it brings mean extinction forward to day 332. The two late juveniles that survive the first year at 0.5 kg, in weather 0 seed 1 and weather 1 seed 1, die on days 365 and 330. Every 1.0 kg herd is gone by day 378. A higher daily growth cap therefore asks for more of the remaining forage without leaving a surviving herd.

A change in the daily growth cap is therefore not sufficient for seasonal self-regulation under the current lifecycle rules. The 0.5 kg/day cap remains an experimental choice. The 16 m default, intake ceiling, tissue reserve, 12 MJ/kg growth cost, 1.4 appetite multiplier, 20% newborn scale and 14-day starvation rule stay unchanged. The [residual-biomass check](ResidualBiomass.md) later found that floors of 5, 10 and 20 g/m² still leave every two-year herd extinct. The [residual-juvenile diagnosis](ResidualJuveniles.md) later found that the three 20 g/m² juveniles survive the first dry season as lone animals and then starve in the second dry season. The [shoot-growth check](ShootGrowth.md) later found that half, default and double rates still leave every two-year herd extinct. The [doubled-growth adult diagnosis](DoubledGrowthAdults.md) later found that the two doubled-growth adults hold breeding condition for only 12 and 10 days, then starve with meals outside 16 m. The [breeding-window check](BreedingWindow.md) later found that windows of 30, 60 and 120 days still leave every two-year herd extinct. The [tissue-energy check](TissueEnergy.md) later found that tissue densities of 13.18, 26.36 and 52.72 MJ/kg and storage efficiencies of 0.35, 0.7 and 1.0 still leave every two-year herd extinct. The [plant-rate check](PlantRates.md) later found that half, default and double water demand, stress loss and reserve allocation still leave every two-year herd extinct. The [field calibration](FieldCalibration.md) later found that the female stocking estimates match the reference grazer, while newborn mass, the growth cap and the Hatfield harvests do not match the retrieved field quantities. The kept defaults stay.

Regenerate the [run summaries](growth_cap.csv) with `python3 -m landscape.growth_cap`.
