# 2C.5u · Repeated drought and competition

Keep the application defaults. Reserve protection has a recurring cost. Apparent recovery from rarity depends on the root assignment and whether the resident is still viable. These experiments do not demonstrate stable coexistence.

![Cycle-end shoots and reserves with depletion events](repeated.png)

## Design

These are deterministic physiological trials with a shared daily water supply, no rainfall-to-soil conversion, no water carry-over and no immigration after introduction. Plants carry shoots, buds, reserves, litter and stress memory across cycles. A cycle represents a growth and recovery episode of variable length. No calendar year or seasonal temperature forcing is implied.

Use the [previous stress responses](Drought.md). The half-rate comparator has immediate loss at half strength. Combined uses demand regulation and delayed loss. Buffer adds reserve spending to combined. Spender, buffer and saver allocate up to 5%, 20% and 35% of daily growth respectively to reserves and use identical protection. Half and combined allocate 20% without paying for protection.

Start with 25 g/m² shoots, 35 reserves and 5 buds total, then 14 fully supplied days. Cross 7, 28, 56 or repeating 7/21/56 dry days with 7, 21 or 56 recovery days and two supplies. Include a continuously wet reference. Variable and regular schedules both have 84 dry days per three cycles. Daily upper/lower accessible amounts in mm are 0.5/0.25 during drought, 3/1 for partial recovery and 8/8 for full recovery. Demand is 4 mm/day. Recovery labels describe supply, not guaranteed return to pre-drought biomass.

Use six establishment cycles and 18 scored cycles. The [cycle file](repeated_cycles.csv) retains preparatory cycles −5 through 0 for single populations, plus selected equal-root pairs. [All summaries](repeated_scores.csv) use scored cycles only. Mean shoots averages the last three closing values. Depletion records any day within a cycle with at most 1e−10 g/m² available after costs before new reserve allocation. Empty close and bud loss denote any day ending below 1e−9 in that pool. These thresholds flag low stocks without changing dynamics. Recovery counts cycles regaining their own opening shoot mass by the end of rewatering, including day zero. That target can fall during decline.

## Recovery and allocation

For the 20% buffer after repeated 28-day drought, closing shoots in g/m² are

| Recovery days | Partial supply | Full supply | Final reserve, full |
|---|---:|---:|---:|
| 7 | 22.04 | 58.84 | 3.51 |
| 21 | 105.52 | 121.81 | 14.67 |
| 56 | 208.50 | 213.02 | 37.66 |

Longer recovery supports more biomass. Larger plants can also spend more protecting shoots. At 56 full recovery days, the buffer ran out of opening reserves after costs in 18 of 18 scored cycles, despite never closing a day empty. The model checks bud death before crediting new growth, so sampling only closing stores misses this event.

| Single population | 28 dry + 56 full | 56 dry + 56 full |
|---|---:|---:|
| Half rate | 228.5 | 198.2 |
| Combined without spending | 230.8 | 199.5 |
| 5% allocation with spending | 225.3 | 191.9 |
| 20% allocation with spending | 213.0 | 172.4 |
| 35% allocation with spending | 220.1 | 171.0 |

The 35% strategy avoided depletion for 28-day droughts with 56 fully supplied days, but depleted every cycle for 56-day droughts. In continuously wet conditions, first-cycle shoots were 189.8 at 5% versus 179.0 at 35%. Both reached 278.2 by the end as storage saturated. With 56 dry days and seven partial recovery days, protection at 20% gave 18.7 versus 3.0 without it. The half-rate comparator retained 24.3. No strategy consistently maximised both reserves and shoots.

## Competition and limitations

The three contrasts are half versus buffer, combined versus buffer and spender versus saver. Roots take 60% from the upper zone in matched runs. The swaps assign 85% and 35% in both orders. Equal starts split the initial pools. Rare starts first grow the resident alone and replace 1% or 5% of each living pool after establishment, copying its memory. Each reciprocal comparison has a same-strategy reference retaining the root assignment. Fixed per-group bud caps, restart thresholds and reserve ceilings can change rare shares even in otherwise identical groups.

The [screen](repeated_invasion.csv) requires each entrant to increase absolute living mass by cycle 18 and exceed both its initial share and the reference share at cycles 3 and 18. Of 450 paired checks, none of the 150 matched-root checks passed. Four passed with deeper roots for half and shallower roots for buffer, seven dry days and 7 or 21 partial recovery days at both fractions. These are related parameter settings, not independent replicates.

[Extended runs](repeated_extended.csv) followed those schedules for 120 cycles with either six or 60 establishment cycles. After 60 cycles the shallow buffer resident had about 1.81e−9 g/m² living mass under seven partial recovery days and zero under 21. A fraction of zero introduces no entrant. The near-zero case can regrow because a positive dormant pool bypasses the shoot extinction cutoff. Neither provides a credible invasion test. With six establishment cycles and seven recovery days, starting half at 1% left only about 0.0002 g/m² of buffer by cycle 120, while equal starts retained both. Do not infer a stable equilibrium.

Next test minimum viable bud mass and extinction sensitivity. Require a persistent resident before a reciprocal introduction and distinguish recovery from a residual numerical population from recruitment.

## Reproduce offline

Run `python3 -m landscape.repeated_stress`, `python3 -m landscape.repeated_plot` and `python3 -m unittest discover -s tests`. The simulation uses independent columns and checks plant mass, water availability and demand limits every step.
