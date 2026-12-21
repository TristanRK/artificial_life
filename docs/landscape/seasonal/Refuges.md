# Phase 2C.5j · Spatial refuges and disturbance

**Twenty shallow cells sustained occupancy for another twenty years
under either normal rainfall sequence. Two years of half rainfall
triggered a delayed collapse in all of them.** These are candidate
refuges under the experimental rule. The observed protection was
conditional on weather history and the absence of severe drought.

![Year-20 maps and retention of marked cells through year 40](refuges.png)

The shaded interval marks the drought. The continued and changed
storm curves overlap because their occupied counts match.

## Design

The [water-access comparison](AccessRobustness.md) left seven year-20
shallow cells in the original three patchy valleys. Here we reconstruct
those histories, add two new moderate soil maps and a fourth weather
sequence, then follow the same locations through year 40.

The experiment uses the immediate two-layer probe with a 2 mm request
and 80% requirement. This remains experimental. Both groups start at
65 g/m² per cell with no further seed input. Every map uses the same
96 m valley, 8 m cells, 500 mm/year, 35 one-hour storms and a 180-day
wet season. Conductivity varies within each texture, keeping the
texture mean fixed. Different weather seeds change storm timing and
depths. There is no migration between cells.

### Selecting and tracking cells

We cross patterns 0–2 with weather seeds 0–3. At the end of year 20,
mark every cell above 0.01 g/m² total shallow shoots, reserves and buds.
Track these exact cells, including subsequent zeros. The original seven
are the subset on pattern 0 with weather seed 0, 1 or 2. Repeated
locations under different weather are separate observations.

For valleys with at least one marked cell, compare four histories.

- **Deep alone** repeats years 1–20 with no shallow group from the
  start. Initial deep mass and water are unchanged. This tests whether
  deep plants can persist without shallow neighbours. Removing shallow
  plants also changes canopy and water routing, so it cannot isolate
  direct competition.
- **Continued** keeps the original climate seed for years 21–40.
  The generator draws a new sequence each year.
- **Drought** halves annual rainfall to 250 mm in years 21 and 22 and
  restores 500 mm in year 23. Event dates and relative storm weights
  match the continued run.
- **Changed storms** switches to the original seed plus ten starting
  in year 21 and keeps annual rainfall at 500 mm.

The three future branches start from identical copies of each year-20
state. The comparison measures retention at selected locations. It does
not count other cells that might cross the threshold later. The study
conditions on year-20 occupancy. Shared weather and terrain limit how
far these observations can be generalised.

### Files and units

- [Valley counts](refuge_counts.csv) cover years 1–20 in all twelve valleys.
- [Map](refuge_map.csv) contains all year-20 cells. Row and column start
  at one in the north-west corner. Rows increase southward. Textures
  0, 1 and 2 are loamy sand, silt and silty clay. Elevation is in metres.
  Ratio is conductivity relative to the texture baseline. Blank deep-alone
  fields indicate valleys without selected cells.
- [Histories](refuge_history.csv) give year-end group mass and peak
  shallow shoots in g/m². Upper and lower are annual means of daily
  available water above wilting in mm. Entry is annual infiltration
  in mm. Around counts use the four orthogonal neighbours without wrapping.
- [Profiles](refuge_profiles.csv) give each selected cell's environment,
  occupancy and branch outcomes. Last deep equals zero if there was no
  occupied deep year end. Active requires peak shoots of at least
  0.01 g/m². Late mean covers year ends 36–40.
- [Summary](refuge_summary.csv) tracks the original seven and the
  extended set separately. Cells above 1 g/m² are a biomass sensitivity
  check. Neither threshold proves a viable population.

## Reproduction

From the repository root run

```sh
make -C landscape
python3 -m landscape.refuges
python3 -m landscape.refuge_report
python3 -m landscape.refuge_plot
python3 -m unittest discover -s tests
```

## Results

The replay matched all 60 original patchy valley-year records for
shallow occupancy, mass, deep occupancy and overlap. Of twelve
valleys, six had year-20 shallow cells. These six contributed 21
observations and the deep-only and future branches. The full design
covers 720 simulated years.

