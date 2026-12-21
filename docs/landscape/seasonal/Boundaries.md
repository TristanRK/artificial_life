# 2C.5n · Soil depth, starting water and the lower boundary

Keep the control in the application. Restricted drainage consistently reduces deep error. Independent evidence about the subsoil and water table is needed before choosing a boundary.

![Upper and lower moisture error by subsoil and year](boundaries.png)

Results use the 150 second cap. Each row averages mean absolute errors in volumetric percentage points equally across the other factors. The chart averages over both initialisations and both resolutions. Repeated scenarios share observations.

| Assumption | Upper | Lower |
|---|---:|---:|
| Free drainage | 4.58 | 20.49 |
| Restricted drainage | 4.20 | 18.25 |
| Fixed water table | 6.04 | 12.79 |
| Direct initialisation | 4.46 | 14.48 |
| Weather warm-up | 5.43 | 19.86 |
| Two cells | 4.86 | 18.00 |
| Five cells | 5.03 | 16.35 |
| Loamy sand below silt | 3.30 | 27.39 |
| Silt throughout | 8.57 | 14.29 |
| Silty clay below silt | 2.96 | 9.84 |

Restricted drainage reduces deep error in 24 of 24 matched comparisons with free drainage. Fixed head improves 23 of 24 but supplies an average 308 mm and removes 125 mm. With silt throughout, average deep bias switches from −19.36 to +6.36 points under fixed head. A shallow reservoir could compensate for wrong soil properties. The results cannot establish a local water table.

Five cells improve deep error in 27 of 36 pairs. Warm-up improves it in only 2 of 36. The dry bias grows from 12.41 to 17.82 points in magnitude. Check observed spring storage and depth-specific soil properties before extending the warm-up or selecting a boundary.

### Numerical checks

An exploratory 900 second cap produced alternating gross exchanges above 22,000 mm in five-cell silt with fixed head. Exclude that setting and reject it in this experiment. Across all 72 pairs at 300 and 150 seconds, maximum changes were below 0.003 points in moisture MAE and 0.65 mm in either seasonal gross exchange. The tests also check hydrostatic equilibrium and reproduction of the earlier two-layer silt run.

## Experiment

Extend the [bidirectional retention trial](Retention.md) at Stillwater 2 W across May 2 through September 30 in 2022 and 2023. The application defaults remain unchanged. No 2024 weather or observations were used.

- Keep the top 20 cm as silt. Assign the remaining 80 cm loamy sand, silt or silty clay using the same generic retention parameters as before. Compare one 80 cm cell with four 20 cm cells. Both cases use the existing two plant root zones. Divide lower uptake in proportion to available water. Probe comparisons use the same depth averages and missing-day masks as [before](Environment.md). These observations cannot validate individual sublayers.
- Start directly from the May 1 probe estimates clipped to each profile's bounds, or start March 2 at field capacity and simulate 61 days through May 1 inclusive. Reset plants to their original state before scoring so only soil water carries over. The warm start has no access to May 1 moisture. Direct initialisation has a local observation advantage. Neither procedure establishes equilibrium.
- Use free drainage K, restricted drainage 0.1 K or a hypothetical permanent water table 1.2 m below ground. The table sets a pressure head of −200 mm at the 1 m boundary. With positive suction h and bottom half-cell thickness d, signed downward flux is K × (1 + (200 − h)/d). Positive and negative exchanges are accumulated separately. The implied external reservoir is unlimited. The restriction factor and depth are sensitivity assumptions without site measurements.
- Transfer between cells uses the distance-weighted harmonic conductivity and opening pressure gradients, with fluxes bounded by available water and receiving space. Each step checks total and two root-zone water balances. The five-cell model has finer hydraulic resolution only.

## Inputs and reproduction

The [preseason observations](antecedent.csv) use the same NOAA USCRN station and weather method as the [initial replay](Environment.md). Use [2022 daily](https://www.ncei.noaa.gov/pub/data/uscrn/products/daily01/2022/CRND0103-2022-OK_Stillwater_2_W.txt), [2022 wind](https://www.ncei.noaa.gov/pub/data/uscrn/products/subhourly01/2022/CRNS0101-05-2022-OK_Stillwater_2_W.txt), [2023 daily](https://www.ncei.noaa.gov/pub/data/uscrn/products/daily01/2023/CRND0103-2023-OK_Stillwater_2_W.txt) and [2023 wind](https://www.ncei.noaa.gov/pub/data/uscrn/products/subhourly01/2023/CRNS0101-05-2023-OK_Stillwater_2_W.txt) as four positional paths to `python3 -m landscape.antecedent` to rebuild. April 21 2022 and March 4 2023 have incomplete meteorology. Preserve reported zero rain and interpolate demand from adjacent days. Neither falls in the scoring period.

Offline reproduction from the repository root

```sh
python3 -m landscape.boundaries
python3 -m landscape.boundary_plot
python3 -m unittest discover -s tests
```

[Full results](boundaries.csv) encode subsoil classes as 0, 1, 2 in the order above. Start values are volumetric fractions. Errors and signed biases (model minus observation) use percentage points. Exchange totals are mm over the scoring period only.
