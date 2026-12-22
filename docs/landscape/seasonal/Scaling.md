# 2C.6b · Storage supported by shoot biomass

The [previous experiment](Rarity.md) gave each population independent storage targets per square metre. Splitting one population doubled its potential reserve and bud tissue. This experiment keeps that baseline available and adds an opt-in alternative.

## Proposed rule

Divide each population's shoot mass in grams by the larger of total local shoot density and a reference density in g/m². This gives its supported area in m². Use 50 g of reserves and 5 g of bud tissue per supported m² as new investment targets. Across overlapping populations, supported areas sum to at most the occupied site area. The model still limits investment by growth and available allocation fractions. Targets can fall below existing stores. Stored tissue persists through dormancy subject to the usual activation, upkeep and mortality rules.

I used 150 g/m² because that is the initial stand density. The sensitivity checks use 75 and 300. These are synthetic choices. Shoot support is a proxy for structural size and has no independent root or crown measurement.

## Identical populations

[Wet controls](scaled_subdivision.csv) repeat ten cycles with six replicates per split. Median values at the final census follow. Densities are g/m².

| Treatment | Shoots | Reserves | Bud tissue |
|---|---:|---:|---:|
| Fixed, one label | 293.59 | 50 | 5.00 |
| Fixed, equal split | 291.26 | 100 | 9.98 |
| Scaled, one label | 293.62 | 50 | 5.00 |
| Scaled, equal split | 293.67 | 50 | 4.99 |

At 75 and 300 the equal split also retained essentially the same total reserves as one label. The initial 5% label finished at 6.45–6.55% across the three scaled settings versus 1.49% with fixed targets. Disabling activation at 150 still gave 6.44%. Disabling bud upkeep separately gave 5.25%. Upkeep contributes to the effect. Whole buds pay maintenance while developing fractions do not, a distinction to test next. Aggregate storage is much less sensitive to classification, but the labels are not neutral.

## Dormancy and recovery

[Recovery branches](scaled_recovery.csv) start after 720 wet days. With no transfers, withhold all water then rewater for 180 days. Each dry duration branches from the same trajectory. Counts below are active squares after rewatering across six landscapes of 36 sites each. The sites are not independent replicates.

| Dry days | Fixed single | Fixed equal split | Scaled single | Scaled equal split |
|---|---:|---:|---:|---:|
| 180 | 216 | 216 | 216 | 216 |
| 720 | 216 | 216 | 216 | 216 |
| 1,800 | 124 | 183 | 121 | 118 |

The scaled treatment preserved short drought recovery and reduced the apparent long drought advantage of splitting. The scaled 5/95 split recovered 106 sites after 1,800 days. No claim of equivalent survival or field realism follows from six replicates.

## Competition

![Fast biomass share after reciprocal introductions](scaling.png)

[Thirty-cycle introductions](scaled_introductions.csv) follow the [earlier protocol](Rarity.md) with the 150 threshold. Lines are median fast shoot shares and shading spans six replicates. The two curves represent opposite arrival orders.

- In the mosaic, fast shares reached 55.43% and 55.62% under scaling, compared with 55.39% and 89.10% previously. Both species exceeded their introduction dose as newcomers in all six replicates each way. Fast plants dominated the wet half and savers dominated the seasonal half. This supports spatial separation with persistence at landscape scale. It does not establish stable local coexistence.
- In fully seasonal habitat, fast arrivals disappeared. Saver arrivals reached a median 235.77 g/m² while fast residents declined to 1.83. The earlier resident advantage depended on storage rules.
- In wet and uniform habitats only the fast population remained, as before. Uniform habitat received the same total water as the mosaic.

Peak absolute cumulative mass residual stayed below 4 × 10⁻¹⁰ g per population per replicate and daily batch water residual below 2 × 10⁻¹⁴ L. Keep the default unchanged pending tests of the remaining frequency dependence and sensitivity of competition to the support threshold.

## Reproduction

```sh
python3 -m landscape.scaling_controls
python3 -m landscape.scaling
python3 -m landscape.scaling_plot
python3 -m unittest discover -s tests
```
