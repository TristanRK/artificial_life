# Phase 3C · Hunger, food choice and the cost of leaving

**Retain directed movement as the baseline.** At high density, keeping enough energy to leave a depleted cell reduced the severity of shortages. The more complex behaviour had no consistent advantage once both policies could keep moving.

![Paired daily deficits for twelve grazers](hunger.png)

## Mean daily maintenance shortfall per grazer (MJ)

| Rule | 1 grazer | 4 grazers | 12 grazers |
|---|---:|---:|---:|
| Directed | 0 | 0.121 | 11.891 |
| Directed with buffer | 0 | 0.035 | 8.924 |
| Adaptive | 0.061 | 2.214 | 12.726 |
| Adaptive with buffer | 0.061 | 0.650 | 8.765 |
| Quality contrast, directed | 0 | 0.538 | 13.499 |
| Quality contrast, adaptive | 0 | 3.615 | 14.736 |
| Quality contrast, adaptive with buffer | 0 | 0.744 | 9.870 |

At 12 grazers the directed buffer reduced deficits in 24 of 24 paired runs. Travel increased from 5.83 to 9.88 m/day and intake from 2.65 to 3.02 kg dry matter/day. The fraction of animal-days with any deficit rose from 37.95% to 40.86%. Smaller deficits can still be frequent. Buffered adaptive beat buffered directed in only 11 pairs. The 24 pairs share six weather sequences.

In the quality experiment a lone adaptive grazer took 55% of its dry matter from fast plants versus 29% for directed. This checks selection under imposed rewards. Actual relative food quality is unknown. The quality treatments lack a buffered directed comparison.

## Design and interpretation

After 120 days on the mixed 96 m square, cross six seasonal seeds with four placement and decision seeds, three densities and seven rules. Start in distinct cells. Follow 504 runs for 30 days. The [daily data](hunger.csv) give individual means within each run and day, with deficient and depleted expressed as fractions and water error measured across the world. All 2,160 directed rows reproduce [Phase 3B](Foraging.md) for intake, distance, travel cost, reserve, unmet demand and deficiency after converting counts to fractions.

Adaptive grazers skip feeding and walking at 90% reserve while paying full daily maintenance. Hunger is the empty fraction of capacity. Random search probability is 0.1 times one plus hunger, plus 0.15 per consecutive requested meal below maintenance, up to three meals. Otherwise animals maximise estimated food energy less travel cost weighted by one plus four times reserve fullness. They cannot anticipate competitors. Food is shared proportionally to requests. With quality enabled, fast and saver energy yields change by +10% and −10% respectively. Adaptive animals take accessible fast tissue first. Both rules conservatively cap requests using the highest possible yield even if that food is absent.

The experimental buffer retains up to 0.05 MJ of existing energy before paying maintenance. Any unpaid demand is recorded. Travel is paid before feeding. An animal starting at zero still needs local food to move again. A protected balance prevents zero by construction, so depletion alone cannot measure welfare. Unmet demand does not yet accumulate as tissue loss.

The [wildebeest locomotion study](https://rvc-repository.worktribe.com/previewfile/1385428/11790.pdf) estimates incremental walking cost of 0.379 MJ/km at 220 kg. Our coefficient gives 0.44 MJ/km at that mass and 0.37 at 185 kg. The 16 m daily step represents a local feeding decision only. Field travel spans kilometres. The [Phase 3A](Grazing.md) 33.35 MJ/day allowance may already include activity. Rest, reserve size and buffer are experimental assumptions.

Next test cumulative body condition and recovery under controlled food restriction before assigning mortality or reproduction.

## Reproduce from the repository root

```sh
python3 -m landscape.hunger_trials
python3 -m landscape.hunger_plot
python3 -m unittest discover -s tests
```
