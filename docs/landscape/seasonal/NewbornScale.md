# Version 0.2 · Newborn-scale sensitivity

A smaller newborn leaves more animals alive at the end of the first year and delays some extinctions. A larger newborn reduces births on the 192 m landscape and brings extinction forward. Neither scale keeps a herd alive for two years, produces a maturation, or produces a second-generation birth. The 20% default stays in place.

The [two-year lifecycle sweep](Multiyear.md) was repeated with newborn reference mass at 10%, 20% and 40% of the parent's adult mass. Those scales are half the experimental default, the default itself, and twice the default. Newborns then weigh 18.5 kg, 37 kg and 74 kg. Vision and travel stayed at 16 m. Starvation stayed at 14 days. Reproduction was compared on and off. Intake, tissue reserves, growth cost, the juvenile appetite multiplier and the travel buffer were unchanged. The 20% rows reproduce the published multiyear census.

| Width | Newborn scale | Births | Deaths | Maturations | Survivors after year 1 | Survivors after year 2 | Mean extinction day |
|---|---:|---:|---:|---:|---:|---:|---:|
| 96 m | 10% | 7 | 55 | 0 | 3 | 0 | 339.0 |
| 96 m | 20% | 7 | 55 | 0 | 0 | 0 | 246.4 |
| 96 m | 40% | 7 | 55 | 0 | 0 | 0 | 210.0 |
| 192 m | 10% | 45 | 93 | 0 | 9 | 0 | 552.1 |
| 192 m | 20% | 46 | 94 | 0 | 2 | 0 | 395.7 |
| 192 m | 40% | 39 | 87 | 0 | 0 | 0 | 304.8 |

Each row pools 12 runs with mortality and reproduction enabled. With reproduction off, every scale still ends with 48 deaths and 0 survivors on both landscapes, and mean extinction stays at day 195.5 on 96 m and day 300.9 on 192 m. Across all 144 runs, year-2 survivors, maturations and second-generation births remain 0. The latest extinction is day 744, still inside the two-year window that ends on day 790.

The smaller newborn mainly delays the collapse. On 96 m with reproduction, the 10% scale leaves one animal alive at day 365 in weather 1 seed 0, weather 1 seed 1 and weather 3 seed 1. Those herds end on days 630, 633 and 680. On 192 m with reproduction, the 10% scale leaves 9 animals alive at day 365, against 2 at the 20% default. Those later animals still die before day 790. The latest of those runs ends on day 744.

The larger 40% scale leaves no year-1 survivor on either landscape. On 192 m with reproduction it reduces births from 46 to 39 and brings mean extinction forward to day 305. Every 40% herd is gone by day 345. A larger newborn therefore starts closer to adult mass without surviving the first dry season.

A change in newborn scale is therefore not sufficient for seasonal self-regulation under the current lifecycle rules. The 20% scale remains an experimental choice. The 16 m default, intake ceiling, tissue reserve, 12 MJ/kg growth cost, 1.4 appetite multiplier and 14-day starvation rule stay unchanged. The [growth-cap check](GrowthCap.md) later found that caps of 0.25, 0.5 and 1.0 kg/day still leave every two-year herd extinct. The [residual-biomass check](ResidualBiomass.md) later found that floors of 5, 10 and 20 g/m² still leave every two-year herd extinct. The [residual-juvenile diagnosis](ResidualJuveniles.md) later found that the three 20 g/m² juveniles survive the first dry season as lone animals and then starve in the second dry season. The [shoot-growth check](ShootGrowth.md) later found that half, default and double rates still leave every two-year herd extinct. The [doubled-growth adult diagnosis](DoubledGrowthAdults.md) later found that the two doubled-growth adults hold breeding condition for only 12 and 10 days, then starve with meals outside 16 m. The [breeding-window check](BreedingWindow.md) later found that windows of 30, 60 and 120 days still leave every two-year herd extinct. The [tissue-energy check](TissueEnergy.md) later found that tissue densities of 13.18, 26.36 and 52.72 MJ/kg and storage efficiencies of 0.35, 0.7 and 1.0 still leave every two-year herd extinct. The [plant-rate check](PlantRates.md) later found that half, default and double water demand, stress loss and reserve allocation still leave every two-year herd extinct. The [field calibration](FieldCalibration.md) later found that the female stocking estimates match the reference grazer, while newborn mass, the growth cap and the Hatfield harvests do not match the retrieved field quantities. The kept defaults stay.

Regenerate the [run summaries](newborn_scale.csv) with `python3 -m landscape.newborn_scale`.
