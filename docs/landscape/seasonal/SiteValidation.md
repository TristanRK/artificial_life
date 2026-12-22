# 2C.5o · Stillwater site validation

**Do not advance restricted drainage.** It improved on free drainage in the complete evaluation but failed the deep persistence benchmark. This tests another year at the same station. It does not establish performance across sites.

![Observed and predicted volumetric moisture, with gaps in observations](site_validation.png)

## Evidence and selection

The [site protocol](SiteProtocol.md) was committed at 0659f3b before retrieving 2024. The Kirkland-like profile is plausible at farm scale. Soil identity, hydraulic conductivity and groundwater depth at the sensors remain unverified. No groundwater supply was imposed. The [replacement order](SiteFallback.md) was committed at 859871a before retrieving alternate seasons.

- 2024 had only a 100 cm reading on May 1. June 3 was the first complete profile. The shorter run is exploratory.
- [2025 daily data](https://www.ncei.noaa.gov/pub/data/uscrn/products/daily01/2025/CRND0103-2025-OK_Stillwater_2_W.txt) lacked all five initial readings.
- [2021 daily data](https://www.ncei.noaa.gov/pub/data/uscrn/products/daily01/2021/CRND0103-2021-OK_Stillwater_2_W.txt) lacked maximum temperatures July 12, September 15 and September 18. The plan did not permit filling temperature extremes.
- 2020 qualified with complete forcing and initial moisture. The model used no further probe updates.

## Scores

Mean absolute errors in volumetric percentage points. Persistence holds each initial observed layer mean unchanged. Inputs use the [original probe weights and weather method](Environment.md).

| Period and depth | Valid days | Restricted | Free | Persistence |
|---|---:|---:|---:|---:|
| 2020 May 2–Sep 30 upper | 148 | 5.48 | 5.72 | 6.32 |
| 2020 lower | 151 | 13.51 | 14.78 | 2.31 |
| 2024 Jun 4–Sep 30 upper | 105 | 4.48 | 4.60 | 5.72 |
| 2024 lower | 94 | 9.73 | 9.13 | 13.03 |

The restricted deep estimate ran low throughout 2020 and reached the assumed wilting floor of 23% while the observed layer remained much wetter. In 2024, gaps interrupt the apparent recovery in August. Avoid inferring its timing from the trace. [Full scores](validation_scores.csv) and [short scores](short_scores.csv) include signed bias.

## Spring diagnostic

Starting at field capacity on March 2, restricted deep bias averaged −10.65 points in March 2022 and −13.67 in April. The first day already had an 8.81 point deficit. In 2023 the first valid readings were March 5. Deep bias averaged +2.60 in March and −5.06 in April. Both years had negative mean upper bias in each month. [Spring trace](spring_trace.csv) and [scores](spring_scores.csv) use observed days only.

Next audit 2020 deep storage losses by week against recharge, drainage and root extraction, comparing individual 20, 50 and 100 cm probes. Investigate the wilting floor and missing recharge before attributing the deficit to groundwater. These seasons have now been inspected.

## Reproduce

Run `python3 -m landscape.site_validation` and `python3 -m landscape.site_plot` offline. To rebuild spring inputs pass the 2022 and 2023 daily files as positional paths to the first command, then rerun without arguments. To regenerate summer files pass each NOAA daily and wind pair to landscape.field_weather.stillwater with the corresponding year and save the rows via write as stillwater_YEAR.csv.

NOAA USCRN sources include [2020 daily](https://www.ncei.noaa.gov/pub/data/uscrn/products/daily01/2020/CRND0103-2020-OK_Stillwater_2_W.txt), [2020 wind](https://www.ncei.noaa.gov/pub/data/uscrn/products/subhourly01/2020/CRNS0101-05-2020-OK_Stillwater_2_W.txt), [2024 daily](https://www.ncei.noaa.gov/pub/data/uscrn/products/daily01/2024/CRND0103-2024-OK_Stillwater_2_W.txt) and [2024 wind](https://www.ncei.noaa.gov/pub/data/uscrn/products/subhourly01/2024/CRNS0101-05-2024-OK_Stillwater_2_W.txt).
