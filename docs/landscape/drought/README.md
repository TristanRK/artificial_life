# L02 · How much grass returned, and where?

A 30-day drought delayed recovery beyond the original one-year pilot.
All ten landscapes regained mean biomass in the second year. None matched
the undisturbed spatial distribution within three years. After a 60-day
drought neither measure recovered. These finite windows cannot establish
a permanent transition.

![Recovery by drought duration](recovery.png)

## Paired results

Ten day-365 landscapes, each with a continuing control, experienced
11 dry durations and three additional local watering treatments. In this
table no supplemental water was applied. A recovery window requires
30 consecutive daily observations within 10% of the same-date control.
For the map we use mean absolute cellwise error divided by control mean.
Small shifts in patch locations can fail this test even if patches have
similar sizes. The last column requires a match throughout the final 30 days.

| Dry days | Median days to mean recovery | Mean recovered by year 1 / 2 / 3 | Map ever recovered | Map matched at end |
|---:|---:|---:|---:|---:|
| 7 | 140 | 10 / 10 / 10 | 10 | 10 |
| 10 | 166.5 | 10 / 10 / 10 | 10 | 8 |
| 12 | 182 | 10 / 10 / 10 | 7 | 1 |
| 14 | 201 | 10 / 10 / 10 | 0 | 0 |
| 16 | 228.5 | 10 / 10 / 10 | 0 | 0 |
| 18 | 277.5 | 10 / 10 / 10 | 0 | 0 |
| 21 | 378.5 | 0 / 10 / 10 | 0 | 0 |
| 24 | 476 | 0 / 10 / 10 | 0 | 0 |
| 27 | 562.5 | 0 / 10 / 10 | 0 | 0 |
| 30 | 642 | 0 / 10 / 10 | 0 | 0 |
| 60 | Unobserved | 0 / 0 / 0 | 0 | 0 |

All times count from rainfall restoration. At 30 dry days, mean recovery
took 633–651 days. Median biomass relative to control rose from 1.38% one
year after restoration to 99.87% at three years. Median final map error
was 36.76%. At 24 dry days the one-year ratio reached 153%, illustrating
why a single endpoint can mistake overshoot for recovery.

Soil water at rain return declined with duration. Median soil water fell
from 1.69 mm after 12 dry days to 1.37 mm after 14. Spatial biomass SD fell
from 4.69 to 3.65 g/m². Both track exposure. Neither was independently
validated as an early warning signal. The change between 12 and 14 days
is a threshold in this map criterion under these conditions only.

## Local water pulse

A 5 mm addition over a central 40 m radius disc at rain return accelerated
mean recovery by a median paired 1 day after 14 dry days and 2 days after
30. After 60 dry days, neither group recovered. By year three every seed
had more biomass with watering, but every map was further from its control.
The median paired changes were +8.80 percentage points of control biomass
and +3.52 percentage points of normalised map error. A local pulse could
favour specific patches. The experiment did not vary placement or dose.

## Checks and boundaries

The analysis checked all 153,440 treatment observations for finite values,
complete day sequences, common controls and water and biomass residuals.
Maximum absolute residuals stayed below 1.7e−11 mm and 8.7e−12 g/m².
Seed 0 reproduced the pilot ratios and map errors at overlapping times
within 1e−12. Recovery times are conditional on this reference model.
It can regrow from tiny positive biomass without explicit seeds or dormancy.
Never use these durations as regional drought forecasts.

[Protocol](PROTOCOL.md) · [Summary](summary.csv) · [Individual trajectories summarised by seed](by_seed.csv) · [Paired intervention effects](pulse.csv)

Daily records remain in runs/L02. For figure generation install Matplotlib.
