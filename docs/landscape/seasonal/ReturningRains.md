# Why grazers failed to recover when rains returned

Edible shoots returned on both landscapes. Yet across 21,600 grazer-days, zero grazers had a maintenance-sized meal in a cell they could afford to reach, and none assimilated a full maintenance ration in a day. In the last 60 days every grazer on the 96 m landscape had such a meal within the 16 m travel limit. The landscape had food while the movement energy budget kept it out of reach.

| Width | Grazers | Never grazed | Grazing stopped | Grazing continued | Grazer-days with a meal within 16 m |
|---|---:|---:|---:|---:|---:|
| 96 m | 1 | 474 kg | 469 kg | 464 kg | 100% |
| 96 m | 4 | 474 kg | 487 kg | 473 kg | 100% |
| 192 m | 1 | 2,004 kg | 1,977 kg | 1,972 kg | 89% |
| 192 m | 4 | 2,004 kg | 1,991 kg | 1,971 kg | 95% |

The table shows average dawn edible dry matter across the whole grid during the final 60 days, and local meal availability in the continuously grazed branch. For all four groups, most of the increase in edible shoots persisted under continued grazing. Removing grazers at the return of the rains produced a small additional increase by the end of the period. Prior grazing also changed the vegetation trajectory. In some cases, previously grazed branches had more edible shoots than the never-grazed reference. This comparison does not establish a general effect of grazing on plant growth.

## Experimental design

Use six weather seeds and two movement and placement seeds for herds of one and four on 96 m and 192 m grids. Grazer initialisation and directed movement match the baseline [annual experiment](AnnualGrazing.md). All grazers enter on day 60 with full energy stores and graze through day 364. At the start of the next model year, compare continued grazing with a branch where grazing stops and a reference that has never been grazed. Follow the full 180-day rain window.

Edible biomass is live shoots above the 10 g/m² residual. A maintenance-sized meal is about 4.42 kg dry matter in a single cell, before travel and competition. For the geometric measure, count each grazer that can see one such cell within 16 m of its dawn position. For the affordability measure, apply the same distance and energy budget as directed movement, using short-term and remaining tissue energy. The threshold measures access to a full ration. Smaller meals can still occur.

These trials use the baseline intake ceiling, a closed domain and one movement policy. When all stores are exhausted, the model offers no means to pay a positive travel cost before feeding. The result calls for a paired test of plausible movement support before interpreting prolonged shortfalls as mortality evidence. The Phase 3C protected travel reserve provides one candidate intervention, with its energy cost still accounted for in maintenance.

Run `python3 -m landscape.returning_rains` to regenerate the [daily comparisons](returning_rains.csv).
