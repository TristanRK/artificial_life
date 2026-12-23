# Annual grazing from full reserves

Severe shortages developed without imposed depletion. All 624 grazers reached the tissue floor at some point in the year and finished there. None regained 90% of its tissue pool after first reaching the floor during the observation window. Every shortage was still ongoing at the end, so the reported durations are limited by the follow-up.

| Width | Grazers per run | Median first tissue floor day, baseline / +20% | Mean longest unmet streak, baseline / +20% |
|---:|---:|---:|---:|
| 96 m | 1 | 271.5 / 264.5 | 155.7 / 159.6 days |
| 96 m | 4 | 160 / 160.5 | 260.8 / 262.0 days |
| 192 m | 1 | 304 / 302 | 118.8 / 123.8 days |
| 192 m | 4 | 260.5 / 263 | 159.4 / 164.1 days |
| 192 m | 16 | 159.5 / 156.5 | 262.4 / 263.2 days |

At baseline intake, 40 of the 48 grazers in groups of four on the smaller landscape reached the tissue floor before the rainy period ended on day 180. None did so in groups of four on the larger landscape. At the same density as the smaller groups of four, 146 of 192 larger-landscape grazers reached the floor before day 180. Raising the intake ceiling did not reliably shorten annual shortages. The experiment treats the boost as additional capacity throughout the year, so it can also change early grazing pressure and movement.

## Design and limits

There are 120 runs. Each of five landscape and count combinations crosses six weather seeds, two placement and movement seeds, and two intake ceilings. The planted valley grows without grazers until model day 60. Grazers arrive with full tissue and liquid energy stores and move using the directed policy. The simulation then follows 365 days of grazing with no imposed restriction or refeeding. The last weather day is 424, corresponding to day 59 of the following model year. Dates in the data are zero-based weather days and can exceed 364. The tissue floor is the lower bound of the simplified body condition model, with 10% mobilisable mass at entry.

Results describe one cycle starting on one entry day with the same terrain generator, closed boundaries and 16 m per day travel cap as the landscape comparison. The following rainy period is observed only through day 59. The next diagnostic should compare reachable edible forage and plant regrowth with grazed and ungrazed controls across the returning rains. That would clarify whether persistent deficits come from slow vegetation recovery, forage outside movement range, or sustained local grazing. Using time at the floor to infer starvation mortality would also require independent physiological evidence.

Regenerate the [individual summaries](annual_grazing.csv) with `python3 -m landscape.annual_grazing`.
