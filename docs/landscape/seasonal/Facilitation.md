# Phase 2C.5f · Can canopy protection offset competition?

**The mixed advantage was temporary.** All 31 year-ten shared cells
fell below the shallow occupancy threshold by the end of year eleven.
The longer delay required both deep shade and deep water use in the
tested replay. The mechanism behind their interaction remains open.

![Shallow occupancy, deep shoot replay and long-term decline](facilitation.png)

## Design

Repeat the [standard niche experiment](Niches.md) across both soil
layouts and weather seeds 0–2. Each 12 × 12 valley receives 500 mm
in 35 storms over a 180-day wet season. There is no dispersal. Report
counts across 864 cell observations per year. Soil layout pairs share
weather. The cells are not independent replicates.

| Case | Initial shallow / deep g/m² | Experiment |
|---|---:|---|
| mixed | 65 / 65 | Original coupled model, 25 years |
| solo | 65 / 0 | Same shallow mass as mixed |
| split | 32.5 / 32.5 | Same total mass and initial canopy as solo |
| half_solo | 32.5 / 0 | Same shallow mass as split |
| unshaded | 65 / 65 | Both groups evolve, only shallow shoots reduce evaporation |
| roots_only | 65 / 65 | Replay deep shoots, remove their shade |
| shade_only | 65 / 65 | Replay deep shoots, suppress their water requests |
| neither | 65 / 65 | Replay deep shoots, suppress both effects |

All cases other than mixed run ten years. Initial amounts scale shoots,
buds and reserves together. The evaporation switch uses shallow cover
alone in the soil evaporation term. It leaves the canopy used for plant
demand unchanged. Protection acts inside a cell. There is no shadow cast
on adjacent cells or canopy enhancement of infiltration in this solver.

### Feedback and replay

The last three branches prescribe the coupled baseline's deep shoot mass
at dawn each day, even when uptake is suppressed. The original mixed
run supplies the fourth combination with both effects present. The
replays are mechanism probes. Deep biomass is externally imposed and
cannot be interpreted as a viable population. The daily water budget
remains closed. Shallow plants respond freely and can change future soil
moisture. All four combinations retain effects of deep shoots on canopy
demand sharing and growth crowding. Thus neither is different from solo.

### Water diagnostics

[Same-day water measurements](water_sharing.csv) replay the original
mixed runs. Within each layer, reconstruct available supply immediately
before uptake from the final store plus withdrawals. For each group,
compare actual uptake with the smaller of its unchanged request and
available supply. This measures direct rationing by the other group.
It omits depletion on previous days and any change in plant demand.

Separately, hold water and vegetation fixed and remove only the other
group's protection from the evaporation calculation. The increase in
evaporation is the amount saved that day. Both diagnostics are summed
by year in mm. Saved water may be withdrawn by either group or stored.
The diagnostic differences cannot be added into an annual water balance.

[Annual records](facilitation.csv) separate soil strips. Texture 0 is
loamy sand, 1 silt and 2 silty clay. Flux suffixes s and d denote shallow
and deep plants. [Summary](facilitation_summary.csv) gives valley-wide
means and pooled counts. Occupied means above 0.01 g/m² shallow living
mass at year end. Active means shoots reached 0.01 g/m² during the year.
Original shared counts intersections with that run's year-ten shared
cells. A cell can drop below threshold and return.

## Reproduction

From the repository root run

```sh
make -C landscape
python3 -m landscape.facilitation
python3 -m landscape.water_sharing
python3 -m landscape.facilitation_report
python3 -m landscape.facilitation_plot
python3 -m unittest discover -s tests
```

## Results

All 360 original mixed and shallow-only texture records matched the
previous decade for shallow mass, occupancy, activity and overlap.
Both groups' water withdrawals matched the separate water diagnostics.
Maximum absolute year-end residual was below 1.3 × 10⁻⁹ mm.

| Case | Year 3 occupied | Year 5 | Year 10 | Mean annual shallow uptake (mm) |
|---|---:|---:|---:|---:|
| Mixed | 298 | 185 | 31 | 18.84 |
| Solo | 15 | 0 | 0 | 13.52 |
| Split | 167 | 64 | 0 | 9.62 |
| Half solo | 8 | 0 | 0 | 9.93 |
| Unshaded live | 62 | 0 | 0 | 6.32 |
| Roots only | 92 | 0 | 0 | 5.06 |
| Shade only | 1 | 0 | 0 | 12.20 |
| Neither | 0 | 0 | 0 | 5.12 |

Annual uptake averages the first ten years across all cells, including
cells with no surviving shallow plants. It reflects both survival and
water use by survivors. It cannot identify a per-plant uptake advantage.

### Starting mass and canopy

At equal starting total mass, split retained 64 cells in year five
versus zero in solo. Four of six valleys contributed those 64, and
all were below threshold by year six. At equal shallow starting mass,
mixed outlasted solo and split outlasted half solo. Extra starting mass
alone cannot explain the result, although initial amounts matter.

Removing deep protection from evaporation while allowing both groups
to respond reduced year-five occupancy from 185 to zero. Actual annual
evaporation averaged 311.0 mm in mixed versus 364.3 mm in unshaded live.
The fixed-shoot comparison also lost all occupied cells by year five
when either protection or deep water withdrawal was switched off.
At year three, with both effects there were 298 occupied cells versus
92 with withdrawals alone, one with protection alone and zero with
neither. This is a non-additive response in the tested model.

### Direct water competition

| Group | Annual uptake | Direct rationing loss | Evaporation prevented by other group |
|---|---:|---:|---:|
| Shallow | 18.84 | 0.105 | 107.88 |
| Deep | 147.54 | 0.103 | 14.03 |

Values are first-decade valley means in mm/year. The evaporation column
is a sum of instantaneous differences at the actual daily states, even
when the focal group is absent. The coupled change of 53.3 mm/year
above includes changes to vegetation and soil water over time. The
small rationing losses do not measure competition through earlier
depletion, canopy demand sharing or crowding.

### Duration and interpretation

At year ten 21 shared cells remained under uniform-within-texture soil
and 10 under moderate patchiness, all on silt with weather seed zero.
In year eleven, 38 shallow cells across the six valleys reached the
shoot threshold during the year, but zero reached the living-mass
threshold at year end. No active shallow shoots reached the threshold
in years 12–25. Traces remained in 48 cells at the end of year eleven
and one at year 22. By year 23 all shallow tissue was gone.

Keep the existing defaults. A useful follow-up is to compare the timing
of upper and lower water depletion, bud restart and reserve exhaustion
in the same cells under mixed and shade-only replay. This would test
whether water withdrawal delays poorly timed regrowth. The current
results do not establish that mechanism or stable coexistence.
