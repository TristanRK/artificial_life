# Phase 2C.5g · Water use and the timing of regrowth

**Deep water use prolonged shallow occupancy through the moisture rule
for regrowth.** Swapping the daily permissions reversed the outcome in
all six valleys. The result concerns five-year persistence in this model.
It does not establish a field mechanism or long-term coexistence.

![Soil water, shallow reserves and occupancy under exchanged schedules](regrowth.png)

## What the experiment changes

The [previous comparison](Facilitation.md) found that shallow plants
persisted longer when deep plants both shaded the soil and withdrew water.
Here we ask whether water withdrawal helps by changing **when shallow
plants may move reserves into shoots**.

We replay the standard six valleys (three weather sequences, each with
uniform-within-texture and moderately patchy soil). Each has 144 cells,
including 48 on silt. There is no dispersal. Both groups start at 65 g/m²
per cell. All cases retain shade. The fully coupled run supplies the
daily deep shoot map to every other branch, so deep biomass in those
branches is imposed. Water, shallow plants and surface flow still evolve.

At each daily step the model tests whether 85% of remaining upper-layer
water plus 15% of remaining lower-layer water exceeds 2 mm. If so,
shallow shoots below 15 g/m² can receive up to 12% of bud mass from
reserves, limited by available reserves. Bud maintenance separately
draws up to 1.2% of bud mass per day. Permission can occur without any
transfer. A transfer can occur in an already active plant.

### Paired schedule swap

1. Record the daily yes/no moisture test separately in each cell with
   deep water uptake enabled and disabled.
2. Keep deep uptake enabled and impose the disabled run's permission
   schedule on shallow plants.
3. Keep deep uptake disabled and impose the enabled run's schedule.

The swap changes only the moisture condition for reserve transfer.
It neither moves water nor grants growth. The plant still needs reserves,
buds and sufficiently low shoots. Later changes in vegetation can feed
back into demand, evaporation and water storage. A swap tests timing
and frequency together. It cannot attribute a response to one particular
day or to a single water layer.

### Sensitivity checks

Change one shallow rule at a time with deep uptake on and off. Test
1 and 4 mm for the moisture condition and 0.001 and 0.1 g/m² for the
shoot cutoff that removes remaining tissue when buds are zero. The
default removal cutoff is 0.01 g/m². Independently count cells at
three reporting thresholds on **total living mass** (shoots, reserves
and buds). Only the model cutoffs affect dynamics.

## Reading the data

[Seasonal records](regrowth_timing.csv) and [pooled summary](regrowth_summary.csv)
give day 180 and day 365 snapshots. Each record covers the preceding
wet (180 days) or dry (185 days) period. Fluxes are period totals per
cell in g/m². Dry-layer days count end-of-day available water at or
below 10⁻⁹ mm. Occupancy counts are pooled over 864 cells or 288 on
silt. Cell observations share weather and terrain.

[Five-day traces](regrowth_trace.csv) cover the first two years on
silt. Water is available storage above wilting, in mm. Wet is the
fraction of cells permitted to restart. Restart is cumulative transfer
since the start of that wet or dry period. All other plant values
are end-of-day pools in g/m².

## Reproduction

From the repository root run

```sh
make -C landscape
python3 -m landscape.regrowth_timing
python3 -m landscape.timing_report
python3 -m landscape.timing_plot
python3 -m unittest discover -s tests
```

## Results

With default parameters, the first five years reproduced the earlier
mixed and shade-only runs for shallow occupancy, positive tissue and
mean mass across the valley and on silt. Each swapped schedule matched
its source in the seasonal counts and five-day traces.

| Deep uptake | Regrowth permission | Year 1 | Year 2 | Year 3 | Year 4 | Year 5 |
|---|---|---:|---:|---:|---:|---:|
| On | Own | 864 | 487 | 298 | 245 | 185 |
| Off | Own | 864 | 350 | 1 | 0 | 0 |
| On | From off | 795 | 0 | 0 | 0 | 0 |
| Off | From on | 864 | 848 | 790 | 612 | 333 |

With the restrictive schedule, retaining deep water uptake yielded
26–37 occupied cells per valley at year five. Removing uptake while
retaining that schedule yielded 44–64. Thus the largest benefit came
from restricting regrowth while keeping water available. This is a
deliberate decoupling of the model's water signal from the actual supply.

### Why the shallow plants spent their reserves

On silt, mean upper available water was zero on day 210 in both original
runs. By then mean lower water was 27.8 mm with deep uptake and 132.6 mm
without it. With an empty upper layer, just over 13.33 mm in the lower
layer satisfies the default shallow restart test. The test uses stored
water, even when shallow roots cannot meet most of their demand.

| Year 1 dry season on silt | Uptake on | Uptake off |
|---|---:|---:|
| Days upper water depleted | 168.9 | 162.6 |
| Days lower water depleted | 118.1 | 0 |
| Days regrowth permitted | 59.1 | 185 |
| Days reserves transferred | 35.4 | 126.4 |
| Reserve transferred to shoots (g/m²) | 12.81 | 45.48 |
| Maintenance (g/m²) | 10.06 | 7.97 |
| Closing reserves (g/m²) | 27.89 | 0.006 |

The groups started the dry season with nearly equal shallow reserves
(49.35 and 49.94 g/m²). With uptake off, applying the restrictive
schedule left 30.58 g/m². With uptake on, applying the permissive
schedule left 0.004 g/m². Maintenance alone cannot explain this reversal.
Transferring reserve to shoots conserves mass but exposes it to shoot
mortality. These totals show repeated spending during drought. They
do not establish that the first restart occurred later.

### Year-five sensitivity

| Rule | Uptake on | Uptake off |
|---|---:|---:|
| Default | 185 | 0 |
| Require 1 mm | 169 | 0 |
| Require 4 mm | 195 | 0 |
| Remove budless shoots below 0.001 g/m² | 185 | 0 |
| Remove budless shoots below 0.1 g/m² | 184 | 0 |

Changing only the display threshold from 0.001 to 0.1 g/m² changed
the default uptake-on count from 188 to 173. Uptake off remained zero.
These checks preserve the direction across the tested thresholds.
They do not validate the weighted-water rule itself.

**Decision** — Leave the defaults unchanged. Next compare schedules
with the same number of permitted days placed earlier or later in
the dry season. Track the first actual transfer and subsequent losses.
This would separate timing from frequency before changing the restart
rule or interpreting the result as an ecological benefit of competition.
