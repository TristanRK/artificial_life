# Phase 2C.5b · Persistence after clearance

## Design

We reused the [gap recovery](Recovery.md) valley, plant rules and
annual seed pulse. Three weather sequences crossed with three moderate
soil maps give nine matched settings. These are scenario comparisons
with shared weather, so individual cells are not independent replicates.

### Clearing size and immigration

At the start of year two, clear a centred square of side 2, 4 or 6 cells
(16, 32 or 48 m). Record the first calendar year end when every cleared
cell exceeds 0.01 g/m² combined living mass. Full occupancy does not
imply recovery of biomass or composition. Seeds move at most one cell
per year, so the earliest possible full year ends are 2, 3 and 4.
Larger squares also sample different soils and source neighbourhoods.

At the end of year four, copy every state. From year five onward, one
copy converts every seed entering from outside the clearing into litter
at its destination. Seed production, dispersal within the clearing and
emigration continue. Water still crosses the boundary. The other copy
keeps normal movement. The cutoff is fixed even if recovery is incomplete.

[Annual observations](gap_size.csv) count occupied cells and each group
separately, shared cells, mean living mass in g/m² and valley water
residual in mm. Isolation is coded 1 for the restricted branch.

### Shallow recruitment

In the 4 × 4 clearing, mark cells with zero living shallow mass just
before the year-three seed pulse and positive accepted shallow mass
immediately after. Copy each state four ways before the day's growth.

- Keep the original weather and neighbours.
- Transfer all living deep-rooted mass in those cells to litter once.
- Add 5 mm of rain to the valley every fifth day from day 185 through
  365 inclusive (185 mm extra).
- Apply both changes.

There is no further seed input before year end. Removing deep plants
also changes canopy cover and evaporation. Extra rain affects both
groups and both soil layers. These are mechanism checks, not calibrated
management prescriptions.

[Recruit observations](recruit_fate.csv) report the fixed cohort size,
the number above threshold and sums across the original cells of shoot,
reserve and bud densities and upper water. Divide by cohort size for
means including cells where recruits died. Counts refer to occupied
cells, not individuals.

## Reproduction

From the repository root run

```sh
make -C landscape
python3 -m landscape.recruitment
python3 -m landscape.recruit_report
python3 -m unittest discover -s tests
```

## Results

The open 4 × 4 runs reproduced all 81 earlier annual records for
occupancy, group counts, overlap and gap living mass. The first year
of clearance is calendar year two.

| Gap width | First full year end with immigration | Full by year ten | Median occupied at year ten |
|---|---|---:|---:|
| 16 m | Year 2 in all runs | 9/9 | 4/4 |
| 32 m | Year 3 in six, year 4 in three | 9/9 | 16/16 |
| 48 m | Years 4, 7 and 8 in one run each | 3/9 | 32/36 |

Only pattern zero filled the largest gap, across all three weather
sequences. The two smaller gaps retained full deep occupancy at every
year end through year ten after immigration stopped. Across 162 paired
year ends, deep occupancy counts differed only in the 48 m case with
weather and pattern both 2. Isolation reduced occupancy from 32 to
31 cells in years 8–10. No shallow group exceeded threshold in any gap
at year ten under either movement rule. Internal seed movement continued,
so these results describe patch persistence rather than individual survival.

### New shallow establishment in year three

A zero on the occupancy map can hide residual living tissue. Requiring
exactly zero shallow mass before seed arrival yielded 37 newly occupied
cell observations in six settings. Weather sequence 1 contributed none.
These cells had no shallow tissue immediately before the pulse, though
they may have been occupied earlier. Counts below pool the same 37
observations across alternatives.

| Intervention | Day 180 | Day 240 | Day 270 | Day 330 | Day 365 |
|---|---:|---:|---:|---:|---:|
| Unchanged | 37 | 17 | 0 | 0 | 0 |
| Remove deep group | 37 | 32 | 0 | 0 | 0 |
| Additional rain | 37 | 37 | 30 | 6 | 0 |
| Both | 37 | 37 | 37 | 35 | 13 |

Under unchanged forcing, mean upper water fell from 9.0 mm at day 180
to zero by day 210. Mean reserves had already fallen from 0.0292 g/m²
on day 120 to 0.0046 on day 180. Extra rain delayed losses. Removing
deep plants increased day-180 shoots while reducing remaining upper water.
Together the interventions kept 13 cells above threshold at year end
across five settings. The contrast implicates both water supply and
neighbour effects under these assumptions. It cannot separate canopy
effects from root competition or establish long-term coexistence.

Next follow the same cells through the next wet season with further
seed input excluded. Record exact tissue loss and resprouting alongside
threshold crossings before changing reserve allocation or mortality.
