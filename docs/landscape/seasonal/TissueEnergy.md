# Version 0.2 · Tissue-energy sensitivity

A lower tissue density brings extinction forward. A higher density and a lower storage efficiency delay some extinctions and leave more animals alive at the end of the first year. None of the tested values keeps a herd alive for two years, produces a maturation, or produces a second-generation birth. The 26.36 MJ/kg density and 0.7 storage efficiency stay in place.

The [two-year lifecycle sweep](Multiyear.md) was repeated as two one-factor checks. Tissue energy density was set to 13.18, 26.36 and 52.72 MJ/kg, with storage efficiency held at 0.7. Those densities are half the experimental default, the default itself, and twice the default. At the 10% tissue reserve they hold 244, 488 and 975 MJ. Storage efficiency was set to 0.35, 0.7 and 1.0, with density held at 26.36 MJ/kg. Efficiency 0.35 is half the default. Efficiency 1.0 is the model bound, because twice 0.7 exceeds that bound. Vision and travel stayed at 16 m. Starvation stayed at 14 days. Residual stayed at 10 g/m². Shoot growth stayed at the default rates. The breeding window stayed at 60 days. Reproduction was compared on and off. Intake, growth cost, the juvenile appetite multiplier, newborn scale, the 0.5 kg/day growth cap and the travel buffer were unchanged. The default rows reproduce the published multiyear census.

| Width | Tissue density | Births | Deaths | Maturations | Survivors after year 1 | Survivors after year 2 | Mean extinction day |
|---|---:|---:|---:|---:|---:|---:|---:|
| 96 m | 13.18 MJ/kg | 8 | 56 | 0 | 0 | 0 | 235.4 |
| 96 m | 26.36 MJ/kg | 7 | 55 | 0 | 0 | 0 | 246.4 |
| 96 m | 52.72 MJ/kg | 7 | 55 | 0 | 1 | 0 | 271.4 |
| 192 m | 13.18 MJ/kg | 47 | 95 | 0 | 1 | 0 | 353.8 |
| 192 m | 26.36 MJ/kg | 46 | 94 | 0 | 2 | 0 | 395.7 |
| 192 m | 52.72 MJ/kg | 44 | 92 | 0 | 3 | 0 | 442.2 |

| Width | Storage efficiency | Births | Deaths | Maturations | Survivors after year 1 | Survivors after year 2 | Mean extinction day |
|---|---:|---:|---:|---:|---:|---:|---:|
| 96 m | 0.35 | 7 | 55 | 0 | 1 | 0 | 285.8 |
| 96 m | 0.7 | 7 | 55 | 0 | 0 | 0 | 246.4 |
| 96 m | 1.0 | 7 | 55 | 0 | 0 | 0 | 239.9 |
| 192 m | 0.35 | 45 | 93 | 0 | 3 | 0 | 432.3 |
| 192 m | 0.7 | 46 | 94 | 0 | 2 | 0 | 395.7 |
| 192 m | 1.0 | 47 | 95 | 0 | 2 | 0 | 382.4 |

Each density or efficiency row pools 12 runs with mortality and reproduction enabled. With reproduction off, every setting still ends with 48 deaths and 0 survivors on both landscapes. Mean extinction with reproduction off is day 182.9, 195.5 and 207.8 on 96 m, and day 288.1, 300.9 and 322.8 on 192 m, at 13.18, 26.36 and 52.72 MJ/kg. At efficiencies 0.35, 0.7 and 1.0 it is day 195.5, 195.5 and 195.5 on 96 m, and day 302.0, 300.9 and 301.8 on 192 m. Across all 240 runs, year-2 survivors, maturations and second-generation births remain 0. The latest extinction is day 749, still inside the two-year window that ends on day 790.

The lower 13.18 MJ/kg density shrinks the tissue pool to the same 244 MJ as the earlier 5% reserve. On 192 m with reproduction it leaves one animal alive at day 425, in weather 0 seed 0, and that herd ends on day 716. The two late juveniles that survive the first year at the default density, in weather 0 seed 1 and weather 1 seed 1, die on day 320. Mean extinction on 192 m with reproduction falls from day 396 to day 354.

The higher 52.72 MJ/kg density leaves one animal alive at day 425 on 96 m, in weather 1 seed 0. That herd ends on day 692. On 192 m with reproduction it leaves three year-1 survivors, in weather 0 seed 1, weather 2 seed 0 and weather 3 seed 1. Those herds end on days 711, 737 and 725. Weather 1 seed 1 then ends on day 360. Mean extinction on 192 m with reproduction rises from day 396 to day 442.

The lower 0.35 efficiency leaves one animal alive at day 425 on 96 m, in weather 3 seed 1. That herd ends on day 700. On 192 m with reproduction it leaves three year-1 survivors, in weather 1 seed 0, weather 3 seed 0 and weather 3 seed 1. Those herds end on days 712, 749 and 699. Weather 0 seed 1 and weather 1 seed 1 then end on days 334 and 353. Mean extinction on 192 m with reproduction rises from day 396 to day 432. A slower rebuild therefore keeps some depleted grazers alive longer without restoring a reachable maintenance meal.

The higher 1.0 efficiency leaves the same birth and death counts as the default on 96 m, and brings 192 m mean extinction forward from day 396 to day 382. Year-1 survivors on 192 m remain 2, in weather 1 seed 0 and weather 2 seed 1, ending on days 714 and 700. Weather 0 seed 1 and weather 1 seed 1 then end on days 350 and 309. Faster tissue recovery therefore does not keep a herd alive for two years.

A change in tissue energy density or storage efficiency is therefore not sufficient for seasonal self-regulation under the current lifecycle rules. The 26.36 MJ/kg density and 0.7 efficiency remain experimental choices. The 16 m default, intake ceiling, tissue reserve, 12 MJ/kg growth cost, 1.4 appetite multiplier, 20% newborn scale, 0.5 kg/day growth cap, 10 g/m² residual, default shoot-growth rates, 60-day breeding window and 14-day starvation rule stay unchanged. The [plant-rate check](PlantRates.md) later found that half, default and double water demand, stress loss and reserve allocation still leave every two-year herd extinct. The [field calibration](FieldCalibration.md) later found that the female stocking estimates match the reference grazer, while newborn mass, the growth cap and the Hatfield harvests do not match the retrieved field quantities. The kept defaults stay.

Regenerate the [run summaries](tissue_energy.csv) with `python3 -m landscape.tissue_energy`.
