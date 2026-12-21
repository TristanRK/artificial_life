# Phase 2C.5c · Survival between seed pulses

**Six cells recovered locally before the next seed pulse. By the next
year end every above-threshold result depended on permitting new shallow
recruitment in the focal cells.** These are different stages of recovery.

## What counts as survival?

The [paired lab](http://127.0.0.1:8740/#valley) has separate shallow and
deep survival maps. Inspect a cell to see shoots, reserves and buds in
g/m². Litter is excluded.

| Colour | Rule for one group |
|---|---|
| Green | Shoots at least 0.01 g/m² |
| Purple | Lower shoots, positive reserves and buds |
| Brown | Other positive living mass below the shoot cutoff |
| Cream | Exactly zero living mass |

Purple is a dormancy proxy. Trace shoots can still grow, and tiny bud
and reserve pools may never support recovery. The original Root groups
map counts total living mass strictly above 0.01 g/m². Its colours answer
a different question. Exact absence means local model extinction only
if the group was previously present. The daily rule removes remaining
shoots and reserves when shoots fall below 0.01 and buds reach zero.

## Experiment

We replayed the [year-three study](Recruitment.md). The same 37 cells
across six of nine settings were empty of shallow tissue before the
day-120 pulse and accepted shallow recruits. They are clustered cell
observations. They cannot be interpreted as 37 independent trials.

We retained the four prior treatments. A fifth, reserve, moved 20% of
accepted shallow mass from shoots to reserves only in those cells at
establishment. This changed the initial 60/30/10 split to 40/50/10
without adding mass. The default remains unchanged.

For each treatment, copy year-end state and run year four under ordinary
weather. In one copy, reject the focal cells' incoming shallow recruits
after allocation on day 120. Their mass becomes litter. Other allocations,
seed costs and local tissue remain intact. The paired copy accepts seeds
normally. No extra rain or removal is repeated. Compare occupancy at
the same time in both copies. The intervention measures dependence on
that pulse, without assigning ancestry to mixed tissue.

## Results

Under ordinary conditions 21 cells reached exact zero on days 218–361
of year three. The other 16 had buds and reserves. Six crossed back
above the total-mass threshold on days 99–101 of year four before new
seeds arrived. By day 119, 22 cells had zero mass. By day 120 the ordinary
pulse raised occupancy from 6 to 30, while the blocked copy stayed at 6.

| Year-three treatment | Exact zero at year end | Dormancy proxy | Above threshold before year-four pulse | Year-four end blocked / normal |
|---|---:|---:|---:|---:|
| Baseline | 21 | 16 | 6 | 0 / 20 |
| Deep group removed once | 0 | 37 | 0 | 0 / 0 |
| Extra dry-season rain | 4 | 33 | 9 | 0 / 12 |
| Both | 0 | 24 | 37 | 0 / 0 |
| More initial reserves | 15 | 22 | 0 | 0 / 20 |

The combined intervention left 13 active cells at the end of year three.
All 37 exceeded threshold by the next pulse, but the gain disappeared
by year end. Under baseline conditions, 11 of the 20 occupied cells at
year-four end had exactly zero mass just before seeding. The remaining
nine contained some tissue, but without new recruitment they too fell
below threshold. Three blocked cells still had traces at year end.

Increasing initial reserves preserved more traces but did not improve
year-end occupancy. Mean reserve mass on day 120 increased from 0.0292
to 0.0492 g/m². By day 180 the corresponding means were 0.00465 and
0.00406. Only four reserve-treatment cells ever exceeded threshold in
the blocked fourth year, compared with six under baseline conditions.
One alternative split cannot establish an optimum. Next measure how
regrowth and maintenance consume reserves before changing their rates.

## Reproduction

Run from the repository root.

```sh
make -C landscape
python3 -m landscape.dormancy
python3 -m landscape.dormancy_report
python3 -m unittest discover -s tests
```

[Year three](dormancy.csv) and [year four](regeneration.csv) contain
zero-based row-major cell IDs within weather and pattern, pool densities,
and first-event days since that year's start through each snapshot.
Day zero means no event observed yet. Seed is the accepted year-four
shallow pulse mass to date. The report checks earlier pool totals, paired
cell identity, pre-pulse equality and year-four water residuals.
