# Version 0.2 · Juvenile appetite-multiplier sensitivity

Removing the juvenile appetite bonus leaves three juveniles alive at the end of the two-year window. It does not produce a maturation or a second-generation birth. The 1.4 default stays in place.

The [two-year lifecycle sweep](Multiyear.md) was repeated with the juvenile intake ceiling at 1.0, 1.4 and 1.8 times the adult ceiling per kg. Those multipliers are the adult ceiling, the experimental default that is 40% higher while a juvenile grows, and a ceiling that is 80% higher. Vision and travel stayed at 16 m. Starvation stayed at 14 days. Reproduction was compared on and off. Intake, tissue reserves, growth cost and the travel buffer were unchanged. The 1.4 rows reproduce the published multiyear census.

| Width | Appetite multiplier | Births | Deaths | Maturations | Survivors after year 1 | Survivors after year 2 | Mean extinction day |
|---|---:|---:|---:|---:|---:|---:|---:|
| 96 m | 1.0 | 7 | 55 | 0 | 2 | 0 | 294.6 |
| 96 m | 1.4 | 7 | 55 | 0 | 0 | 0 | 246.4 |
| 96 m | 1.8 | 7 | 55 | 0 | 0 | 0 | 238.7 |
| 192 m | 1.0 | 45 | 90 | 0 | 7 | 3 | 479.9 |
| 192 m | 1.4 | 46 | 94 | 0 | 2 | 0 | 395.7 |
| 192 m | 1.8 | 48 | 96 | 0 | 1 | 0 | 344.9 |

Each row pools 12 runs with mortality and reproduction enabled. The 192 m mean at multiplier 1.0 covers the 9 herds that still go extinct. With reproduction off, every multiplier still ends with 48 deaths and 0 survivors on both landscapes, and mean extinction stays at day 195.5 on 96 m and day 300.9 on 192 m. Across all 144 runs, maturations and second-generation births remain 0. Year-2 survivors are 3, all at multiplier 1.0. The latest extinction is day 766, still inside the two-year window that ends on day 790.

The adult ceiling changes which juveniles remain. On 96 m with reproduction, multiplier 1.0 leaves one juvenile alive at day 365 in weather 1 seed 0 and weather 1 seed 1. Those herds end on days 644 and 709. On 192 m with reproduction, multiplier 1.0 leaves 7 animals alive at day 365. Three of those herds still hold one juvenile at day 790: weather 0 seed 0, weather 1 seed 1 and weather 2 seed 1. Each survivor was born on day 120. Their reference masses at day 790 are 52.6 kg, 50.5 kg and 68.9 kg, short of the 185 kg adult target. Weather 2 seed 1 then holds empty liquid and tissue stores.

The higher 1.8 multiplier raises 192 m births from 46 to 48 and brings mean extinction forward to day 345. The two late juveniles that survive the first year at 1.4, in weather 0 seed 1 and weather 1 seed 1, die on days 340 and 322. A higher juvenile ceiling therefore increases early intake without leaving a surviving herd.

Removing the juvenile appetite bonus is therefore not sufficient for seasonal self-regulation under the current lifecycle rules. The three remaining animals are still juveniles and have not matured. The 1.4 multiplier remains an experimental choice. The 16 m default, intake ceiling, tissue reserve, 12 MJ/kg growth cost and 14-day starvation rule stay unchanged. The [appetite-survivor diagnosis](AppetiteSurvivors.md) later found that those three juveniles persist as lone animals, and that the 1.0 ceiling cannot mature a juvenile before day 790.

Regenerate the [run summaries](juvenile_appetite.csv) with `python3 -m landscape.juvenile_appetite`.
