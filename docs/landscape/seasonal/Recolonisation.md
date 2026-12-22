# 2D.3 · Recovery from neighbours and local tissue

## Findings

Dispersal restored vegetation after complete clearance. The conservative
strategy also colonised more widely in the first season. These treatments
do not support a fast-grower colonisation advantage under equal investment
rules. Donor availability, arrival distance, moisture and post-arrival growth
all affect observed coverage. A test of establishment per unit of introduced
mass would need matched propagule inputs.

![Active gap cells at each wet season end](recolonisation.png)

Lines show mean active cells out of 16 across six weather sequences.
The shaded interval marks rain exclusion. The stop branch coincides with
both routes through year four. Both no-movement and paid barrier controls
remained entirely empty after clearance and are omitted from the figure.

Active cell counts across six landscapes (96 observations per census)

| Route after clearance | Fast Y2 | Saver Y2 | Fast Y6 | Saver Y6 |
|---|---:|---:|---:|---:|
| Runners | 10 | 59 | 2 | 91 |
| Seeds | 25 | 89 | 0 | 96 |
| Both | 23 | 85 | 1 | 96 |
| Both through year 4 | 23 | 85 | 0 | 78 |

Seeds reached the centre more effectively. Median saver shoots in the
inner four cells at the first wet season end were 2.12 g/m² with seeds
and 0.0074 with runners. Ranges and eligibility rules differ between routes.
The gap is a single location in one terrain. Cell counts are descriptive,
not independent trials. Low shoot coverage is distinct from extinction.
For example, in year six the fast strategy had zero active cells with seeds
alone, yet 28 of 96 retained some living mass.

With clearance and two failed wet seasons, both routes together produced
62 active saver cells when rain returned in year four. By year six there
were 96 with continued movement and 56 when it stopped after year four.
In the drought-only case, the paid barrier still allowed 75 active saver
cells in year six through local persistence or regrowth alone.

Coverage and biomass can move in opposite directions. After clearance alone,
stopping movement yielded 78 active saver cells with median gap shoots of
60.89 g/m² in year six. Continuing yielded 96 cells and 55.50 g/m².
Display both quantities separately in the lab.

Across 144 branches, maximum absolute seasonal mass residual per strategy
was below 4.8 × 10⁻¹³ g/m² and cumulative water residual below 4.9 × 10⁻¹² mm.
Reproductive spending matched establishment plus losses to within
5.4 × 10⁻¹⁵ g/m² per strategy and season.

## Design

Use the [seasonal competition](SeasonalCompetition.md) mixed stand, terrain
seed zero and six weather sequences. Each treatment starts after one year
without movement. The 12 × 12 grid has equal-area cells. The central 4 × 4
square is the observation area even when left intact. The four events are
no intervention, clearance, rain exclusion in years 2 and 3, and both.
Clearance transfers shoots, reserves and dormant tissue to litter without
changing water or soil. Every cleared cell starts with zero live tissue.

Compare six treatments under each event.

- **Off** retains the original local dynamics without reproductive costs.
- **Blocked** charges for both routes everywhere but rejects arrivals into
  the central square. This includes redistribution within the square.
- **Runners** transfer vegetative mass to four edge neighbours. Only cells
  with less than 1 g/m² of that strategy's shoots after investment can accept it.
- **Seeds** reach all twelve cells one or two edge steps away, including
  diagonals. Seeds can reinforce occupied stands.
- **Both** divides the same budget equally between routes.
- **Stop** uses both through year four, then disables transfer and its cost.
  This tests self-maintenance. Stopping also removes donor expense, so a
  biomass difference alone cannot identify dependence on immigration.

## Accounting and assumptions

At the end of days 30, 60, 90, 120, 150 and 180 of each model year, each
strategy invests 5% of shoots above 5 g/m². Both use identical rules. The
calendar stays fixed even if rainfall fails. All donors pay before recruitment.
Transfers are synchronous. Edge losses become litter at the donor. Rejected
mass becomes litter at the recipient. No wraparound, seed bank or external
immigration is assumed. Ranges are grid-relative for this experiment. Do not
transfer the movement rates to another mesh without defining physical distances.

Following the [earlier gap experiment](Recovery.md), shared establishment
capacity is 2 g/m² multiplied by available canopy space and by upper soil
water divided by 10 mm, capped at one. Eligible arrivals share capacity in
proportion to incoming mass. Allocations below 0.02 g/m² per strategy fail.
Successful recruits receive 60% shoots, 30% reserves and 10% dormant mass.
These are synthetic choices. They do not identify field seed or runner rates.

[Seasonal records](recolonisation.csv) report mean shoot density in g/m² in
the square, its inner four cells and the entire valley. Active counts require
more than 0.01 g/m² of shoots. Living counts apply that threshold to all
live tissue. Empty counts require exactly zero live tissue. A low census
does not force extinction. Investment, establishment and failed transfers
are seasonal totals of landscape means. History records pulse costs separately
from daily mortality. The cumulative water error is in mm.

## Reproduction

Run from the repository root with the native routing library built.

```python
from landscape.integrated import Integrated
from landscape.dispersal import clear

w = Integrated(n=12, strategies=('fast', 'saver'))
w.configure(dict(weather='seasonal', climate_seed=0))
w.run(365)
clear(w.plants)
w.set_movement('both')
blocked = w.branch()
blocked.set_movement('both', barrier=(4,8,4,8))
for branch in (w, blocked):
    branch.run(180)
    print(branch.plants[0,:,4:8,4:8].mean(axis=(1,2)))
```

```sh
python3 -m landscape.recolonisation_trials
python3 -m landscape.recolonisation_plot
python3 -m unittest discover -s tests
```
