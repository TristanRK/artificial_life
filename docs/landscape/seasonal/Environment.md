# Phase 2C.5k · Environmental reconstruction

Keep physiology fixed. Substituting gridded daily rain improves harvest estimates, but using reference evapotranspiration directly as demand reverses the gain. An independent station replay shows a deep water deficit across all three soil assumptions. Neither experiment identifies a unique cause.

![Two seasons of Hatfield rainfall and two layers of Stillwater soil moisture](environment.png)

## Hatfield, South Africa

[Magandana et al. (2020)](https://doi.org/10.3390/agronomy10111807) supply the harvests, approximate monthly rainfall and [soil values](hatfield_soil.csv) transcribed from Table 1 under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The 15% treatment fractions sum to 103.2%. We preserved the reported numbers and did not infer hydraulic parameters from them.

[NASA POWER point query](https://power.larc.nasa.gov/api/temporal/daily/point?parameters=PRECTOTCORR,T2M,T2M_MIN,T2M_MAX,RH2M,WS2M,ALLSKY_SFC_SW_DWN&community=AG&longitude=28.266667&latitude=-25.75&start=20160901&end=20180831&format=JSON) supplies [730 daily estimates](hatfield_weather.csv) in local solar time. September–February rainfall was 625 versus roughly 616 mm in 2016/17 and 364 versus 273 mm in 2017/18. December 2017 alone was 123 versus roughly 13 mm. Grid weather cannot resolve plot rainfall. The change from the baseline combines timing and total amount.

We reused the [harvest protocol](FieldRealism.md) with daily rain scaled by treatment. The two September starts, two soils, two retained fractions, two plant rules, two rest durations, four reductions and two demand scenarios give [256 histories and 512 harvests](weather_harvest.csv). Average 70 and 90 day results within each soil and retention combination, then take medians across the four combinations. Pair each treatment with its own control before taking the median percentage loss. Ranges in the [comparison](weather_comparison.csv) describe assumptions. These are repeated comparisons to the same field means.

| Weather | Harvest MAE, current / access (g/m²) | Loss MAE, current / access (percentage points) |
|---|---:|---:|
| Earlier synthetic timing, 3 mm/day | 58.9 / 56.8 | 19.9 / 19.4 |
| Daily grid rain, 3 mm/day | 51.2 / 50.2 | 18.4 / 19.3 |
| Daily grid rain and reference demand | 64.2 / 63.0 | 25.1 / 24.3 |

Mean absolute errors cover 16 harvest means and 12 non-control losses per rule. With reference demand and 60% less rain, both rules give about 3 g/m² in the second summer against 34.6 observed. Reference demand averaged 5.66 and 5.97 mm/day over the two September–February windows.

## Stillwater 2 W, Oklahoma, USA

The [South African archive](https://doi.org/10.5061/dryad.tht76hf6j) returned access errors. This separate water test cannot establish Hatfield soil conditions. [NOAA USCRN](https://www.ncei.noaa.gov/access/crn/products.html) (Diamond et al. 2013, Bell et al. 2013) provides [daily observations](https://www.ncei.noaa.gov/pub/data/uscrn/products/daily01/2022/CRND0103-2022-OK_Stillwater_2_W.txt) and [five-minute wind](https://www.ncei.noaa.gov/pub/data/uscrn/products/subhourly01/2022/CRNS0101-05-2022-OK_Stillwater_2_W.txt) for WBAN 53926. Each local day includes 288 good wind intervals ending through midnight, adjusted from 1.5 to 2 m. [May–September 2022 inputs](stillwater.csv) total 460.3 mm rain and 817.4 mm reference demand.

For both sites we use [FAO-56 meteorology](https://www.fao.org/4/x0490e/x0490e07.htm) and [daily Penman–Monteith](https://www.fao.org/4/x0490e/x0490e08.htm), mean relative humidity approximation, solar radiation in MJ/m²/day and elevation 1372 m or 890 ft respectively. Reference grass demand is a proxy. Actual evaporation and transpiration were not measured here.

Approximate depth averages by assigning each depth to its nearest probe. Upper weights at 5, 10 and 20 cm are 0.375, 0.375 and 0.25. Lower weights at 20, 50 and 100 cm are 0.1875, 0.5 and 0.3125. The layers share a probe. Initialise from May 1 daily means clipped to each [generic profile](H04b6.md) between wilting and saturation. Run one isolated 8 m column with established plants and a one-hour daily storm. Average opening and closing values to approximate daily means. Score May 2 onward without resetting. Missing 5 cm readings on July 19 and 27 leave 150 upper and 152 lower days.

| Soil | Upper MAE, fixed / daily | Lower MAE, fixed / daily | Lower correlation, daily |
|---|---:|---:|---:|
| Loamy sand | 15.67 / 16.21 | 21.77 / 25.33 | 0.951 |
| Silt | 3.95 / 5.22 | 5.86 / 11.72 | 0.949 |
| Silty clay | 6.55 / 6.85 | 4.84 / 7.74 | 0.967 |
| Hold first observation | 12.21 | 10.27 | undefined |

Errors are percentage points of volumetric water content. [Daily results](stillwater_replay.csv) and [scores](stillwater_scores.csv) store fractions. Daily demand increased error in all six comparisons with fixed 3 mm/day. All three deep profiles ran dry relative to observations, even with high correlations. Water accounting closed within 1e-7 on each station step. Conservation alone cannot verify the partition between drainage and plant use.

Next, constrain storage and conductivity independently at a monitored site. Compare post-rain drainage and rain-free depletion with explicit daily fluxes and reserve a second season for evaluation before changing growth.

## Reproduce offline

Run from the repository root with the project Python dependencies and Matplotlib.

```sh
python3 -m landscape.field_weather
python3 -m landscape.field_replay
python3 -m landscape.field_weather_plot
```

The first command exports [the lab year](hatfield_lab.csv) from existing data. To rebuild inputs first, pass the downloaded POWER JSON, NOAA daily file and NOAA five-minute file as three positional paths in that order.
