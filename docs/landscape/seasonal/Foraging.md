# Phase 3B · Local perception and autonomous foraging

Resource-directed movement improved intake and led to more shared feeding
locations in crowded runs. Grazers never sense other animals. Shared
destinations are consistent with responses to common resources. This
experiment provides no evidence of social attraction or herd coordination.

![Daily means across 24 matched landscapes per policy with 12 animals](foraging.png)

The plots show daily means for 12 grazers. All policies share the same
[feeding model](Grazing.md). The following means use 30 days per run.
Deficit counts animal-days with unmet maintenance above 10⁻⁸ MJ. Sharing
counts animal-days with at least one other animal in the destination cell.

| Animals | Policy | Intake per animal (kg dry matter) | Distance per animal (m) | Deficit | Sharing |
|---:|---|---:|---:|---:|---:|
| 1 | Stationary | 8.11 | 0 | 91.0% | 0% |
| 1 | Random | 82.20 | 215 | 36.3% | 0% |
| 1 | Directed | 138.55 | 207 | 0% | 0% |
| 4 | Stationary | 8.31 | 0 | 90.9% | 0% |
| 4 | Random | 57.87 | 162 | 53.9% | 0.6% |
| 4 | Directed | 136.47 | 231 | 0.4% | 7.6% |
| 12 | Stationary | 8.10 | 0 | 91.0% | 0% |
| 12 | Random | 38.21 | 113 | 68.5% | 17.0% |
| 12 | Directed | 79.63 | 175 | 38.0% | 35.6% |

## Movement and limits

Positions are cell centres on the 96 m square. Convert zero-based row
and column to metres with x = 8 × (column + 0.5) and y = 8 × (row + 0.5).
Each animal chooses once at dawn. The closed boundary excludes destinations
outside the landscape. The maximum daily step and local sight radius are
both 16 m. This deliberately short step tests feeding decisions at patch
scale. It is not a calibrated daily wildebeest travel distance.

- Stationary animals stay in place. Random animals draw uniformly among
  reachable, affordable cells, including their current cell.
- Directed grazers choose the highest expected usable energy less travel
  cost within sight. They cap potential intake by their pre-trip request.
  On 10% of decisions they sample as random walkers, which can take them
  beyond sight if the movement budget exceeds vision. Ties are random.
- The daily decision uses the same dawn forage for all animals. Charge
  2 × 10⁻⁶ MJ per kg body mass per metre from current reserves before
  feeding. At arrival, recompute requests and share the shoots above
  10 g/m² stubble. Growth and hydrology follow feeding. Name-sorted choices
  make list order irrelevant. Checkpoints preserve the movement generator.

All movement parameters are experimental. A depleted animal cannot pay
even for one step. The [free-travel check](foraging_free.csv) removes
this constraint and also changes score ties. For 12 animals, random and
directed intake rose to 70.73 and 91.73 kg respectively. Sharing was 6.8%
and 44.8%. For the paid case, mean direct travel expenditure was only
0.042 and 0.065 MJ over 30 days. Affordability at zero energy can matter
more than total travel expenditure. Deficits do not kill animals. Absence
of movement after depletion must not be interpreted as a behavioural choice.

## Protocol and replay

[Paid daily records](foraging.csv) use terrain seed zero, six weather
sequences and four placement and movement seeds crossed with each weather.
Each of the 24 matched starts uses distinct initial cells, with smaller
groups taking the first positions of the larger group. This differs from
the fixed shared cell in Phase 3A. Run for 30 days after 120 days of mixed
vegetation growth with both dispersal routes. Each row is a landscape-day.
Intake, distance, travel, energy and deficit MJ are per-animal means.
Deficient and shared are counts. Occupied counts distinct animal locations.
The 216 paid and 144 free runs are conditional on one small terrain.

The stationary setting reproduced all 2,700 intake and 1,260 landscape records
from Phase 3A on their original fields. The browser lab remains plant-only.

```python
from landscape.foraging import Movement
from landscape.grazing import Grazer, GrazingTrial
from landscape.integrated import Integrated

w = Integrated(n=12, strategies=('fast', 'saver'), movement='both')
w.configure(dict(weather='seasonal', climate_seed=0))
trial = GrazingTrial(w.run(120), [Grazer('A',5,5), Grazer('B',5,7)],
                     movement=Movement('directed'), seed=100)
trial.run(10).save('foraging.zip')
continued = GrazingTrial.load('foraging.zip').run(20)
print(continued.history[-1])
```

```sh
python3 -m landscape.foraging_trials
python3 -m landscape.foraging_plot
python3 -m unittest discover -s tests
```
