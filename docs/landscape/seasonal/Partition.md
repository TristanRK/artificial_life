# 2C.5l · Where did the water go?

The [previous replay](Environment.md) reproduced the direction of deep drying but underestimated storage. The first simulated day already shows a large discrepancy. Investigate the drainage law and initial storage before adjusting plant demand.

## First day after initialisation

Silt is a diagnostic example. Values are mm of water in or crossing the 20–100 cm layer. Positive change means wetter.

| May 2 | Rain | Recharge | Drainage | Root uptake | Simulated change | Probe change |
|---|---:|---:|---:|---:|---:|---:|
| 2022 | 36.4 | 37.74 | 130.18 | 0.24 | −92.68 | +8.55 |
| 2023 | 0 | 12.12 | 141.36 | 0.54 | −129.78 | −3.65 |

Model changes are opening to closing. Probe changes compare consecutive daily averages. They indicate scale and direction only. The probes estimate storage, with no independent measurements of drainage or uptake. The 2023 initial deep estimate exceeds silt saturation by 3.3 mm, removed before stepping.

In landscape/soil.py the lower reservoir drains water above field capacity exponentially. Its excess water half-life in days is ln(2) × 800 × (saturation − field capacity) / saturated conductivity in mm/day. This gives 3.0, 5.1 and 18.3 hours for loamy sand, silt and silty clay. Silt begins well above its assumed 32% field capacity both years. The algorithm releases much of that excess immediately. The observations alone cannot distinguish an incorrect retention threshold from a rapidly draining reservoir, probe bias, incoming subsurface flow or an unrepresentative initial state.

## Two seasons

May 1 sets storage, then 152 days run without resetting. Each row reports baseline absolute moisture error in volume percentage points and the number of daily estimates beyond the model's wilting-to-saturation bounds. The last column repeats deep error after reducing log conductivity by one texture-specific standard deviation. These generic profiles have no confirmed site match.

| Year | Profile | Upper outside | Deep outside | Upper MAE | Deep MAE | Slower deep MAE |
|---|---|---:|---:|---:|---:|---:|
| 2022 | Loamy sand | 15/150 | 57/152 | 16.21 | 25.33 | 25.43 |
| 2022 | Silt | 13/150 | 0/152 | 5.22 | 11.72 | 11.61 |
| 2022 | Silty clay | 92/150 | 0/152 | 6.85 | 7.74 | 7.72 |
| 2023 | Loamy sand | 14/104 | 73/89 | 23.21 | 30.35 | 30.79 |
| 2023 | Silt | 0/104 | 14/89 | 9.62 | 14.19 | 14.35 |
| 2023 | Silty clay | 13/104 | 34/89 | 6.30 | 13.00 | 12.59 |

Reducing conductivity changes infiltration as well as drainage. In 2022 silt, drainage falls from 282.6 to 246.3 mm but runoff rises from 18.7 to 54.3 mm. This coupled change gives little improvement. The one-hour storm assumption also affects infiltration.

## Rain-free periods

For each uninterrupted run of at least five zero-rain days, subtract the final daily mean from the first. Sum these net losses across spells with valid endpoints in each layer. Internal gaps do not affect endpoint differences. Silt results in mm follow.

| Year | Layer | Spells | Probe loss | Model loss |
|---|---|---:|---:|---:|
| 2022 | Upper | 6 | 62.8 | 67.5 |
| 2022 | Deep | 8 | 198.1 | 120.5 |
| 2023 | Upper | 5 | 93.6 | 111.5 |
| 2023 | Deep | 3 | 109.8 | 35.3 |

The simulated deep layer starts dry after the initial drainage pulse and loses less water over these spells. The upper layer loses more. Storage change combines redistribution and biological losses. We cannot uniquely estimate evaporation or root extraction from these differences. Over the entire 2023 replay silt evaporation, upper uptake and deep uptake total 202.9, 158.4 and 202.7 mm respectively. These are simulated quantities.

## Reproduction and limitations

Run `python3 -m landscape.partition` offline. [Daily balances](partition_daily.csv), [season totals](partition.csv) and [dry spells](partition_spells.csv) use soil indices 0–2 in table order. Each step checks upper and lower conservation separately. Plant rules and daily reference demand follow the previous experiment.

The [2023 check](stillwater_2023.csv) uses NOAA USCRN Stillwater 2 W [daily data](https://www.ncei.noaa.gov/pub/data/uscrn/products/daily01/2023/CRND0103-2023-OK_Stillwater_2_W.txt) and [wind](https://www.ncei.noaa.gov/pub/data/uscrn/products/subhourly01/2023/CRNS0101-05-2023-OK_Stillwater_2_W.txt). To rebuild, pass both local paths to landscape.field_weather.stillwater with year=2023 and save the resulting list with write('stillwater_2023.csv', rows). July 22 uses the reported midpoint for missing mean temperature. Demand already uses the extremes. Missing probes reduce coverage, especially at depth. This is a second season at the same site with no parameter fitting. Reserve another season for future model changes.

Next isolate subsurface drainage from surface infiltration, compare wet-period recession rates after spin-up and seek independent depth-specific retention measurements. Keep the existing model as the control.
