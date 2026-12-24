# Version 0.2 · Shoot-growth sensitivity

Halving shoot growth removes every birth on the 96 m landscape and brings extinction forward. Doubling shoot growth raises births, leaves more juveniles alive at day 425, and produces the first two seasonal maturations. Neither rate keeps a herd alive for two years or produces a second-generation birth. The default rates stay in place.

The [two-year lifecycle sweep](Multiyear.md) was repeated with shoot growth at half the default, the default itself, and twice the default. On this density landscape the default rates are 3.0 g/mm for the fast strategy and 2.5 g/mm for the saver strategy. The tested rates are therefore 1.5 and 1.25, 3.0 and 2.5, and 6.0 and 5.0 g/mm. Vision and travel stayed at 16 m. Starvation stayed at 14 days. Residual stayed at 10 g/m². Reproduction was compared on and off. Intake, tissue reserves, growth cost, the juvenile appetite multiplier, newborn scale, the 0.5 kg/day growth cap and the travel buffer were unchanged. The default rows reproduce the published multiyear census.

| Width | Shoot growth | Births | Deaths | Maturations | Survivors after year 1 | Survivors after year 2 | Mean extinction day |
|---|---|---:|---:|---:|---:|---:|---:|
| 96 m | half | 0 | 48 | 0 | 0 | 0 | 145.0 |
| 96 m | default | 7 | 55 | 0 | 0 | 0 | 246.4 |
| 96 m | double | 37 | 85 | 0 | 4 | 0 | 407.1 |
| 192 m | half | 8 | 56 | 0 | 0 | 0 | 242.8 |
| 192 m | default | 46 | 94 | 0 | 2 | 0 | 395.7 |
| 192 m | double | 79 | 127 | 2 | 4 | 0 | 434.4 |

Each row pools 12 runs with mortality and reproduction enabled. With reproduction off, every rate still ends with 48 deaths and 0 survivors on both landscapes. Mean extinction with reproduction off is day 145.0, 195.5 and 257.8 on 96 m, and day 225.0, 300.9 and 324.4 on 192 m, at half, default and double growth. Across all 144 runs, year-2 survivors and second-generation births remain 0. Maturations are 2, both at double growth. The latest extinction is day 742, still inside the two-year window that ends on day 790.

Half growth leaves no animal alive at day 425. On 96 m with reproduction it produces no birth, and every herd is gone by day 154. On 192 m with reproduction it reduces births from 46 to 8, and every herd is gone by day 283.

Double growth leaves eight juveniles alive at day 425: four on 96 m and four on 192 m. Two of those 192 m juveniles mature, weather 2 seed 1 birth-3 on day 639 and weather 5 seed 0 birth-7 on day 692. Both then live 59 and 50 days, short of the 60-day breeding-condition rule, and die of starvation on days 698 and 742. No second-generation birth occurs. The other six year-1 juveniles also die before day 790.

A change in shoot growth is therefore not sufficient for seasonal self-regulation under the current lifecycle rules. Whether the default rates or twice those rates should remain is a judgment call: double growth is the first tested setting that produces a seasonal maturation, while the default rates keep the published baseline and still leave every two-year herd extinct. The default rates remain an experimental choice. The 16 m default, intake ceiling, tissue reserve, 12 MJ/kg growth cost, 1.4 appetite multiplier, 20% newborn scale, 0.5 kg/day growth cap, 10 g/m² residual and 14-day starvation rule stay unchanged. The [doubled-growth adult diagnosis](DoubledGrowthAdults.md) later found that those two adults hold breeding condition for only 12 and 10 days, then starve with meals outside 16 m. The [breeding-window check](BreedingWindow.md) later found that windows of 30, 60 and 120 days still leave every two-year herd extinct. The [tissue-energy check](TissueEnergy.md) later found that tissue densities of 13.18, 26.36 and 52.72 MJ/kg and storage efficiencies of 0.35, 0.7 and 1.0 still leave every two-year herd extinct. The [plant-rate check](PlantRates.md) later found that half, default and double water demand, stress loss and reserve allocation still leave every two-year herd extinct. The [field calibration](FieldCalibration.md) later found that the female stocking estimates match the reference grazer, while newborn mass, the growth cap and the Hatfield harvests do not match the retrieved field quantities. The kept defaults stay.

Regenerate the [run summaries](shoot_growth.csv) with `python3 -m landscape.shoot_growth`.
