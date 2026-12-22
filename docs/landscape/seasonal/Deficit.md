# 2C.5p · Where the deep water went

Keep the application defaults. Roots dominate the baseline seasonal loss, while upward redistribution dominates the first week. Suppressing deep extraction leaves a large deficit. The next experiment should separate soil evaporation from transpiration and examine how a drying surface limits both evaporation and upward transfer.

![Weekly deep water budget and simulated moisture against probes](deficit.png)

The top panel shows signed transfers across the boundaries of the 20–100 cm zone. Weeks start May 2, with five days in the last interval. Dotted lines mark the assumed deep wilting point. Probe panels use volumetric percent.

## Storage accounting

Replay the [2020 restricted case](SiteValidation.md) from May 2 through September 30. This is a diagnostic reuse of an evaluated season. The initial 358.8 mm of deep water comprises 184 mm at the assumed wilting point and 174.8 mm above it. Gross transfers are accumulated at every hydraulic substep. Positive downward transfer adds to the deep zone.

| Deep water budget (mm) | Baseline | Deep uptake off | All uptake off |
|---|---:|---:|---:|
| Downward from topsoil | 21.52 | 22.48 | 26.99 |
| Upward to topsoil | −52.68 | −107.77 | −109.98 |
| Root extraction | −134.16 | 0 | 0 |
| Bottom drainage | −9.48 | −15.68 | −17.62 |
| Storage change | −174.80 | −100.97 | −100.61 |

In May 2–8, the largest weekly drop (29.07 mm), net upward transfer accounts for 20.02 mm, roots 4.54 and drainage 4.52. By June 6–12, roots account for 11.57 mm of 20.29 mm lost. Rounding affects sums.

Evaporation comes directly from the top layer. In the baseline, 371.1 mm rain yielded 367.77 mm entry and 3.33 mm runoff. Evaporation was 240.70 mm and shallow uptake 185.04 mm. Turning off deep uptake raised evaporation to 338.37 mm. All uptake off raised it to 479.62 mm. These runs retain live canopy feedback. Water left in the soil, changing plant growth and changing shade all affect subsequent losses. They do not measure actual field evaporation.

## Uptake experiments

Apply fractions after allocation, before computing stress, growth and water removal. Demand stays unchanged. Half means half of each run's allocated uptake at each step. Seasonal uptake can change by more than half as plants respond. All other parameters follow the five-cell 150-second experiment.

| Treatment | Upper MAE | Deep MAE | Deep uptake (mm) |
|---|---:|---:|---:|
| Baseline | 5.48 | 13.51 | 134.16 |
| Half deep | 7.14 | 8.85 | 48.02 |
| No deep | 7.29 | 7.24 | 0 |
| Half both | 6.78 | 8.08 | 35.36 |
| Neither | 7.18 | 6.89 | 0 |
| Deep stress ramp | 5.78 | 12.80 | 126.50 |

Errors are volumetric percentage points. No variant beats the original deep persistence benchmark of 2.31. Every intervention worsens upper MAE.

## Wilting point and depth

[FAO-56 chapter 8](https://www.fao.org/4/x0490e/x0490e0e.htm) distinguishes the water between field capacity and wilting from the fraction readily accessible before stress. Our deep storage variable tracks all water above wilting, including mobile water above field capacity. The baseline treats the wilting threshold as an immobile floor for both hydraulic transport and root uptake. Total water is reconstructed by adding 0.23 × 800 mm. The floor is a generic assumption. The residual fraction of the retention curve (0.111) is a separate parameter.

As a diagnostic, multiply deep uptake by the opening available store divided by 48 mm, capped at one. This begins limiting uptake halfway through the assumed 96 mm between field capacity and wilting. The fraction is illustrative. The ramp prevents complete depletion but saves only 10.10 mm by season end. Baseline depletion occurs August 9. The dry bias starts well before that date. This test does not establish a site wilting point or simulate hydraulic flow below it.

| Probe | Simulated interval | Valid days | Baseline MAE | Deep uptake off MAE |
|---|---|---:|---:|---:|
| 20 cm | 20–40 cm | 151 | 7.09 | 4.69 |
| 50 cm | 40–60 cm | 152 | 16.32 | 10.05 |
| 100 cm | 80–100 cm | 152 | 13.18 | 5.41 |

The 20 cm probe lies on an interface. The adjacent upper cell gives baseline MAE 8.81 and deep-off MAE 10.81, reversing the apparent benefit. The 100 cm probe is also on a boundary. Cell means approximate point measurements. Daily means average opening and closing values, distributing daily root removal across deep cells proportionally to their available water. All four lower cells begin with the same weighted May 1 moisture. The 50 and 100 cm probes never fell below 39.3% and 39.0% respectively. A single shared lower root zone may obscure vertical differences.

## Reproduce offline

Run `python3 -m landscape.deficit` then `python3 -m landscape.deficit_plot`. Inspect [daily data](deficit_daily.csv), [weekly budgets](deficit_weekly.csv) and [scores](deficit_scores.csv). Daily moisture is a fraction, fluxes are mm and recharge is downward minus upward exchange. The [input](stillwater_2020.csv) comes from [NOAA Stillwater 2 W](https://www.ncei.noaa.gov/pub/data/uscrn/products/daily01/2020/CRND0103-2020-OK_Stillwater_2_W.txt).
