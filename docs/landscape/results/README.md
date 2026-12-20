# Phase 2A · Does rainfall history matter?

**Yes in this model.** After 2,000 days under identical rain, a formerly
patchy landscape retained gaps while a formerly wet landscape stayed nearly
uniform. The mean biomass differed by only 7.5% relative to the uniform
case. The spatial maps tell a clearer story than the means.

![Two histories at common rainfall](history.png)

## History and hysteresis

We established each world for 500 days at either 1.10 or 1.60 mm/day. At
the switch we carried over all fields, applied the same seed-specific small
relative perturbation to biomass and renormalised to preserve its mean. This
allows even a uniform state to develop patterns. The treatments differ in
antecedent moisture and vegetation together. These runs cannot separate them.

Median spatial standard deviation of biomass (g/m²) after another 2,000 days
on 50 m periodic squares, three paired seeds per condition follows.

| Common rain (mm/day) | Previously 1.10 | Previously 1.60 | Interpretation |
|---|---:|---:|---|
| 0.85 | 6.926 | <0.000001 | Patchy vegetation versus almost zero biomass |
| 1.10 | 6.356 | 6.358 | Similar variability, potentially different layouts |
| 1.30 | 3.579 | <0.000001 | Gaps versus continuous vegetation |

The 50 m plot is close to a single predicted wavelength. An exploratory
400 m follow-up at 1.30 mm/day with seed 0 reproduced the contrast, with
SD 3.455 versus less than 0.000001 and mean biomass 12.896 versus 12.000.
See [small plots](history_summary.csv), [trajectories](histories.csv)
and [400 m follow-up](domain_check.csv).

The rainfall cycle started after 500 days at 1.10. We held each level
from 1.10 to 1.40 and back in increments of 0.05 mm/day for 250 or 750
days. At each plateau we reapplied the same small biomass-conserving
perturbation. Results are medians over seeds 0–2 on 50 m plots.
At 1.30 the two paths remained distinct at both speeds. At 1.20 the
descending path changed from SD 0.087 to 5.858 when we slowed the cycle.
Several plateaux still showed substantial drift during their last 100 days.
This is evidence of history dependence consistent with hysteresis. A loop
alone cannot establish stationary alternative attractors or precise tipping
points. See [cycle summaries](cycle_summary.csv) and [all seeds](cycle.csv).

![Recovery and rainfall paths](resilience.png)

## Drought and delayed recovery

We branched the seed 0 day-365 pilot into four 400 m worlds. One stayed at
1.10 mm/day. Others received zero rain for 7, 30 or 60 days, then resumed
the original rate. Each comparison uses the control on the same calendar
day. Time zero is the end of the last dry day. We analysed the next year.
The exploratory recovery definition requires 30 consecutive daily samples
within 10% of the control, reporting the first day of that window. Map
error is the mean absolute cellwise difference divided by control mean
biomass. This penalises shifted patches even if total biomass recovers.

| Dry days | Mean at restart (% control) | Days to lowest ratio | Mean recovery | Map recovery | Mean after 365 days (% control) |
|---:|---:|---:|---:|---:|---:|
| 7 | 86.02 | 20 | 140 d | 167 d | 100.01 |
| 30 | 2.28 | 63 | Unrecovered | Unrecovered | 1.398 |
| 60 | 0.00178 | 64 | Unrecovered | Unrecovered | 0.000561 |

After the short drought the mean fell further to 41.7% before rebounding
above the control. Recovery of the average preceded recovery of the map
by 27 days. Long droughts left extremely small positive biomass. The
model has continuous biomass, no extinction cutoff, dormancy or seed bank.
Failure to recover within a year does not establish permanent collapse.
These durations are model experiments on one initial world, not predictions
for a regional savanna. [Daily observations](recovery.csv) · [Summary](recovery_summary.csv).

## L01 · Persistence and numerical checks

![Ten final landscapes](persistence.png)

All four arms ran for 3,000 days for each of ten paired seeds under the
[original protocol](../EXPERIMENTS.md). Only the joint treatment retained
substantial structure. The maps show variable orientations without obvious
grid alignment by eye. This is a qualitative check. Persistence refers to
spatial variability, not fixed patch locations.

| Measure in g/m² | Day 365 | Days 2701–3000 |
|---|---:|---:|
| Median full SD | 8.627 | 6.563 |
| Median full minus fixed infiltration SD | 8.627 | 6.563 |
| Median full minus local surface water SD | 8.627 | 6.563 |
| Median full minus both disabled SD | 8.627 | 6.563 |
| Median interaction contrast | 8.627 | 6.563 |

We averaged daily SD within each final window before comparing seeds.
Late mean biomass in the full arm had median 9.691 g/m² against 4.000
for controls. [All runs](l01.csv) · [Paired contrasts](contrasts.csv)
· [Spaced observations](snapshots.csv).

Twelve further 365-day trials repeated all four arms at half the time
step, with 1 m cells at 512 steps/day, or on an 800 m square at original
resolution. Seed 0's initial perturbations were copied to the four child
cells on refinement. All interaction contrasts stayed positive. Across
all 52 runs maximum absolute cumulative mean residuals were below
2.1 × 10⁻¹⁰ mm water and 4.4 × 10⁻¹⁰ g/m² biomass.

**Spacing sensitivity.** The full model's peak stayed at 44.44 m on time
and grid refinement, with <0.1% mean biomass shift. Doubling the domain
shifted the peak to 38.10 m (−14.3%), exceeding the 10% screen. Domain
size and the random field both changed. The 400 m seeds already span
36.36–44.44 m. In a follow-up, power-weighted median wavelength changed
from 38.31 to 37.38 m, a smaller shift. Avoid treating the dominant
bin as an exact universal spacing. Compare [physical bands](wavelengths.csv)
across domains because the recorded bins 7–10 span different wavelengths.

## Reproduce

Use the repository root with Python 3.12, NumPy and Matplotlib. Allow
roughly 1.5 GB for local runs. The persistence runner reuses complete
summary files. Use a fresh runs directory if the model changes.

~~~sh
make -C landscape
python3 -m landscape.persistence 4
python3 -m landscape.resilience
python3 -m landscape.cycle
python3 -m landscape.domain_check
python3 -m landscape.report
~~~

The report rebuilds the CSVs and figures. The narrative is a record of
this run. Full precision snapshots and daily L01 series remain under runs/.
