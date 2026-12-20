# Phase 2C design · What changes when the same rain falls in fewer storms?

**First decision:** keep the flat, constant-rain L01 model and its saved
worlds available. Add a separate seasonal model. A single effective moisture
field cannot determine two soil stores, and the L01 mortality rate would
remove almost all active biomass during a long dry season. Converting an
existing save silently would give its history a new physical meaning.

## H01 · Separate the water budget from the vegetation response

The first hypothesis is that event timing changes the partition of rain
between evaporation, plant uptake, storage and export, even with a fixed
annual total. A [Kruger precipitation experiment](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0175402)
motivates measuring where water goes by depth. Another
[Kruger tracer study](https://doi.org/10.1002/ece3.6612) found substantial
overlap in shallow water use by trees and grasses. Both functional groups
should therefore be able to draw from both stores. The two synthetic
uptake profiles below are sensitivity cases, not fitted species.

The [daily column check](column.py) runs without the engine. It represents
one isolated square metre of level ground. Each depth in mm is also litres
per square metre. Rainfall inputs are daily totals, so the comparison is
between event sizes and frequencies. It cannot resolve hourly storm rates.

### Inputs and units

Start a 365-day year on 1 October. In the first 180 days apply 500 mm in
50 events of 10 mm or 25 events of 20 mm. Event j occurs on zero-based
day floor(180 j/N). Apply no rain during the remaining 185 days.
Run ten normal years, then omit years 11 and 12 in one arm and restore
the normal schedule for years 13–17. Keep a paired 17-year control.
No leap days or site weather data are implied.

Use a shallow layer from 0 to 0.2 m and a deep layer from 0.2 to 1.0 m.
Track water above wilting, bounded by field capacity, initialised half full.
A zero store means unavailable water under this convention. It does not
mean oven-dry soil. The capacity calculation and illustrative volumetric
fractions below follow [FAO 56, chapter 8, example 36](https://www.fao.org/4/x0490e/x0490e0e.htm).
Daily entry limits are deliberately artificial test values.

| Profile | Field capacity | Wilting | Upper mm | Lower mm | Entry mm/day |
|---|---:|---:|---:|---:|---:|
| Loamy sand | .15 | .06 | 18 | 72 | 25 |
| Silt | .32 | .15 | 34 | 136 | 15 |
| Silty clay | .35 | .23 | 24 | 96 | 10 |

Use capacity = 1000 × layer thickness in metres × (field capacity − wilting).
For now the daily atmospheric demand in mm is 3 + cos(2π(day−90)/365).
This prescribed seasonal curve isolates water partitioning. It is not a
temperature or evapotranspiration estimate for a field site.

### One-day update

1. Infiltrate the lesser of rainfall and entry limit. Send excess to
   exported runoff. In the future spatial model route this flux first.
2. Fill the upper store to capacity. Transfer excess to the lower store.
   Export any remaining excess as deep drainage. This instant bucket rule
   has no saturated storage, upward capillary transport or delayed drainage.
3. Evaporate up to 30% of atmospheric demand from available upper water.
4. Split the remaining 70% of demand between the two stores with either
   80% or 60% assigned to the upper one. Cap each extraction by available
   water. Unmet demand is lost, with no compensatory extraction.
5. Check change in the sum of both stores equals rain minus runoff,
   drainage, evaporation and both extractions. Internal percolation cancels.
   Reject a daily discrepancy above 1e−10 mm or annual above 1e−8 mm.

### Design check results

[Annual ledgers](annual.csv) cover 24 combinations over 17 years, or
148,920 column days. All budgets passed. Year 10, 80% upper demand follows.

| Profile | Events | Runoff mm | Water reaching deep layer mm | Total uptake mm |
|---|---:|---:|---:|---:|
| Loamy sand | 50 | 0 | 0 | 319.17 |
| Loamy sand | 25 | 0 | 50 | 331.73 |
| Silt | 50 | 0 | 0 | 319.17 |
| Silt | 25 | 125 | 0 | 232.65 |
| Silty clay | 50 | 0 | 0 | 319.17 |
| Silty clay | 25 | 250 | 0 | 156.17 |

In loamy sand each 20 mm event exceeds the empty upper store by 2 mm.
In silty clay the chosen entry limit instead exports half of each such
event. This reversal is a test of bookkeeping and assumptions, not evidence
for a particular soil ranking. Vary entry limit and capacity independently
before attributing a response to texture. Both stores empty each normal
year in these fixtures. There is no multi-year biological memory here.

Reproduce from the repository root with
`python3 docs/landscape/seasonal/column.py`. This rewrites annual.csv.

## Staged integration plan

**H02 · Spatial runoff and heterogeneous soil.** Add immutable per-cell
profiles and elevation. Store surface water, two available-water layers
and a ledger of transfers. Route runoff from a common pre-routing snapshot
to lower neighbours in proportion to positive hydraulic head differences
(elevation plus surface depth in metres). Cap total outflow by available
surface water. Use a second buffer and account for internal transfers once.
Closed edges conserve water. Open edges require specified outlet heads and
metered export. Test a level plane, a single slope and a closed depression.
Do not wrap a sloping plane. On a flat reference grid with routing disabled
each cell must reproduce H01 with excess explicitly exported. Choose
routing substeps by a convergence test before fitting infiltration.

**H03 · Weather.** Keep a common daily weather sequence across branches and
save the forcing cursor, calendar and seed. Add imported rainfall and
evaporative demand first. For weather-derived reference demand require
temperature, radiation, humidity and wind with units, missing-data policy
and held-out years. Keep a synthetic preset for controlled comparisons.
Track surface and layer-specific end stores, extraction, unmet demand,
runoff, drainage, infiltration and residuals. Expose them as maps and
timeseries with dates and physical units.

**H04 · Seasonal biology.** Replace prescribed plant demand with live
canopy demand and root weights. Allocate limited water simultaneously in
proportion to requests per layer. Separate live shoots, belowground reserves,
litter and dormant viable tissue in g dry mass/m². Deduct regrowth from
reserves and show explicit mortality transfers. A completely extinct patch
needs propagules or incoming dispersal. Test survival of ordinary dry
seasons and failure under depleted reserves before interpreting drought
recovery. Calibrate against soil moisture by depth and seasonal biomass
on independent years. Compare a uniform profile, a fixed patch mosaic and
a shuffled mosaic with the same profile frequencies.

**H05 · Nutrients.** Use g N/m² for mineral, living and litter nitrogen.
Record deposition, plant uptake, mortality, mineralisation, runoff and deep
leaching. Transfers must balance before nitrogen limits growth. Include
moisture and temperature effects only after the hydrology tests pass.
Revisit [Kruger mineralisation observations](https://pmc.ncbi.nlm.nih.gov/articles/PMC4571688/)
when setting up field comparisons.

**Release gates.** Version seasonal checkpoints separately. Require
uninterrupted and restored trajectories to agree, zero-rain and full-store
fixtures to close, and L01 replay to remain unchanged. Choose a specific
regional site and measured soil/weather inputs before making quantitative
predictions. Root shares, demand partition, entry rates and weather in H01
are replaceable hypotheses.
