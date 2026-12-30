# C1 independent review

Accept the discovery measurements at `3ef4930`. Keep sustained supply unresolved. Proceed to C2 diagnostics. This decision supersedes the [C1 handoff](MilestoneC1Handoff.md).

## What changes the interpretation

1. In `landscape/c1_feasibility.py`, `decide()` treats repeated ungrazed stock checks as coverage of a consumptive schedule. The same forage can count repeatedly. The replenished control also returns the debit. Proportional withdrawal actually depletes shoots and misses demand in every run. That result applies to one removal policy. The decision also takes any low-density extinction as sufficient, including mixed outcomes.
2. The 4,295 flagged herd days reproduce across 43,800 daily rows. On 1,143 of them the herd includes both mobile and zero-energy animals. The flag compares the whole herd with whole-herd demand whenever anyone has energy. It cannot attribute those deficits to mobile animals. Zero energy alone also says little about how the deficit began.

## One adult on 192 m

I replayed all 12 discovery cases and checked dawn edible totals against the CSV within 0.000001 kg. Of 3,123 live dawns, 156 had zero energy. On the remaining 2,967 dawns, 581 missed the one-stop maintenance benchmark despite at least one cell somewhere holding 4.4215 kg. This is an opportunity measure. Actual requests and travel costs can differ.

I then repeated each case with unrestricted directed one-cell feeding. The table gives absolute extinction days in placement order 0 / 1. The withdrawal column comes from the separate proportional track. Its first shortage occurs after baseline extinction in every pair.

| Weather | Baseline | Free travel | First withdrawal shortage | Free travel dawns without a full cell |
| --- | --- | --- | --- | --- |
| 0 | 372 / 350 | 382 / 379 | 719 | 52 / 58 |
| 1 | 336 / 322 | 366 / 363 | 715 | 54 / 54 |
| 2 | 342 / 321 | 378 / 380 | 722 | 60 / 61 |
| 3 | 300 / 306 | 321 / 319 | 333 | 45 / 47 |
| 4 | 315 / 290 | 328 / 331 | 331 | 50 / 55 |
| 5 | 291 / 298 | 336 / 333 | 337 | 55 / 55 |

Reproduce with `build(scenario(24, weather, placement, False, founders=1))`. Set trial movement to `Movement('directed', travel_m=272., vision_m=272., cost_per_kg_m=0., exploration=0.)`. Before each daily step through death or day 790 compare the maximum and sum of `edible_stock(trial.world.plants)` with `MEAL_KG` using 1e-9 kg tolerance.

All 12 lived 10–59 days longer. Across 646 dawns no single cell met maintenance, while total stock met it on every live dawn. Changing access changes subsequent depletion. This exploratory intervention combines range, cost and search and gives no optimality guarantee. Test whether combining cells changes survival before tuning movement or adding forage.

The five focused unittest modules for C1, scenario, forage access, two bouts and multiyear passed 28 tests. Weather 6–7 remain unused.
