# Phase 2C.5d · How shallow plants spend their reserves

## Experiment

We followed the [same 37 newly occupied cells](Dormancy.md) in year three.
Six of the nine soil and weather combinations contributed cells. The 37
observations share weather, terrain and neighbours. Counts describe this
cohort only. The experiment changes shallow rates in all focal cells
together, leaving the deep group and other cells on default rules.
The comparison begins immediately after recruitment on day 120.
From year four onward, all incoming shallow recruits in the focal cells
are rejected after allocation. The rejected biomass becomes litter.
Neighbouring vegetation and external water flows continue to evolve.

| Case | One change relative to baseline |
|---|---|
| base | Store 20% of new production, restart at 12% of bud mass per day above 2 mm weighted water, maintain at 1.2% of bud mass per day |
| growth | Store 10% of new production |
| storage | Store 40% of new production |
| slow | Halve the restart rate to 6% |
| wetter | Require more than 5 mm root-weighted water to restart |
| upkeep | Halve maintenance to 0.6% |

These are imposed sensitivity cases. The storage change applies to each
day's new production, unlike the earlier one-time seed allocation test.
Halving maintenance has no compensating trait cost here. The cases
cannot rank evolutionary fitness.

## Accounting

The model uses dry biomass as its currency. It has no explicit metabolic
energy or carbon budget. Water uptake drives new production with a
crowding limit. Each day, regrowth transfers existing reserve into shoots
when water permits and shoots are below 15 g/m². Maintenance draws on
the remaining reserves. Only then can new storage replenish the pool.
Maintenance applies whenever buds are present, including active growth.

For each cell and period we check both identities, in g/m².

- Closing reserve equals opening reserve plus new storage less regrowth,
  maintenance and reserve discarded at local extinction.
- Closing living mass equals opening living mass plus new production
  less maintenance and mortality transferred to litter. No focal seed
  export occurred in the accounting periods.

[Cell budgets](plant_budget.csv) and [period means](plant_budget_summary.csv)
include zero-mass cells. Fluxes are sums over the period. Pool values
are end snapshots. The wet season covers days 1–180 and the dry season
days 181–365. Year three begins here on day 120, so its wet and dry
totals span 61 and 185 days respectively.

## Where did the biomass go?

Mean baseline fluxes per original shallow cell in g/m² follow.

| Period | Production | Stored | Regrowth | Maintenance | Mortality | Closing reserve |
|---|---:|---:|---:|---:|---:|---:|
| Year 3, days 120–180 | 0.09689 | 0.01938 | 0.04058 | 0.00430 | 0.09795 | 0.00465 |
| Year 3, days 181–365 | 0.00812 | 0.00162 | 0.00256 | 0.00327 | 0.09911 | 0.00045 |

During the remaining wet season regrowth moved about nine times as
much reserve into shoots as maintenance consumed. The transfer itself
conserves biomass. Dry-season production per day then fell about 36-fold.
High shoot losses and low replacement help explain the decline. The
timing tests below check whether curbing restart alone improves survival.

## Early outcomes

Counts out of 37 use more than 0.01 g/m² combined shoot, reserve and
bud mass for occupancy. Traces include every cell with positive mass,
including those above threshold.

| Case | Year 3 end positive | Year 3 end occupied | Year 4 day 180 occupied | Year 4 end occupied |
|---|---:|---:|---:|---:|
| Default | 16 | 0 | 6 | 0 |
| Store 10% | 6 | 0 | 0 | 0 |
| Store 40% | 29 | 10 | 25 | 10 |
| Slower restart | 26 | 0 | 12 | 0 |
| Wetter restart | 25 | 0 | 10 | 0 |
| Lower maintenance | 30 | 0 | 21 | 4 |

Both restart changes preserved more traces through year three. Neither
kept cells above threshold at the end of year four. With increased
storage the ten occupied cells also contained the deep group, but all
ten shallow shoot pools were below 0.01 g/m². The four lower-maintenance
cases above threshold were close to the cutoff (about 0.0101–0.0105 g/m²).

## Persistence through year ten

[Annual cell observations](strategy_decade.csv) and [strategy totals](strategy_summary.csv)
track annual peak shallow shoots and year-end pools from year five.
In year five, 12 cells reached the active shoot threshold (at least
0.01 g/m²) under increased storage, 15 under lower maintenance and four
under the wetter restart rule. No other case did. Every case ended year
five with zero occupied shallow cells. From years six to ten no focal
cell reached the active shoot threshold in any case.

Tiny positive values lingered. At year ten, even the largest mean
shallow living mass across cases was below 0.000000000024 g/m². The
model permits very small positive buds to persist. Exact positivity is
a poor viability measure here. None of these cases established lasting
co-occupancy without incoming shallow recruits. This conclusion concerns
the selected cells under the tested weather and existing competitors.

**Decision** — Keep current defaults. Before changing rates, compare
identical recruits with and without deep neighbours across wetter and
drier seasonal sequences. Check whether their measured growth offsets
losses when rare. Report threshold sensitivity alongside exact tissue loss.

## Reproduction

From the repository root run

```sh
make -C landscape
python3 -m landscape.plant_budget
python3 -m landscape.budget_report
python3 -m unittest discover -s tests
```

The report checks all three baseline pools against archived cell values
at five matched dates. The decade extension reproduced the original
two-year budget file byte for byte.
