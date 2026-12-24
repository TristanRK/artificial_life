# Version 0.2 · Breeding-window sensitivity

A 30-day window raises births and brings extinction forward. A 120-day window removes every 96 m birth and reduces 192 m births. Neither window keeps a herd alive for two years, produces a maturation, or produces a second-generation birth. The 60-day default stays in place.

The [two-year lifecycle sweep](Multiyear.md) was repeated with the breeding-condition window at 30, 60 and 120 days. Those windows are half the experimental default, the default itself, and twice the default. An adult still needs at least 90% tissue, 75% liquid capacity and no unpaid maintenance on each counted day. Vision and travel stayed at 16 m. Starvation stayed at 14 days. Residual stayed at 10 g/m². Shoot growth stayed at the default rates. Reproduction was compared on and off. Intake, tissue reserves, growth cost, the juvenile appetite multiplier, newborn scale, the 0.5 kg/day growth cap and the travel buffer were unchanged. The 60-day rows reproduce the published multiyear census.

| Width | Breeding window | Births | Deaths | Maturations | Survivors after year 1 | Survivors after year 2 | Mean extinction day |
|---|---:|---:|---:|---:|---:|---:|---:|
| 96 m | 30 days | 46 | 94 | 0 | 0 | 0 | 243.4 |
| 96 m | 60 days | 7 | 55 | 0 | 0 | 0 | 246.4 |
| 96 m | 120 days | 0 | 48 | 0 | 0 | 0 | 195.5 |
| 192 m | 30 days | 122 | 170 | 0 | 0 | 0 | 300.9 |
| 192 m | 60 days | 46 | 94 | 0 | 2 | 0 | 395.7 |
| 192 m | 120 days | 6 | 54 | 0 | 2 | 0 | 381.8 |

Each row pools 12 runs with mortality and reproduction enabled. With reproduction off, every window still ends with 48 deaths and 0 survivors on both landscapes, and mean extinction stays at day 195.5 on 96 m and day 300.9 on 192 m. Across all 144 runs, year-2 survivors, maturations and second-generation births remain 0. The latest extinction is day 716, still inside the two-year window that ends on day 790.

The shorter 30-day window lets founders breed from day 90. On 96 m with reproduction it raises births from 7 to 46, and every run produces at least one birth. On 192 m with reproduction it raises births from 46 to 122 and leaves no animal alive at day 425. The two late juveniles that survive the first year at the 60-day default, in weather 0 seed 1 and weather 1 seed 1, die on days 284 and 306. Every 30-day herd is gone by day 322. Extra early births therefore empty the landscape sooner without leaving a surviving herd.

The longer 120-day window delays the first birth past day 180. On 96 m with reproduction it produces no birth, and mean extinction matches the reproduction-off control. On 192 m with reproduction it reduces births from 46 to 6, one birth in each of six runs. Those births occur on or after day 180. Two juveniles remain alive at day 425, in weather 0 seed 1 and weather 4 seed 1. Those herds end on days 675 and 702. The weather 1 seed 1 juvenile that survives the first year at 60 days dies on day 361. A longer window therefore delays or removes first-generation births without keeping a herd alive for two years.

A change in the breeding-condition window is therefore not sufficient for seasonal self-regulation under the current lifecycle rules. The 60-day window remains an experimental choice. The 16 m default, intake ceiling, tissue reserve, 12 MJ/kg growth cost, 1.4 appetite multiplier, 20% newborn scale, 0.5 kg/day growth cap, 10 g/m² residual, default shoot-growth rates and 14-day starvation rule stay unchanged. The [tissue-energy check](TissueEnergy.md) later found that tissue densities of 13.18, 26.36 and 52.72 MJ/kg and storage efficiencies of 0.35, 0.7 and 1.0 still leave every two-year herd extinct. The [plant-rate check](PlantRates.md) later found that half, default and double water demand, stress loss and reserve allocation still leave every two-year herd extinct. The [field calibration](FieldCalibration.md) later found that the female stocking estimates match the reference grazer, while newborn mass, the growth cap and the Hatfield harvests do not match the retrieved field quantities. The kept defaults stay.

Regenerate the [run summaries](breeding_window.csv) with `python3 -m landscape.breeding_window`.
