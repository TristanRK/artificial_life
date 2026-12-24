# Version 0.2 · Why the 20 g/m² juveniles remain at day 425 and then die

The three juveniles remain because the 20 g/m² floor lets each one survive the first dry season as the lone animal. They still die because the second dry season repeats the same forage-access collapse: the occupied cell is exhausted, and a maintenance meal stays outside the 16 m range. None matures. The 10 g/m² default stays in place.

The check replays the three [residual-biomass](ResidualBiomass.md) survivors: weather 1 seed 0 birth-1, weather 2 seed 0 birth-1 and weather 2 seed 1 birth-3, on the 192 m landscape, with residual 20 g/m². Vision and travel stayed at 16 m. Starvation stayed at 14 days. Growth cost stayed at 12 MJ/kg. The matched 10 g/m² runs on the same three landscapes provide the default comparison. An ungrazed branch of each landscape provides the forage control.

| Weather | Seed | Juvenile | Birth day | Lone from | Day 425 mass | Peak mass | First floor | Floor meal | Death day | Matched 10 g death |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0 | birth-1 | 120 | 300 | 71.6 kg | 143.5 kg | 668 | 74 m | 681 | 310 |
| 2 | 0 | birth-1 | 120 | 278 | 76.6 kg | 145.1 kg | 691 | 79 m | 704 | 308 |
| 2 | 1 | birth-3 | 181 | 329 | 60.8 kg | 125.5 kg | 678 | 80 m | 691 | not born |

Each survivor is already the only grazer by day 329. On day 425 each still holds more than 99% tissue, and a maintenance meal of its own size lies 8 m away. First-dry-season tissue never falls below 34%, 10% and 25% of capacity, and none of those dry days leaves maintenance unmet. The matched 10 g/m² juveniles on weather 1 seed 0 and weather 2 seed 0 reach the tissue floor on days 297 and 295, with the nearest meal 154 m and 24 m away, and die on days 310 and 308. Weather 2 seed 1 produces no birth-3 at 10 g/m².

The second wet season then funds further growth. Weather 1 seed 0 and weather 2 seed 0 each add about 45 kg from day 425 to day 545. Weather 2 seed 1 adds 27 kg in that wet window and 37 kg in the second dry season. Peak reference mass is 143.5 kg, 145.1 kg and 125.5 kg, short of the 185 kg adult target. Each animal lived 561, 584 and 510 days, longer than the 347-day replenished-forage maturation time, and still did not mature.

The second dry season ends that growth. The tissue floor falls on days 668, 691 and 678. At those dawns the occupied cell holds 0.00 kg, 0.01 kg and 0.01 kg of edible forage. The grazed landscape still holds 133 kg, 80 kg and 223 kg of edible forage, against 265 kg, 215 kg and 305 kg on the ungrazed branch. Five, five and twenty cells still hold a meal of the juvenile's own size. The nearest of those meals is 74 m, 79 m and 80 m away. During the following 14-day starvation window the nearest meal stays at least 72 m, 79 m and 80 m away. None of the three recovers 90% tissue. All three die of starvation with empty liquid and tissue stores.

The 20 g/m² floor therefore delays the collapse by one dry season. It does not keep a reachable meal available long enough for maturation or for recovery after depletion. The 10 g/m² floor remains an experimental choice. The 16 m default, intake ceiling, tissue reserve, 12 MJ/kg growth cost, 1.4 appetite multiplier, 20% newborn scale, 0.5 kg/day growth cap and 14-day starvation rule stay unchanged. The [shoot-growth check](ShootGrowth.md) later found that half, default and double rates still leave every two-year herd extinct. Double growth produces two maturations and no second-generation birth. The [doubled-growth adult diagnosis](DoubledGrowthAdults.md) later found that those two adults hold breeding condition for only 12 and 10 days, then starve with meals outside 16 m. The [breeding-window check](BreedingWindow.md) later found that windows of 30, 60 and 120 days still leave every two-year herd extinct. The [tissue-energy check](TissueEnergy.md) later found that tissue densities of 13.18, 26.36 and 52.72 MJ/kg and storage efficiencies of 0.35, 0.7 and 1.0 still leave every two-year herd extinct.

Regenerate the [survivor summaries](residual_juveniles.csv) with `python3 -m landscape.residual_juveniles`.
