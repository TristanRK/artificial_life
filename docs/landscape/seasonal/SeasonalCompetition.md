# 2D.2 · Competition for seasonal soil water

The conservative strategy dominated the mixed valley in all six control
weather sequences by the end of wet season six. The fast strategy retained
traces of shoot biomass. These runs do not establish coexistence or extinction.
The earlier prescribed-water mosaic and this seasonal catchment differ in
several respects, including water storage, root weights and plant demography.

![Mixed valley time series and matched root controls](seasonal_competition.png)

Left and centre show median spatial mean shoots at each wet and dry season
end, with ranges across six weather seeds. Lines connect censuses. The right
panel connects year-two branches from the same initial state for each seed.
Horizontal marks show medians. All runs are synthetic.

## Integrated trials

[Seasonal census](seasonal_competition.csv) covers nine treatments in the
[2D.1 valley](Integrated.md). All start at 150 g/m² shoots, 50 reserves and
5 dormant tissue, divided equally between the strategies present. Keep the
same 12 × 12 terrain and vary weather seeds 0–5. After a shared year, run
five more with 500 mm each year or exclude rain in years 2 and 3 only.
No immigration, lateral spread or recruitment from outside the site occurs.
The year-one rows are shared. Each strategy has one row per season. Rain and
catchment water residual are repeated across strategies and should be counted
once. Biomass is in g/m² and layer uptake is in mm over the season.

Median wet-season peak of daily landscape mean shoots (g/m²)

| Stand | Strategy | Control Y2 | Control Y6 | Rain returns Y4 | Recovery Y6 |
|---|---|---:|---:|---:|---:|
| Fast alone | Fast | 7.95 | 5.47 | 0.318 | 0.00046 |
| Saver alone | Saver | 70.42 | 66.89 | 44.27 | 64.06 |
| Mixed | Fast | 4.98 | 0.0027 | 2.37 | 0.018 |
| Mixed | Saver | 67.18 | 67.18 | 41.07 | 64.44 |
| Both deep | Fast | 25.69 | 15.20 | 50.86 | 34.48 |
| Both deep | Saver | 46.12 | 53.30 | 17.48 | 32.59 |

In the mixed control at wet season six end, median saver shoot density was
149.0 on loamy sand, 29.6 on silt and 19.5 on silty clay. The lowest and
highest elevation thirds averaged 77.1 and 56.1 respectively (medians across
weather). Soil and elevation covary on this single map. These are descriptive
contrasts. Median saver shoots fell to 8.71 by the dry season end.

## Which part of deeper rooting mattered?

The [matched interventions](seasonal_recovery.csv) change the fast strategy
alone at the beginning of year two, or after excluding two years of rain
from that same year-one checkpoint. All plant and water pools are preserved.
The interventions isolate access to water from the signal for bud activation.

| Deep weighting introduced at the start of the wet season | Y2 peak | Y4 peak after exclusion |
|---|---:|---:|
| Neither | 7.95 | 0.318 |
| Activation cue alone | 8.03 | 0.322 |
| Uptake alone | 65.15 | 2.257 |
| Both | 65.04 | 2.287 |

Increasing deep uptake improved year-two peak biomass in every seed.
Three of six excluded landscapes produced no shoots in year four under any
late intervention. Giving the fast strategy deep uptake **from initialisation**
instead gave a median year-four peak of 72.26 with the original activation cue.
This comparison also changes the pre-drought water and plant histories.
It cannot identify a single pool responsible for failure. Preserve these
control runs for the dormancy and recolonisation work in 2D.3.

## Exchange and validation

| Assumed trait | Fast | Saver |
|---|---:|---:|
| Maximum demand fraction | 0.80 | 0.60 |
| Upper / lower water shares | 85 / 15% | 35 / 65% |
| Growth (g/L) | 3.0 | 2.5 |
| Additional daily loss at full stress | 6% | 0.9% |
| Reserve investment | 12% | 32% |

Each pre-update shoot share multiplies its demand fraction, total canopy
cover and atmospheric demand. Evaporation draws once from upper water up
to the remaining atmospheric demand. Each layer rations water simultaneously
in proportion to requests. The same root fractions normally weight residual
water for activation. The two cue experiments separate these weights. Both
strategies compete under the same canopy growth limit and retain independent
pools with shoot-supported storage. Deep access has no explicit construction
cost. These assumed traits should not be treated as calibrated root parameters.

Across 1,584 seasonal rows, maximum absolute strategy mass error was below
1.1 × 10⁻¹² g/m² and cumulative water error below 4.3 × 10⁻¹² mm. All 132
fast-only wet and dry end values matched the archived 2D.1 data exactly.
Version 2 checkpoints store the strategy order and accept version 1.
The default remains fast-only. The browser still runs H04.

## Run from the repository root

```python
from landscape.integrated import Integrated

w = Integrated(n=12, strategies=('fast', 'saver'))
w.configure(dict(weather='seasonal', climate_seed=0))
w.run(365).save('mixed-year-one.npz')
dry = w.branch()
dry.dry_until = dry.day + 730
for world in (w, dry):
    world.run(910)
    print(world.day, world.history[-1]['fast_shoots'], world.history[-1]['saver_shoots'])
```

```sh
python3 -m landscape.seasonal_competition
python3 -m landscape.seasonal_recovery
python3 -m landscape.seasonal_competition_plot
python3 -m unittest discover -s tests
```
