# Quantitative realism · Hatfield grassland benchmark

**Decision** — Neither current plant rule reproduces the magnitude of
ambient harvests or the full observed drought response in this first
external comparison. Keep both uncalibrated. The model remains useful
for testing mechanisms. The exact survival counts and years in the
[refuge study](Refuges.md) are conditional simulation outcomes.

![Observed and modelled grass harvests at Hatfield](hatfield.png)

Spring and summer panels use different vertical scales. Field error bars
use published standard errors. Model points are medians across assumed
conditions. The lines connect four discrete treatments.

## Observations and provenance

Magandana, Hassen and Tesfamariam (2020), [Agronomy 10, 1807](https://doi.org/10.3390/agronomy10111807),
University of Pretoria Hatfield Experimental Farm, South Africa.
Adapted numerical data from their Figure 1 and Table 5 under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Monthly
rain was visually approximated from bar heights to whole mm. Grass
harvest means and SE were divided by ten to convert kg/ha to g/m².
The study marks spring values for square-root transformation. We use
the printed scale and do not reconstruct significance tests.

The study measured cut, oven-dried grass in established vegetation
under nominal 0%, 15%, 30% and 60% rainfall reduction. Five main-plot
replicates per level included two rest periods. We followed the 70 and
90 days in the subplot description and results tables. The first methods
paragraph also reports 75 days. Table 5 pools rest periods, including a
summer with a reported interaction. We do not infer subplot responses.
Only spring and summer are compared because both have two years of data.

## Model-to-field mapping

No parameter was fitted to yield. Each year starts independently on
1 September with the standard two groups and half-filled available soil
stores. Treat both groups jointly as a proxy for grasses. The model
has no grass species identity, height-to-mass relationship, standing
dead harvest pool, forb competition or long-term treatment history.
The observed plots had pre-existing vegetation and shelters installed
in 2012. The model's initial reserves were not measured in the field.

| Approximate monthly rain (mm) | Sep | Oct | Nov | Dec | Jan | Feb |
|---|---:|---:|---:|---:|---:|---:|
| 2016/17 | 0 | 55 | 91 | 123 | 169 | 178 |
| 2017/18 | 2 | 24 | 6 | 13 | 67 | 161 |

- One isolated 7 m cell exports excess surface water without run-on.
  The study describes sandy loam. We tested the existing loamy sand
  and silt profiles as alternatives. Neither is a measured site soil.
- Split each monthly total equally over three or six one-hour events
  on sampled dates, with three seeds. Scale each event by the treatment.
  Atmospheric demand stays at 3 mm/day. Actual daily weather, event
  intensity and evaporative demand remain unknown to the reconstruction.
- Retain 10% or 30% of live shoot mass initially and at each harvest.
  Do not cut roots, reserves or buds. These fractions are assumed proxies
  for a 5 cm initial cut and subsequent harvests. Simulated yields count
  removed shoots. Fixed 70- and 90-day intervals approximate the timing
  shown in Figure 1. Dates matter especially for late summer storms.
- Run current and immediate two-layer access rules with no seed arrivals.
  The study did not manipulate regrowth rules or directly measure bud
  reserves. Differences between rules are model comparisons only.

The [768 short runs](hatfield_runs.csv) give two harvests each. Within
each configuration, average the two rest periods first. Then take the
median of 24 configurations per year, season, rule and treatment.
Model reductions use paired treatment/control ratios before taking
the median. They can differ from ratios of displayed medians.
[Scenario ranges](hatfield_comparison.csv) describe the assumptions
tested. They are neither sampling intervals nor probabilities.

## Comparison

| Season | Ambient field | Current | Access | Field decline at 60% cut | Current decline | Access decline |
|---|---:|---:|---:|---:|---:|---:|
| 2016/17 spring | 74.4 | 44.9 | 44.1 | 70.2% | 37.0% | 44.9% |
| 2016/17 summer | 216.4 | 67.1 | 69.6 | 68.6% | 37.0% | 28.3% |
| 2017/18 spring | 65.9 | 23.1 | 19.1 | 74.1% | 17.5% | 15.3% |
| 2017/18 summer | 125.7 | 31.3 | 38.8 | 72.5% | 30.4% | 30.0% |

Ambient values are g/m² per harvest. All four ambient field means
exceeded the maximum under either rule across the configurations
tested. Across all 16 treatment means, mean absolute errors were 58.9
(current) and 56.8 g/m² (access). Across 12 non-ambient comparisons
the mean absolute errors in relative decline were 19.9 and 19.4
percentage points. The small difference does not justify selecting
one rule. The large ambient bias makes it particularly risky to tune
the drought threshold alone.

## Limits and next observations

This test addresses short-term harvested biomass. It cannot validate
spatial exclusion, local extinctions, storm-history effects or recovery
after two drought years. The long-term study had no new recruitment
and selected cells surviving at year 20, while the field means cover
whole plots under repeated harvest. The [soil comparison](H04b7.md)
also found poor transfer between sites.

A separate [Kruger tracer study](https://pubmed.ncbi.nlm.nih.gov/20561202/)
reported grass tracer uptake concentrated at the 5 and 20 cm injection
depths. This supports a shallow emphasis qualitatively. Tracer fractions
at discrete depths do not directly estimate our 85/15 demand split or
the 2 mm permission threshold. Neither simulated group has been matched
to a measured species.

Next obtain daily station weather, exact harvest dates and pre-cut
biomass, soil moisture by depth and measured hydraulic properties.
Test water balance and atmospheric demand before fitting plant growth.
Use one calibration site and season, freeze parameters and evaluate
untouched sites and years. Both published years here have already been
inspected. For the refuge claim, seek repeated georeferenced species
cover and post-drought recovery alongside weather and soil measurements.

## Reproduction

From the repository root run

```sh
make -C landscape
python3 -m landscape.hatfield
python3 -m landscape.hatfield_report
python3 -m landscape.hatfield_plot
python3 -m unittest discover -s tests
```
