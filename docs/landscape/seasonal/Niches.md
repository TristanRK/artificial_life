# Phase 2C.5e · Environmental niches and competition

## Design

The [budget study](PlantBudget.md) found little persistence in selected
shallow cells without new recruits. Here both groups start across the
whole 96 m valley, with no clearing, no seed production and default
physiology. The [paired valley](H04b10.md) uses 12 × 12 cells, 8 m wide.

Three seasonal climates each have 35 one-hour storms per year.

| Regime | Annual rain | Wet season | Change |
|---|---:|---:|---|
| Standard | 500 mm | 180 days | Reference |
| Wetter | 750 mm | 180 days | Same storm dates, 50% larger depths |
| Longer | 500 mm | 300 days | Same total spread over a longer window |

The longer window redraws event dates. It changes both spacing and
timing relative to seasonal evaporative demand. For each climate we
cross three weather seeds with two layouts. Both have 48 cells each of
loamy sand, silt and silty clay. One uses constant conductivity within
each texture. The other adds moderate patches (pattern 0). Soil strips
occupy different terrain positions. Texture comparisons include run-on
and location effects. Only one patch pattern was tested.

## Comparisons

Each climate, soil layout and seed has three ten-year histories.
Start shallow alone, deep alone or both together with 65 g/m² per group
per cell (25 shoots, 35 reserve and 5 buds). This keeps each group's
initial mass constant. Total plant mass is higher in mixed runs.

At the end of year five, fork each single-group state twice. Keep
the resident in one copy. In the other, transfer its living tissue
to litter without resetting any water stores. Introduce the other
group once into every cell in both copies with 0.65 g/m², 1% of the
normal starting mass. Let both copies run five years. The 18 settings
therefore comprise 54 ten-year runs and 72 five-year branches.

[Annual records](niches.csv) use mean living mass per texture,
year-end counts above 0.01 g/m² combined shoots, reserves and buds,
and active counts reaching 0.01 g/m² shoots at any point that year.
[Paired contrasts](niche_contrasts.csv) also include valley totals.
Texture codes 0, 1 and 2 denote loamy sand, silt and silty clay.

For newcomer comparisons the denominator is fixed to cells with
resident mass above 0.01 g/m² at year five. A gain requires newcomer
mass above 0.65 g/m² at the census. Retention additionally requires the
resident above 0.01 g/m². The multiplier divides total newcomer mass in
eligible cells by total introduced there. Blank ratios mean no eligible
cells. A 1% dose can be large relative to a weak resident. These are
finite introductions into five-year communities. The experiment cannot
establish equilibrium invasion rates or stable coexistence.

## Reproduction

From the repository root run

```sh
make -C landscape
python3 -m landscape.niches
python3 -m landscape.niche_report
python3 -m landscape.niche_plot
python3 -m unittest discover -s tests
```

## Results

![Year-ten occupancy and newcomer gains by texture](niches.png)

The standard mixed runs matched all 60 archived annual observations
for both groups' mean masses, occupied areas and overlap. Counts below
pool six valleys per climate (864 cell observations). They share rainfall
and terrain and should not be treated as independent replicates.

| Rain and wet days | Shallow alone | Shallow mixed | Deep alone | Deep mixed | Both mixed |
|---|---:|---:|---:|---:|---:|
| 500 mm, 180 | 0 | 31 | 616 | 616 | 31 |
| 750 mm, 180 | 0 | 0 | 651 | 643 | 0 |
| 500 mm, 300 | 36 | 0 | 596 | 651 | 0 |

The standard shallow-only runs had no occupied cells by the end of
year five. Mixed runs retained 185 that year and 31 at year ten.
All 31 were in the silt strip under weather seed 0 (21 uniform within
texture, 10 patchy). The decline does not demonstrate stable coexistence.
Canopy effects on evaporation and differences in starting total mass
are plausible explanations for this mixed advantage. They remain untested.

With the longer season, shallow-only occupancy declined from 235 to
36 between years five and ten. Each of the six valleys retained 5–7
cells, all on silt. No mixed cell retained shallow occupancy at year ten.
With 750 mm, shallow-only shoots still reached the active threshold
in 84 cells during year ten despite zero year-end occupancy. Deep plants
occupied every loamy sand cell in all three climates, with lower occupancy
on silty clay. Terrain and soil effects remain confounded.

### Five years after introduction

Each fraction counts newcomers exceeding the original dose among eligible
cells, with the resident kept or removed. A dash indicates no eligible cells.

| Rain and wet days | Shallow kept-resident trial | Shallow after removal | Deep kept-resident trial | Deep after removal |
|---|---:|---:|---:|---:|
| 500 mm, 180 | 0/674 | 0/674 | — | — |
| 750 mm, 180 | 0/723 | 0/723 | 57/57 | 57/57 |
| 500 mm, 300 | 0/696 | 1/696 | 197/235 | 197/235 |

No newcomer gain coincided with a resident still above threshold.
Deep introductions gained in 254 of 292 eligible cells. Resident removal
gave the same aggregate count. Shallow residents were already declining
in the single-group controls, so these results cannot attribute every
loss to deep competition. The standard climate offered no shallow
resident population above threshold at introduction.

For shallow newcomers, failure to exceed the dose can mask persistence
at smaller mass. Across all 864 cells in the longer regime, including
initially vacant cells, 34 remained above the occupancy threshold after
deep removal and zero with deep residents kept. Competition matters
in this setting, but its removal rarely sufficed for net gains.

**Decision** — No evidence of reciprocal growth from low abundance
under the tested conditions. Keep defaults unchanged. Next isolate
the standard-rainfall mixed advantage by matching total initial biomass
and separating canopy effects on evaporation from root water competition.
Test whether the remaining overlap survives beyond year ten.
