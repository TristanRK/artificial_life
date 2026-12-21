# Phase 2C.5h · Regrowth timing and water access

## Design

The [schedule swap](RegrowthTiming.md) changed both timing and frequency.
Here we vary those features in a controlled calendar experiment, then
compare four daily moisture rules. Deep uptake and canopy feedback stay
active. Both groups start at 65 g/m², with no seed production or arrivals.
Each case runs five years, crossing weather sequences 0–2 with two
layouts (uniform within texture and moderate patches, map 0). Six valleys
contribute 864 cell observations per annual census. Cells share weather
and soil histories, so they are not independent replicates.

### When versus how often

Under standard rainfall (500 mm, 35 storms in 180 days), retain the
usual wet-season rule. During the 185-day dry season, replace the
shallow group's moisture condition with a fixed calendar each year.

| Window | Days allowed | Count |
|---|---|---:|
| Early | 181–210 | 30 |
| Middle | 261–290 | 30 |
| Late | 336–365 | 30 |
| Spaced | Every third day from 262 through 289 | 10 |

The first three compare equal opportunity counts. Middle and spaced
share a midpoint and nearly the same span, while differing in both
frequency and spacing. These artificial schedules can permit spending
in dry soil. They cannot create biomass or add water. A transfer requires
shoots below 15 g/m², remaining reserves and buds. Starting conditions
match in year one. Later years include feedback from previous schedules.

### What water can the roots use?

The daily trials span the [three climates](Niches.md) and apply the
same rule year-round. Each day's check uses available water after
evaporation and uptake. Let U and L denote remaining upper and lower
storage above wilting, in mm.

| Rule | Condition for permitting shallow regrowth |
|---|---|
| Current | 0.85 U + 0.15 L > 2 mm |
| Sustained | Current condition on five consecutive days including today |
| Access | min(U, 1.7) + min(L, 0.3) ≥ 1.6 mm |
| Access for five days | Access on five consecutive days including today |

The access probe uses the same uncompensated 85/15 request split as
shallow uptake. It measures how much of a hypothetical 2 mm request
could be met with remaining water. No extra water is withdrawn. This
is an availability proxy, independent of actual canopy size and future
demand. With abundant lower water it requires at least 1.3 mm in the
upper layer. With no lower water it requires 1.6 mm there. The current
rule can pass with an empty upper layer if lower water exceeds 13⅓ mm.
Neither rule is a field-calibrated physiological threshold.

Consecutive-day counts reset on failure and carry across calendar years.
A plant may spend reserves on every qualifying day after the wait.
Only shallow regrowth permission changes. Bud costs, growth, extraction,
mortality and the deep group's rules retain their previous values.

## Reading the outputs

[Per-valley data](regrowth_rules.csv) and [summary](rule_summary.csv)
include the whole valley and the silt strip. Each row covers one wet or
dry period. Occupied cells have more than 0.01 g/m² total living shallow
mass at the census. Active cells reached 0.01 g/m² shallow shoots at
some point in the period. Shared cells exceed the occupancy threshold
for both groups. Allowed and days are mean permitted days and mean
days with transfers. First is the mean calendar day of the first
transfer among cells with a transfer in that period. A blank means
none. Pools are end snapshots. Fluxes are totals in g/m² per cell
over the period. Every period checks reserve and water balances.

## Reproduction

From the repository root run

```sh
make -C landscape
python3 -m landscape.regrowth_rules
python3 -m landscape.rule_report
python3 -m landscape.rule_plot
python3 -m landscape.access_decade
python3 -m unittest discover -s tests
```

## Five-year results

All 90 default annual valley records matched the earlier mixed trials
for shallow mass, both occupied areas and shared occupancy.

![Calendar and moisture rules across three climates](rules.png)

### Timing changes outcomes even at equal opportunity counts

The first three rows have 30 permitted days each. Actual spending varies
because shoots, buds and reserves constrain transfer. The first four
numeric columns describe the first dry season. The last two count
occupied cells out of 864 at year end.

| Window | Cells restarting | Mean first day | Mean days transferring | Mean closing reserve (g/m²) | Year 3 | Year 5 |
|---|---:|---:|---:|---:|---:|---:|
| Early | 576 | 191.5 | 12.6 | 21.72 | 267 | 105 |
| Middle | 864 | 261 | 29.3 | 11.49 | 0 | 0 |
| Late | 864 | 336 | 28.9 | 11.48 | 328 | 123 |
| Spaced | 864 | 262 | 10.0 | 22.80 | 275 | 72 |

Middle and late had similar actual spending days and nearly identical
closing reserves in year one. Their subsequent trajectories diverged.
That is evidence for a timing effect beyond the number of opportunities.
The spaced schedule also outperformed the full middle window. Its lower
frequency came with intervening days off, so the two effects cannot be
separated here. A late transfer may briefly elevate year-end occupancy.
At year five, mean living mass was 0.024 g/m² under late versus 2.04
under early despite the higher late occupancy count.

### Comparing daily physiological rules

Shallow occupancy at year five, out of 864 observations per climate.

| Rule | 500 mm over 180 days | 750 mm over 180 days | 500 mm over 300 days |
|---|---:|---:|---:|
| Current | 185 | 44 | 0 |
| Sustained | 102 | 13 | 0 |
| Access | 272 | 220 | 1 |
| Access for five days | 263 | 149 | 0 |

Immediate access improved on the current rule in each of six standard
and six wetter runs. The five-day wait reduced pooled year-five occupancy
under both moisture tests in these two climates. In the longer season
all rules produced near-zero occupancy. The single access exception
occurred under weather seed 2 with patchy soil.

In the first standard dry season only 133 cells transferred reserves
under immediate access, compared with 433 under the current rule.
Those 133 all began on day 181. Mean transfer across all cells fell
from 7.30 to 0.26 g/m². Protection here accompanied fewer transfers
even though the first transfer among those restarting was earlier.

### Decade check

The [immediate access extension](access_decade.csv) reproduced all
90 corresponding whole-valley year-end records through year five.
Only immediate access was extended. Default comparisons use the archived
mixed histories. The 10-year run repeats the first five years.

| Climate | Year 5 access | Year 10 access | Year 10 default | Year 10 shared under access |
|---|---:|---:|---:|---:|
| Standard | 272 | 77 | 31 | 68 |
| Wetter | 220 | 8 | 0 | 5 |
| Longer | 1 | 0 | 0 | 0 |

Five of six standard valleys and two of six wetter valleys retained
shallow occupancy with access. The pooled advantage did not hold in
every standard pair at year ten. The comparison supports delayed loss
under some conditions. It does not establish persistent coexistence.

**Decision** — Retain the current lab defaults. Next vary the hypothetical
request and required fraction independently and compare against a simple
upper-layer moisture cutoff. This would test whether the apparent gain
requires both root layers or follows from preventing restarts in dry
topsoil. Evaluate occupancy, living mass and successful regrowth through
the following dry season together.