| Soil map | Weather 0 | Weather 1 | Weather 2 | Weather 3 |
|---|---:|---:|---:|---:|
| 0 | 1 | 0 | 6 | 0 |
| 1 | 2 | 0 | 4 | 0 |
| 2 | 1 | 0 | 7 | 0 |

All 21 observations were on silt. Twenty exceeded 1 g/m² and contained
no above-threshold deep group. The exception was map 1, weather 0,
row 1 column 8, with 0.30 g/m² shallow and 44.87 g/m² deep. Its
shallow mass fell below threshold by year 22 in all branches.
Weather history during establishment separated these four sequences
more clearly than map identity. The sample is too small to estimate
the probability of refuge formation.

### Where were the original seven?

Coordinates are one-based (row, column). Weather 0 retained (1, 6).
Weather 2 retained (1, 5), (1, 6), (6, 5), (6, 6), (7, 6) and (8, 6).
Thus seven observations represent six distinct locations on map 0.
Their elevations ranged from 0.91 to 2.36 m. Relative conductivity
ranged from 0.43 to 1.77 times the texture baseline. At year 20 they
had zero to two shallow and one to three deep neighbours. No single
conductivity extreme or degree of isolation described all seven.

In year 20 their mean daily upper water ranged from 4.53 to 4.70 mm
and lower water from 129.47 to 131.32 mm. Annual infiltration ranged
from 493.19 to 501.70 mm. Local infiltration can exceed direct rain
because surface water moves between cells.

### Why did the deep group disappear?

In the original seven, the last year-end deep occupancy was in year
six or seven. Deep plants grown alone retained 44.26–47.25 g/m² in
every one of those locations at year 20. Across all 20 shallow-only
observations, 18 supported deep plants in the absence of shallow plants.
The other two also lost deep occupancy in the control.

| Year | Deep mass in mixed start | Deep mass when alone | Lower water in mixed start | Lower water when alone |
|---|---:|---:|---:|---:|
| 1 | 45.19 | 45.18 | 17.83 | 15.83 |
| 7 | 3.14 | 42.75 | 2.36 | 2.30 |
| 8 | <0.01 | 38.91 | 32.46 | 7.73 |
| 20 | <0.01 | 46.61 | 130.81 | 14.69 |

Means across the original seven use g/m² for year-end deep mass and
mm for mean daily lower water. The large difference in lower water
followed the deep decline. Treating the wet lower layer at year 20 as
the original cause would reverse that sequence. The control implicates
the presence of shallow plants and their environmental effects. It
does not distinguish direct competition, microclimate or priority effects.

### Persistence and delayed loss

All seven original cells exceeded the occupancy threshold at every
year end from 1 through 40 in the continued and changed sequences.
All 20 high-biomass observations remained occupied at every census from
21 through 40 in both branches. Their individual mean living mass over
years 36–40 under continued weather ranged from 43.02 to 46.24 g/m².
This supports persistence over the tested interval without immigration.
It cannot prove indefinite stability or local coexistence.

| Year | Continued | Changed storms | Drought | Mean mass after drought treatment (g/m²) |
|---|---:|---:|---:|---:|
| 20 | 21 | 21 | 21 | 44.33 |
| 22 | 20 | 20 | 20 | 0.072 |
| 25 | 20 | 20 | 3 | 0.022 |
| 26 | 20 | 20 | 0 | 0.00081 |
| 40 | 20 | 20 | 0 | 0 |

At the end of the second drought year none of the 21 exceeded 1 g/m².
Normal rainfall resumed in year 23. Twenty still produced active shoots
at some point in year 26, but none was occupied at that year's end.
No cell reached the activity threshold from year 28 onward. Exact zero
living mass was verified in all selected cells by year 40.

**Decision** — Retain current defaults. In the physiology review, keep
separate measures of seasonal activity, living mass and occupancy.
Before interpreting exclusion as an inherent property of these sites,
test whether either group can return when introduced into an established
patch of the other. A graded drought experiment with and without seed
arrivals would distinguish resistance from recovery by recolonisation.
