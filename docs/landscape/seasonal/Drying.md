# 2C.5q · Surface drying and atmospheric demand

Keep the defaults. Reducing evaporation mainly shifted water to plant uptake in these runs. No intervention resolved the [deep deficit](Deficit.md) across both periods.

![Stacked evaporation and uptake compared with deep moisture error](drying.png)

Bar lengths are simulated evaporation plus root uptake. Numbers give mean absolute error in deep volumetric water content, in percentage points. Periods have different lengths. Compare treatments within each period.

## Matched comparisons

| Treatment | 2020 upper / deep MAE | 2024 upper / deep MAE |
|---|---:|---:|
| Baseline | 5.48 / 13.51 | 4.48 / 9.73 |
| Two-stage alone | 5.42 / 13.48 | 4.21 / 9.70 |
| 10 cm alone | 5.52 / 13.33 | 4.80 / 9.98 |
| 10 cm with stages | 5.39 / 13.19 | 4.74 / 9.99 |
| Stronger shade | 3.23 / 12.69 | 4.07 / 9.73 |
| Repartition | 4.38 / 14.31 | 4.32 / 8.99 |
| Half upward rate | 5.56 / 13.21 | 4.47 / 9.92 |
| No upward transfer | 7.82 / 10.82 | 4.50 / 10.93 |

The [scores](drying_scores.csv) also contain three combined perturbations and the full flux budgets. Both periods reuse [previously examined observations](SiteValidation.md). The 2020 runs score May 2–September 30. Missing probes delayed 2024 scoring to June 4–September 30. Every 2020 deep error remains far above the 2.31 point persistence error.

- Introducing a 10 cm evaporating store with staged drying cuts 2020 evaporation from 240.70 to 194.27 mm. Uptake rises from 319.20 to 362.00 mm. Combined loss falls only 3.63 mm. In 2024 the respective changes are −76.13 and +76.01 mm.
- Stronger shade alone improves upper estimates in both periods. Its unused atmospheric demand makes this different from increasing the plant share. Repartition improves deep estimates in 2024 and worsens them in 2020.
- Halving the upward rate reduces total 2020 upward transfer from 52.68 to 45.65 mm as gradients evolve. Blocking it increases deep uptake from 134.16 to 175.69 mm. Its benefit for deep moisture reverses in 2024.

## Assumptions

Use five hydraulic cells, restricted drainage and a 150 second maximum subsurface step throughout. Repeat the same plant initialisation and daily weather. Vegetation evolves in every scenario. Root uptake proxies transpiration. Neither evaporation nor transpiration was measured separately here.

The [FAO-56 two-stage approach and Table 19](https://www.fao.org/4/x0490e/x0490e0c.htm) motivate the drying curve. For silt choose 9 mm of readily evaporable water per 100 mm soil. Our model retains its wilting floor, so a 100 mm store at field capacity holds 17 mm above wilting. Evaporation proceeds at full potential until 8 mm remain, then potential scales linearly to zero. Apply the factor once per day and limit removal to the available store. The stage-only sensitivity doubles both depths for the 200 mm zone. These choices differ from FAO total evaporable water and do not implement the full crop coefficient method.

The 10 cm experiment splits the upper hydraulic cell into two accounting stores of equal depth, initially equal in moisture. Surface entry fills the top first. Deep upward flux enters the lower half, which also supplies downward flow. Reconcile net daily flows subject to pore capacity and available water. Evaporation takes only top water. Shallow roots draw proportionally from both halves after evaporation. There is no separate pressure-gradient solve between the two halves. The capillary switches act at 20 cm, scaling only upward flux before capacity limits.

For demand D and cover C, the baseline soil potential is D(1 − 0.8C) and plant request is 0.8DC. Stronger shade changes soil potential to D(1 − C), leaving 0.2DC unassigned. Repartition also changes plant request to DC. Plant uptake can change even when the request formula is unchanged because water supply and canopy evolve.

## Next comparison

Replay the baseline daily canopy and root requests while varying surface access. Compare with the coupled runs to isolate immediate competition for shallow water from longer-term plant feedback. Seek independent evapotranspiration or canopy observations before tuning either share.

Run `python3 -m landscape.surface_drying` and `python3 -m landscape.drying_plot` offline. The [daily file](drying_daily.csv) records water depths in mm, cover and drying factors as fractions, and probe and cell moisture as volumetric fractions. Surface storage is included in upper storage. The unsplit runs expose the whole upper store.
