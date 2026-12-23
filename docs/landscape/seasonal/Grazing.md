# Phase 3A · Feeding in a fixed cell

**A single 8 m square did not sustain the reference grazer.** Limited forage
and competing consumers now affect individual intake and energy reserves.
The next experiment should allow movement while retaining these stationary
controls. This headless test does not estimate carrying capacity or survival.

![Local vegetation and per-animal budgets](grazing.png)

Lines are medians and bands are ranges across six weather sequences. The left
panel shows end-of-day vegetation over 30 days. The other panels show each
animal's intake and closing energy balance for the first eight days. The
four grazers have identical requests and share the same cell.

## Reference and choices

[Shepstone et al. (2025), Appendix 2, blue wildebeest female row](https://repository.up.ac.za/server/api/core/bitstreams/428e64c2-a18e-48a6-b00c-76705039abe9/content)
gives a 185 kg female, 33.35 MJ/day metabolisable energy requirement,
dry matter intake of 2.39% of body mass and estimated 51% apparent dry-season
digestibility. The male estimates are 235 kg, 39.21 MJ/day and 2.21%.
These are stocking-model estimates. Their 87% grass and 13% browse diet is
simplified here to the two available shoot pools. An independent
[Etosha study, p. 376](https://the-eis.com/elibrary/sites/default/files/downloads/literature/Behavioural%20and%20eco_physiological%20studies%20on%20blue%20wildebeest%20Connochaetes%20taurinus%20at%20the%20Etosha%20National%20Park%20V1.pdf#page=376)
estimates 4.36 kg dry forage per individual per day across a population.
It is a scale check only.

For this prototype plant grams are interpreted as dry matter. Female reference
intake is 4.4215 kg/day. Dividing daily requirement by this intake gives
7.54 MJ metabolisable energy per kg ingested at reference digestibility.
This yield is derived from the same intake and requirement, so agreement is
built in. The daily ceiling of 2.8% (5.18 kg), buffer capacity of three days
and half-full initial buffer are experimental choices. Fixed body mass sets
the intake ceiling. Energy demand is an independent trait. No growth, movement,
protein, drinking, reproduction, body-mass change or death is simulated.

## Accounting

One dawn feeding bout precedes vegetation growth, hydrology and dispersal.
All initially co-located consumers compete simultaneously. Their combined
accessible dry matter is the positive difference between shoot density and
stubble times 64 m² divided by 1,000. Each requests enough food for today's
metabolism and missing buffer, bounded by its ceiling. If oversubscribed,
requests receive equal proportional reductions. Plant strategies contribute
in proportion to live shoot mass. No reserve, dormant tissue or litter is eaten.

The [individual ledger](grazer_intake.csv) records presence, accessible mass
and realised kg by strategy. Accessible mass is shared and repeated for each
animal. Sum actual consumption only. Presence is a cell co-occurrence proxy,
not a measured encounter. The [landscape ledger](grazer_landscape.csv)
reports local and valley-wide shoot densities and the water residual.

- For each plant strategy, opening mass including litter plus growth equals
  closing mass plus respiration and intake. The daily check uses kg.
- Intake equals apparent digested dry matter plus faecal dry matter. Both
  exit the plant system. Neither is added to litter or recycled in this phase.
- Opening energy plus metabolisable energy equals actual expenditure plus
  closing energy. Unmet demand is reported separately. This balance begins
  at metabolisable energy and excludes gross feed energy losses.

An animal with an exhausted buffer continues requesting food to expose
deficits. Results after the first deficit describe a demand experiment,
without predicting that the animal would remain alive.

## Stationary trials

Use the [12 × 12 reference](Readiness.md), both vegetation strategies and
both dispersal routes from day zero. Hold terrain at seed zero. Branch on
day 120 for weather seeds 0–5. Compare the same fixed cell (zero-based row
5, column 5) with zero, one or four grazers. No searching or immigration of
animals occurs. Values are per animal. First deficit is the first day on
which available energy and the buffer cannot cover the daily requirement.

| Stubble g/m² | First deficit, one | First deficit, four | Median 30-day kg, one | Median 30-day kg each, four |
|---|---:|---:|---:|---:|
| 0 | 4–6 | 3 | 11.76 | 2.89 |
| 10 | 4–5 | 3 | 12.12 | 3.00 |
| 20 | 4–5 | 3 | 12.36 | 3.07 |

At 10 g/m², the median day-150 local shoot density was 196.97 g/m² without
grazers and about 11.7 g/m² under either grazing treatment. More stubble
slightly increased cumulative intake in this test. The design cannot
distinguish improved regrowth from changes in water feedback and arrivals.

## Reproduce

```sh
python3 -m landscape.grazing_trials
python3 -m landscape.grazing_plot
python3 -m unittest discover -s tests
```

```python
from landscape.integrated import Integrated
from landscape.grazing import Grazer, GrazingTrial

w = Integrated(n=12, strategies=('fast', 'saver'), movement='both')
w.configure(dict(weather='seasonal', climate_seed=0))
w.run(120)
control = w.branch().run(30)
trial = GrazingTrial(w, [Grazer('A', 5, 5)]).run(10)
trial.save('grazer-day130.zip')
resumed = GrazingTrial.load('grazer-day130.zip').run(20)
print(resumed.history[-1])
```
