# 2C.5s · Production, allocation and turnover

Peak standing biomass divided by whole-season water use obscures both timing and tissue replacement. The earlier [demand comparison](PlantDemand.md) understated production per unit water when interpreted as a measure of new tissue. Large losses after the peak explain why standing biomass falls while plants continue growing.

![Shoot trajectories and separate budgets through and after the peak](turnover.png)

## Daily mass accounting

Replayed the original surface, restricted drainage and live vegetation from the [Stillwater study](SiteValidation.md). Every day the audit checks each functional group's shoots, reserves, buds and litter against fluxes. Mass is in model g/m². Water is in mm. The observations evaluate moisture only at Stillwater.

| Flow or stock | May 2–Sep 30 2020 | Jun 4–Sep 30 2024 |
|---|---:|---:|
| Opening shoots | 50.00 | 50.00 |
| Gross growth | 481.08 | 353.59 |
| To reserves | 48.12 | 40.95 |
| To dormant buds | 0 | 0 |
| New shoot production | 432.96 | 312.64 |
| Reserve release to shoots | 0 | 1.80 |
| Routine shoot loss | 171.70 | 103.56 |
| Stress shoot loss | 228.41 | 229.55 |
| Closing shoots | 82.85 | 31.33 |
| Reserve maintenance | 18.24 | 14.28 |

Maintenance draws from reserves. Shoot losses become litter. Buds begin at their cap and survive both runs, so the 5% potential allocation never activates. No extinction write-offs occurred. The model represents maintenance through a dormant-tissue charge and has no separate shoot or root respiration budget. Water stress is the unmet fraction of group demand. The diagnostic separates daily routine loss of 0.8% of shoots from up to 4.5% additional stress loss.

## Matched windows

Use opening to closing shoot change over the days contributing water. New shoot production excludes reserve releases and precedes litter losses. T denotes uptake as a transpiration proxy and ET adds soil evaporation. Ratios in g/kg are numerically g/m²/mm.

| Period | T | ET | New shoots/T | New shoots/ET | Net shoots/ET |
|---|---:|---:|---:|---:|---:|
| 2020 through Jul 19 | 213.15 | 369.47 | 1.39 | 0.80 | 0.49 |
| 2020 after peak | 106.06 | 190.43 | 1.29 | 0.72 | −0.78 |
| 2020 full | 319.20 | 559.90 | 1.36 | 0.77 | 0.06 |
| 2024 through Aug 19 | 185.59 | 331.76 | 1.54 | 0.86 | 0.37 |
| 2024 after peak | 18.75 | 47.83 | 1.39 | 0.54 | −2.98 |
| 2024 full | 204.33 | 379.60 | 1.53 | 0.82 | −0.05 |

[Stillwater switchgrass measurements](https://hero.epa.gov/reference/5044004/) report 1.2–2.8 g/kg based on transpiration and 0.8–2.1 based on ET. Model new shoot production per uptake lies inside this range, but new tissue includes material subsequently lost. Harvestable yield is a different numerator. Crop, dates and management differ and the model omits rainfall interception. These comparisons cannot establish that physiological efficiency is correct.

## One change at a time

| Intervention | Peak shoots 2020 / 2024 | Final shoots 2020 / 2024 |
|---|---:|---:|
| Baseline | 231 / 174 | 83 / 31 |
| Efficiency +25% | 273 / 199 | 103 / 35 |
| Reserve fraction 20% → 10% | 231 / 173 | 81 / 31 |
| No maintenance | 236 / 178 | 88 / 33 |
| Half both shoot losses | 269 / 217 | 166 / 96 |
| Half stress loss | 240 / 196 | 132 / 75 |
| No stress loss | 259 / 232 | 217 / 183 |
| Capacity 400 → 800 | 316 / 209 | 113 / 38 |
| No capacity penalty | 454 / 260 | 168 / 47 |

The growth multiplier declines linearly from one to zero as total shoots approach capacity. Without that penalty the same observed model uptake would support 798.0 and 510.8 g/m² gross growth at the assumed 2.5 g/kg conversion rate. Actual gross growth was 40% and 31% lower. Removing the multiplier in a coupled replay also changes subsequent water use. These extremes diagnose sensitivity. They are not calibrated replacements.

After peak, stress accounts for 197.22 of 285.53 g/m² shoot losses in 2020 and 139.20 of 170.61 in 2024. Halving it leaves deep moisture MAE almost unchanged at 13.50 and 9.72 percentage points. Retaining shoots alone cannot resolve the moisture deficit.

## Harvest comparison

Repeat the [Hatfield daily weather benchmark](Environment.md) for the native plant rule with five settings. Each uses 64 histories and 128 harvests. The [field study](https://doi.org/10.3390/agronomy10111807) pools rest periods, so follow the earlier 70 and 90 day averaging and median across soil and retention assumptions. All 16 baseline means and ranges reproduce the previous comparison. These field data were previously examined. There is no independent holdout here.

| Setting | All harvest MAE | Spring | Summer | Relative drought loss MAE (points) |
|---|---:|---:|---:|---:|
| Baseline | 64.22 | 24.17 | 104.28 | 25.12 |
| Half stress loss | 57.63 | 25.74 | 89.53 | 22.96 |
| No stress loss | 49.89 | 37.75 | 62.04 | 20.42 |
| Double capacity | 63.83 | 27.53 | 100.12 | 26.12 |
| No capacity penalty | 63.07 | 32.40 | 93.73 | 27.94 |

Errors are g/m² per harvest except the last column. Every intervention improves summer and worsens spring. Keep defaults. Next test whether a short unmet water demand should immediately shed shoots at the same rate as sustained drought. Compare loss and recovery after brief and prolonged dry spells before selecting a response.

## Reproduction

Run these modules from the repository root using the existing data.

```sh
python3 -m landscape.turnover
python3 -m landscape.turnover_field
python3 -m landscape.turnover_plot
python3 -m unittest discover -s tests
```

Outputs include [daily pool balances](turnover_daily.csv), [matched windows](turnover_windows.csv), [treatment scores](turnover_scores.csv) and [field comparisons](turnover_field.csv). Each treatment uses its own first maximum closing shoot mass for the split. Compare full windows for equal dates across treatments.
