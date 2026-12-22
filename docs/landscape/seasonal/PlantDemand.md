# 2C.5r · Plant demand and vegetation feedback

Keep the application defaults. The [surface experiment](Drying.md) left more water available to meet existing requests. Changes in the vegetation amplified that effect. Neither water demand nor uptake efficiency is independently calibrated here.

![Uptake decomposition and biomass versus deep error](plant_demand.png)

## Paired histories

Repeat the [Stillwater protocol](SiteValidation.md) on May 2–September 30 2020 and June 4–September 30 2024. Both periods have been examined before. Use the original 20 cm surface and the 10 cm two-stage diagnostic with the same five-cell profile and 150 second cap. Seven vegetation treatments give 28 histories.

| Uptake in mm, original → two-stage | 2020 | 2024 short |
|---|---:|---:|
| Coupled plants | 319.20 → 362.00 | 204.33 → 280.34 |
| Prescribed daily baseline vegetation | 319.20 → 347.66 | 204.33 → 258.91 |
| Constant initial vegetation | 178.89 → 219.53 | 132.25 → 191.11 |

Prescribed runs restore each day's opening plants from the original coupled run, including group composition, canopy and litter. Soil water evolves continuously. The original surface reproduces the control. On the changed surface, the same requests account for 66.5% and 71.8% of the uptake increase. This includes cumulative water redistribution. The remainder (14.34 and 21.43 mm) includes the interaction of changing vegetation with soil. This decomposition depends on using the baseline trajectory as reference. Constant vegetation resets plants to 50 g/m² shoots every day. Neither reset treatment has a closed seasonal biomass budget.

## Demand and stress

Opening shoots B set cover C = 1 − exp(−B/100). Potential uptake is 0.8 × reference demand × C, split by shoot mass and fixed root fractions. Thus 50 and 200 g/m² request 31.5% and 69.2% of reference demand. Baseline 2020 requested 420.96 mm and extracted 319.20. In 2024 it requested 335.51 and extracted 204.33. Unmet requests alone cannot establish excessive demand.

| Coupled treatment, original surface | Deep MAE 2020 / 2024 | Peak shoots 2020 / 2024 (g/m²) |
|---|---:|---:|
| Baseline | 13.51 / 9.73 | 231 / 174 |
| Air dryness | 13.20 / 9.76 | 227 / 176 |
| Soil availability | 12.78 / 9.02 | 206 / 121 |
| Both | 12.48 / 8.92 | 204 / 124 |
| 25% lower request | 11.39 / 9.50 | 217 / 160 |

MAE is in volumetric percentage points. The combined treatment improves upper MAE from 5.48 to 5.40 and 4.48 to 4.23. Deep 2020 persistence was 2.31. The combined treatment still misses that benchmark and reduces peak biomass by 12% and 29%.

- Air dryness uses the [FAO meteorological approximation](https://www.fao.org/4/x0490e/x0490e07.htm) already used for demand. Multiply mean saturation pressure at the daily temperature extremes by one minus fractional mean humidity. Above 1.5 kPa, multiply plant requests by 1.5/VPD. This affects 35 and 75 days. This exploratory stomatal response is additional to weather-driven reference demand.
- Soil limitation scales allocated uptake by the opening store above wilting divided by half the zone's available capacity, capped at one. Thresholds are 17 and 48 mm. Opening storage precedes today's rain, so stress can persist on a wetting day. This test retains unmet demand in the plant stress calculation.
- Lowering requests instead reduces the stress denominator. Neither request treatment reallocates unused demand to evaporation. All thresholds are sensitivity assumptions.

## Biomass and water use

[Yimam, Ochsner and Kakani (2015)](https://doi.org/10.1016/j.agwat.2015.03.018) reported switchgrass biomass efficiencies at Stillwater's Efaw Research Farm of 8–21 kg/ha/mm of evapotranspiration and 12–28 per mm of transpiration. Divide by ten for g/m²/mm, numerically g/kg water.

| Biomass per water (g/kg) | Peak shoots / ET | Peak shoots / uptake |
|---|---:|---:|
| 2020 baseline | 0.41 | 0.72 |
| Short 2024 baseline | 0.46 | 0.85 |
| Nearby managed switchgrass reference | 0.8–2.1 | 1.2–2.8 |

These model ratios fall below the reference. Peak standing shoots include initial biomass, omit turnover and can peak before the end of the water accounting period. Field harvests, site, species and periods differ. Model ET adds evaporation and uptake, omitting interception. Model gross growth including reserve and bud allocation per uptake is 1.51 and 1.73 g/kg. Comparing that directly with harvest efficiency would hide allocation and loss. The growth coefficient of 2.5 is reduced by the standing biomass capacity term. Before changing it, align the biomass and water measurement windows and trace growth into reserves, shoots and mortality.

## Reproduce offline

Run `python3 -m landscape.plant_demand` followed by `python3 -m landscape.demand_plot`. Inspect [scores](plant_demand_scores.csv) and [daily histories](plant_demand_daily.csv). Fluxes are mm, mass is g/m² and cover is fractional. The daily unregulated request uses the current canopy of each run.
