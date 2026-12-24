# Version 0.2 · Appetite-1.0 survivors after day 790

None of the three juveniles matures. All three die of starvation: weather 2 seed 1 on day 800, weather 0 seed 0 on day 1111, and weather 1 seed 1 on day 1125. The 1.4 default stays in place.

The check continues the three [appetite-survivor](AppetiteSurvivors.md) runs past day 790: weather 0 seed 0, weather 1 seed 1 and weather 2 seed 1, on the 192 m landscape, with multiplier 1.0. Each run continues until that juvenile dies or matures. Vision and travel stayed at 16 m. Starvation stayed at 14 days. Growth cost stayed at 12 MJ/kg. Reproduction stayed on.

| Weather | Seed | Juvenile | Day 790 mass | Peak mass | Growth after day 790 | First floor | Floor meal | Death day | Matured |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| 0 | 0 | birth-2 | 52.6 kg | 65.9 kg | 13.3 kg | 1098 | 64 m | 1111 | no |
| 1 | 1 | birth-1 | 50.5 kg | 65.4 kg | 14.9 kg | 1112 | 25 m | 1125 | no |
| 2 | 1 | birth-2 | 68.9 kg | 68.9 kg | 0.0 kg | 787 | 41 m | 800 | no |

Weather 2 seed 1 is already at the tissue floor on day 787, with empty stores at day 790. It grows nothing after day 790 and dies on day 800. During that starvation window the nearest adult meal stays at least 33 m away, outside the 16 m range.

The other two survivors continue through the rest of the third wet season and the third dry season. Weather 0 seed 0 grows 8.3 kg from day 790 to day 909 and 5.0 kg in the third dry season. Weather 1 seed 1 grows 5.3 kg and 9.7 kg over those same intervals. Adult-sized meals remain on the landscape through both intervals. Peak reference mass is 65.9 kg and 65.4 kg, still short of the 185 kg adult target.

Both later animals then reach the tissue floor at the opening of the fourth wet season, on days 1098 and 1112. At those dawns the landscape still holds two adult meals. The nearest meal is 64 m and 25 m away. During the following 14-day starvation window no meal enters 16 m. Neither animal recovers 90% tissue. Both die with empty stores. No birth occurs after day 790.

A longer follow-up therefore removes the three 1.0 survivors without producing a maturation or a second-generation birth. Extra calendar time lets two of them grow further, then the same forage-access collapse ends them. The 1.4 multiplier remains an experimental choice. The 16 m default, intake ceiling, tissue reserve, 12 MJ/kg growth cost and 14-day starvation rule stay unchanged. The [newborn-scale check](NewbornScale.md) later found that scales of 10%, 20% and 40% still leave every two-year herd extinct. The [growth-cap check](GrowthCap.md) later found that caps of 0.25, 0.5 and 1.0 kg/day still leave every two-year herd extinct. The [residual-biomass check](ResidualBiomass.md) later found that floors of 5, 10 and 20 g/m² still leave every two-year herd extinct. The [residual-juvenile diagnosis](ResidualJuveniles.md) later found that the three 20 g/m² juveniles survive the first dry season as lone animals and then starve in the second dry season. The [shoot-growth check](ShootGrowth.md) later found that half, default and double rates still leave every two-year herd extinct. The [doubled-growth adult diagnosis](DoubledGrowthAdults.md) later found that the two doubled-growth adults hold breeding condition for only 12 and 10 days, then starve with meals outside 16 m. The [breeding-window check](BreedingWindow.md) later found that windows of 30, 60 and 120 days still leave every two-year herd extinct. The [tissue-energy check](TissueEnergy.md) later found that tissue densities of 13.18, 26.36 and 52.72 MJ/kg and storage efficiencies of 0.35, 0.7 and 1.0 still leave every two-year herd extinct. The [plant-rate check](PlantRates.md) later found that half, default and double water demand, stress loss and reserve allocation still leave every two-year herd extinct. The [field calibration](FieldCalibration.md) later found that the female stocking estimates match the reference grazer, while newborn mass, the growth cap and the Hatfield harvests do not match the retrieved field quantities. The kept defaults stay.

Regenerate the [follow-up summaries](appetite_follow.csv) with `python3 -m landscape.appetite_follow`.
