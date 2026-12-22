# 2C.5z · Corridor resilience

## When does recovery require arrivals?

On the 25 cm strip under the viability rule, all six runs still had an active path after 60 dry days. At 180 and 720 days, only the living path remained. Shoots reconnected by the first check ten days after rewatering even when arrivals were blocked. After 1,800 and 3,000 dry days, none of the six runs reconnected within 1,000 days without arrivals. All six did with arrivals. Isolated buds can persist after a path breaks.

Median days to first observed active path with arrivals and fixed root weights follow. This measures a connected route, without requiring sustained recovery or return to initial biomass.

| Dry days | 25 cm | 50 cm | 100 cm |
|---|---:|---:|---:|
| 1,800 | 270 | 115 | 75 |
| 3,000 | 690 | 340 | 220 |

At 1,800 days the widest strip retained three living paths across six runs, with two active at the end of recovery without arrivals. After 3,000 days no width recovered without arrivals. Adaptive weights reduced the narrow strip medians to 160 and 385 days respectively. Root treatment also affects survival during drying.

Across eight 180-day droughts, both viability treatments lost active connectivity each time and regained it by the first wet check in all six runs. Forced abandonment left zero of 48 wet periods connected at their end. Its single-drought median of 705 days exceeds the 180-day wet window. Both continuously watered refuges remained fully active in the duration and repeated trials.

## Where should the water go in this model?

![Watered layouts and first connection times for six replicates per treatment](corridor_resilience.png)

Only the continuous strip connected during the 900 days of partial watering, in six of six runs for each root treatment. The shaded period shows full watering. Numbers and vertical marks give median days from intervention start.

| Layout | Fixed weights | Adaptive weights |
|---|---:|---:|
| Continuous strip | 630 | 370 |
| Stepping stones | 1,190 | 1,125 |
| Refuge edges | 1,210 | 1,190 |
| No early watering | 1,370 | 1,245 |
| Full early watering at triple cost | 340 | 235 |

The metric favours continuity. Spread requires shared edges and establishment depends on local water. A separate test with dispersal across gaps and a measure of successful exchange would be needed to evaluate stepping stones for mobile organisms.

## How sensitive is width to the water map?

Runs connected at the end of rewatering across four positions and three seeds per position follow.

| Strip width | 25 cm water grid | 50 cm grid | 100 cm grid |
|---|---:|---:|---:|
| 25 cm | 12/12 | 0/12 | 0/12 |
| 50 cm | 12/12 | 6/12 | 0/12 |
| 100 cm | 12/12 | 12/12 | 9/12 |

On the 50 cm grid the 50 cm strip connected for every seed at two offsets and failed for every seed at the other two. Averaging changes local access and targeting even when total supply stays constant. These results cannot establish a universal minimum corridor width.

Maximum absolute residuals were below 5 × 10⁻¹⁰ g cumulative plant mass and 5 × 10⁻¹⁴ L daily water. Shared branches and repeated cycles are dependent observations.

## Experimental design

Build on the [patch network](PatchNetwork.md). Start both refuges and the connecting strip occupied at 150 g/m² shoots, 50 g/m² reserves and 5 g/m² dormant tissue. Use whole 0.01 g buds with the remainder in development. Equilibrate for 100 wet days before disturbance. This established start replaces single-founder spread to isolate survival from colonisation. Duration is synthetic model time. Supply is prescribed daily with no carryover, and the six seeds per setting are simulation replicates. Do not interpret the results as field restoration recommendations.

The main comparison uses three cases.

- **Viable** keeps living tissue until the hybrid cycle exhausts it. Buds require maintenance, can die randomly and need reserves to activate. A site with neither viable buds nor a minimum shoot becomes empty. There is no forced abandonment.
- **Forced** also abandons a site after 30 days of scarce supply and low shoots as in the prior phase.
- **Adaptive** uses viability and redirects the original local and neighbouring root weights among sites with positive water after evaporation, separately per layer. Competition then rations water proportionally. This is an idealised instantaneous response without search costs. A tiny positive source still receives its weight. No second attempt follows rationing.

Track active paths through shoot-bearing sites separately from living paths that include dormant sites. Paths join the same two interior points using shared edges. Root overlap alone never counts as a path. The water budget includes evaporation on bare ground and unused supply. Check daily water and cumulative plant mass including litter after transfers.

## Protocols

1. [Duration and width](corridor_duration.csv). Dry the 3 m strip for 60, 180, 720, 1,800 or 3,000 days at widths of 25, 50 and 100 cm. Each duration branches from a shared dry trajectory. Restore supply for 1,000 days with arrivals allowed or blocked. Branches share starting state and random generator state. Each can diverge after new recruitment. Refuge sites keep their normal water throughout.
2. [Repeated drought](corridor_repeated.csv). Repeat 180 days dry and 180 days wet eight times on the 25 cm corridor. Keep biological state between cycles. Allow transfers during rewatering. Each cycle records its own first return of active connectivity and its status at the end of recovery.
3. [Restoration](corridor_restore.csv). After 3,000 dry days on a 75 cm corridor, restore 12 of 36 sites for 900 days. Compare a continuous centre line, four separated three-site stepping stones and two three-site columns at each refuge edge. Each supplies 10,800 litres above the refuge baseline. Include no restoration and full restoration controls, then water the whole strip for another 1,000 days in every case. Residual buds may still survive. Early means day 900. First is measured from the start of the intervention and can include the second phase.
4. [Grid alignment](corridor_alignment.csv). Clear all corridor tissue to litter, shift the corridor by −2, −1, 0 or +1 biological rows, then rewater for 1,200 days with three seeds. Average the water field in 25, 50 or 100 cm blocks without changing total supply. The biological lattice stays at 25 cm. The existing habitat targeting threshold also sees the averaged field.

First connection times are checked every ten days, zero indicates already connected and a blank indicates no observed connection within the window. End describes the final observation. Refuge minimum is the smallest fraction of active sites in either refuge at any daily check. Diagnostic mass errors are grams, water errors litres.

## Reproduce from the repository root

```sh
python3 -m landscape.corridor_trials
python3 -m landscape.corridor_grid
python3 -m landscape.corridor_plot
python3 -m unittest discover -s tests
```
