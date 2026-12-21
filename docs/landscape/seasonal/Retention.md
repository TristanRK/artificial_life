# Phase 2C.5m · Soil retention and redistribution

Keep the application control. Slowing initial drainage alone does not reliably improve seasonal deep moisture. Bidirectional flow improves upper-layer estimates in all six comparisons with the control, but deep silt errors grow in both seasons.

![Differences from control by soil, year and layer](retention.png)

Sand and clay abbreviate loamy sand and silty clay. Values rounded to one decimal can hide small changes. These are alternative assumptions for one station, not independent sites.

## Results

Mean absolute error in volumetric water percentage points, equally averaged across three assumed profiles. Each pair gives upper / lower error. See [all runs](retention.csv) for per-profile scores, valid counts, flux totals and initial clipping.

| Flow rule | 2022 | 2023 |
|---|---:|---:|
| Control | 9.43 / 14.93 | 13.05 / 19.18 |
| Bottom only | 9.45 / 14.05 | 13.05 / 18.72 |
| Gravity | 7.04 / 15.02 | 9.75 / 20.07 |
| Downward | 7.83 / 14.55 | 10.36 / 19.68 |
| Bidirectional | 7.48 / 14.93 | 9.62 / 20.42 |

With silt, bidirectional flow cuts first-day drainage from 130.2 to 57.1 mm in 2022 and 141.4 to 70.3 mm in 2023. Deep MAE grows from 11.72 to 15.09 and 14.19 to 20.89 points respectively. The earlier [partition audit](Partition.md) identified a large opening pulse. This test shows why the full season matters.

Only the downward and bidirectional pair isolates permission for upward transfer. Allowing it reduces average upper error by 0.35 and 0.74 points and increases deep error by 0.38 and 0.75 points. Mean summed upward transfer on days of net upward flow is 29.2 and 24.4 mm. Within-day reversals can cancel. These are simulated fluxes without independent flux measurements.

## Experimental design

Use the same Stillwater 2022 and 2023 [weather and probe protocols](Environment.md), initial clipping, plants and one-hour storms. Reserve May–September 2024 at Stillwater 2 W for future evaluation, subject to data availability. No 2024 observations were examined. Both earlier seasons informed development.

All runs retain the surface entry law and its conductivity parameter. Actual entry can change with pore space. The control retains both linear reservoirs. Bottom only replaces deep drainage with unit-gradient free drainage K(lower), retaining the original upper transfer. Other candidates use that same bottom flux plus a new interlayer law.

[Rosetta manual, pages 3–5](https://cales.arizona.edu/research/rosetta/download/rosetta.pdf) provides the van Genuchten–Mualem framework and class means. Use the existing [texture inputs](H04b6.md), residual fractions 0.049, 0.050, 0.111 and log10(n) 0.242, 0.225, 0.121 in profile order. Choose saturated conductivity as the matching point and 0.5 for pore connectivity. These are generic assumptions. No site fitting was performed.

- Effective saturation S = (θ − θr)/(θs − θr), m = 1 − 1/n.
- Positive suction h = (S^(−1/m) − 1)^(1/n)/α in mm.
- K = Ks √S [1 − (1 − S^(1/m))^m]^2 in mm/day.
- Interlayer conductivity is the distance-weighted harmonic mean across 100 and 400 mm half layers. Gravity uses unit gradient. Bidirectional uses 1 + (h_lower − h_upper)/500. Downward clips negative gradients to zero.
- Explicit steps use opening heads, remove bottom drainage first and constrain transfer to available water and receiving space. Wilting remains the storage floor. This two-layer approximation omits groundwater supply and fine vertical gradients.

The 900 and 300 second internal step caps apply to experimental redistribution only. Rain coupling can impose smaller steps. The unchanged control is repeated for comparison. Maximum absolute difference in layer MAE across resolutions was below 0.006 percentage points. Each run checked daily mass balance in each layer.

## Reproduce

```sh
python3 -m landscape.retention
MPLCONFIGDIR=/tmp/retention-plot python3 -m landscape.retention_plot
python3 -m unittest discover -s tests
```

Next compare wet-period recession after a weather-driven warm-up, constrain soil properties by depth and test the lower boundary before choosing a candidate. Keep the reserved season separate until those decisions are fixed.
