# Version 0.2 · Plant-rate sensitivity

Halving water demand removes every birth on the 96 m landscape and brings extinction forward. Doubling demand raises births and still leaves every herd extinct before the second year opens. Lower stress loss and higher reserve allocation delay some extinctions. None of the tested rates keeps a herd alive for two years, produces a maturation, or produces a second-generation birth. The default demand, stress-loss and reserve-allocation rates stay in place.

The [two-year lifecycle sweep](Multiyear.md) was repeated as three one-factor checks of the density plant rates other than shoot growth. Water demand was set to half, default and twice the default. The default demand coefficients are 0.8 for the fast strategy and 0.6 for the saver strategy. Stress loss was set to half, default and twice the default. The default stress-loss rates are 0.060 and 0.009. Reserve allocation was set to half, default and twice the default. The default reserve allocations are 0.12 and 0.32. Shoot growth stayed at the default rates. Root shares stayed at the published values. Vision and travel stayed at 16 m. Starvation stayed at 14 days. Residual stayed at 10 g/m². The breeding window stayed at 60 days. Tissue energy density stayed at 26.36 MJ/kg. Storage efficiency stayed at 0.7. Reproduction was compared on and off. Intake, growth cost, the juvenile appetite multiplier, newborn scale, the 0.5 kg/day growth cap and the travel buffer were unchanged. The default rows reproduce the published multiyear census.

| Width | Rate | Births | Deaths | Maturations | Survivors after year 1 | Survivors after year 2 | Mean extinction day |
|---|---|---:|---:|---:|---:|---:|---:|
| 96 m | default | 7 | 55 | 0 | 0 | 0 | 246.4 |
| 96 m | demand half | 0 | 48 | 0 | 0 | 0 | 144.2 |
| 96 m | demand double | 53 | 101 | 0 | 0 | 0 | 249.9 |
| 96 m | stress half | 19 | 67 | 0 | 0 | 0 | 245.0 |
| 96 m | stress double | 2 | 50 | 0 | 0 | 0 | 193.2 |
| 96 m | storage half | 9 | 57 | 0 | 0 | 0 | 229.2 |
| 96 m | storage double | 9 | 57 | 0 | 1 | 0 | 287.8 |
| 192 m | default | 46 | 94 | 0 | 2 | 0 | 395.7 |
| 192 m | demand half | 4 | 52 | 0 | 0 | 0 | 271.8 |
| 192 m | demand double | 80 | 128 | 0 | 0 | 0 | 307.2 |
| 192 m | stress half | 66 | 114 | 0 | 1 | 0 | 371.9 |
| 192 m | stress double | 34 | 82 | 0 | 0 | 0 | 312.5 |
| 192 m | storage half | 48 | 96 | 0 | 1 | 0 | 357.1 |
| 192 m | storage double | 47 | 95 | 0 | 1 | 0 | 368.8 |

Each row pools 12 runs with mortality and reproduction enabled. With reproduction off, every rate still ends with 48 deaths and 0 survivors on both landscapes. Mean extinction with reproduction off is day 195.5, 144.2, 249.8, 209.6, 170.2, 190.6 and 190.8 on 96 m, and day 300.9, 242.8, 285.3, 311.3, 276.8, 299.1 and 300.3 on 192 m, at the default rates, half and double demand, half and double stress loss, and half and double reserve allocation. Across all 336 runs, year-2 survivors, maturations and second-generation births remain 0. The latest extinction is day 716, still inside the two-year window that ends on day 790.

Half demand leaves no animal alive at day 425. On 96 m it produces no birth, and every herd is gone by day 154. On 192 m with reproduction it reduces births from 46 to 4, and every herd is gone by day 371. The two late juveniles that survive the first year at the default rates, in weather 0 seed 1 and weather 1 seed 1, die on days 244 and 262.

Double demand raises births from 7 to 53 on 96 m and from 46 to 80 on 192 m. It leaves no year-1 survivor on either landscape. Every 192 m herd with reproduction is gone by day 332. The two default late juveniles die on days 313 and 304. Extra wet-season forage therefore supports more births without keeping a herd alive.

Half stress loss raises 96 m births from 7 to 19 and 192 m births from 46 to 66. On 192 m with reproduction it leaves one animal alive at day 425, in weather 1 seed 0. That herd ends on day 689. The two default late juveniles die on days 365 and 381. Double stress loss reduces births and leaves no year-1 survivor. Every 192 m herd with reproduction is gone by day 349.

Half reserve allocation leaves one 192 m animal alive at day 425, in weather 2 seed 0. That herd ends on day 712. Double reserve allocation leaves one 96 m animal alive at day 425, in weather 3 seed 1, ending on day 605, and one 192 m animal, in weather 3 seed 0, ending on day 709. The two default late juveniles die before day 425 at both storage scales. Changing how much growth is banked as reserve therefore changes which juveniles remain without keeping a herd alive for two years.

A change in water demand, stress loss or reserve allocation is therefore not sufficient for seasonal self-regulation under the current lifecycle rules. The default plant rates remain experimental choices. The 16 m default, intake ceiling, tissue reserve, 12 MJ/kg growth cost, 1.4 appetite multiplier, 20% newborn scale, 0.5 kg/day growth cap, 10 g/m² residual, default shoot-growth rates, 60-day breeding window, 26.36 MJ/kg tissue density, 0.7 storage efficiency and 14-day starvation rule stay unchanged. The [field calibration](FieldCalibration.md) later found that the female stocking estimates match the reference grazer, while newborn mass, the growth cap and the Hatfield harvests do not match the retrieved field quantities. The kept defaults stay.

Regenerate the [run summaries](plant_rates.csv) with `python3 -m landscape.plant_rates`.
