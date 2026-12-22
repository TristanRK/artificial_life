# 2C.5v · Population viability and reciprocal entry

Keep the current application defaults while investigating the scale of a viable propagule. The four promising [earlier checks](RepeatedStress.md) all fail the new resident screen even with the original extinction rule. The resident check alone changes the interpretation.

![Recovery fraction for eight pool combinations and four extinction policies](viability.png)

## Minimum mass and dormancy

Each [grid row](viability_grid.csv) starts a single group with shoot, reserve and dormant masses in g/m². Multiply the following triples by the indicated horizontal scale. Balanced (1,1,1), shoot only (1,0,0), buds only (0,0,1), reserve only (0,1,0), dormant (0,1,1), low reserves (0,0.1,1), tiny bud (0,1,0.000001), high reserves (0,10,1). Supply either zero or 28 days without water followed by 365 days of 8 mm per zone, demand 4 mm/day. Use the default two-group root assignment with the second group empty. The response is reaching 1 g/m² of shoots at a wet day's close. Failure to reach this threshold can include living tissue.

All policies retain the existing post-growth extinction condition (shoots below 0.01 and zero buds). Additional filters apply at initialisation and after each daily update, moving all remaining live mass to litter. Scales θ are 0.001, 0.01 and 0.1 g/m².

- Total mass removes groups with combined live pools below θ.
- Bud + reserve removes groups with shoots below θ unless buds reach θ and reserves cover 0.12 times bud mass, one potential restart before upkeep.
- Random loss uses daily probability exp(−(shoots + buds)/θ). It is an illustrative hazard. Each grid cell has 64 seeded draws across parallel trajectories. Deterministic copies are identical. Seeds are 7200 plus dry duration.

The control recovered from 1e−8 g/m² shoots alone in 319 wet days. Wet growth creates buds before the cutoff is evaluated. With 28 preceding dry days the same group disappeared. Equal reserve and bud pools of 1e−8 each recovered in 324 wet days or 330 after drought. With only 1e−12 each, the wet control remained alive without reaching the target. At θ = 0.01 all three added filters prevented recovery from the 1e−8 dormant example. For balanced pools of 0.01 each, the random treatment recovered in 27/64 wet starts versus zero after drought. There is no measured biological threshold in this experiment.

## Maintenance and external arrival

The [maintenance sweep](viability_maintenance.csv) starts with 1 g/m² buds and 0–2 g/m² reserves. At one unit of reserves the days to reach 1 g/m² shoots within 90 wet days are

| Maintenance per unit buds per day | No drought | 28 dry days | 56 dry days | 112 dry days |
|---|---:|---:|---:|---:|
| 0 | 8 | 8 | 8 | 8 |
| 0.012 | 8 | 13 | 24 | No recovery |
| 0.024 | 8 | 26 | No recovery | No recovery |

A second group with litter alone stayed empty for 219 days. Adding 0.5 g/m² each of buds and reserves externally on day 220 produced shoots in all 75 cases. This pulse is a test input. No dispersal or seed bank was added. The grid also checks every daily transition for spontaneous reappearance and mass conservation across filters.

## Competition

Use the previous 25 supply schedules, three pairs, three root assignments and two introduction fractions (450 paired checks per policy). After 60 cycles, require at least 1 g/m² living mass at the last six cycle ends. Each of the final three masses must be within 5% of its counterpart three cycles earlier. Only qualifying resident and reference columns receive entrants. A paired score requires both directions to qualify. These are operational screens for this experiment.

At θ = 0.01 the same number qualified under each policy, 234 of 450. The remaining 216 per policy were excluded. No eligible pair passed: each entrant must beat its initial fraction and resident-clone reference at cycles 3, 18 and 60, gain absolute live mass by 60 and leave at least 0.01 g/m² of the other group. Random competition uses one seeded path per column (3300 plus schedule index), so it cannot estimate invasion probability. The four settings are sensitivity checks on the same schedules. No stable coexistence claim follows from a finite test.

In the previously promising partial-supply cases with seven dry days, the shallow buffer resident under the original rule had only 1.81e−9 g/m² after seven-day recovery cycles and zero after 21-day recovery cycles. Both are excluded. All added filters give zero for these cases. See [paired results](viability_competition.csv). Blank shares denote an ineligible direction.

Next relate biomass density to occupied area and discrete viable buds, test spatial resolution sensitivity and obtain independent survival data before adopting a threshold.

## Reproduction

Run `python3 -m landscape.viability_grid`, `python3 -m landscape.viability_maintenance`, `python3 -m landscape.viability`, `python3 -m landscape.viability_plot` and `python3 -m unittest discover -s tests` from the repository root.
