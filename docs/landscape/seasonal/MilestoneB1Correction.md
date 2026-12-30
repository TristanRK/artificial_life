# Milestone B1 correction · Second feeding decision

Independent review of 0194645 accepted B0 and required a bounded B1 correction. The historical B1 tables and report remain in place. The one-bout default is unchanged.

## Corrections

The second decision now uses the remaining daily allowance. A satisfied or resting animal skips the second move, exploration and meal, and the daily record stores a zero second trip. A partial meal scores the second cell with the remaining cap and the remaining path. Both directed legs keep the sight limit. Travel still uses the dawn energy left after the first leg.

Two-bout feeding now applies the same quality and selective-diet rules as one-bout feeding. A stationary meal of 5.18 kg fast shoots at quality 0.1 yields the same assimilated energy in both modes. Failed meals are counted from a positive request. Daily records keep the summed travel-tissue cost and the exploration flag from either leg.

Scenario metadata for the rerun records the effective bout count and travel buffer. The original one-bout scenario text is unchanged.

## Regression checks

The new tests cover a full first meal beside a richer cell, two equally sufficient second cells at unequal distances, vision below travel range, quality consistency, second-leg tissue spending, exploration, order-independent rationing, replay, and the daily energy and biomass checks.

## Rerun

`python3 -m landscape.b1_trials` recomputed all 48 pairs. The 48 one-bout controls matched the historical extinction, intake, travel and unmet values. Saturated animals travelled 0 m on the second leg.

| Width | Buffer MJ | Mean extinction, one / two | Mean intake kg, one / two | Mean unmet MJ, one / two | Edible kg at extinction, one / two |
| --- | ---: | ---: | ---: | ---: | ---: |
| 96 m | 0 | 195.5 / 185.8 | 1,547 / 1,580 | 3.756 / 3.717 | 165.6 / 106.5 |
| 96 m | 0.05 | 192.4 / 187.4 | 1,612 / 1,633 | 2.951 / 3.095 | 93.5 / 48.4 |
| 192 m | 0 | 300.9 / 298.5 | 3,338 / 3,408 | 2.037 / 2.003 | 300.9 / 262.4 |
| 192 m | 0.05 | 303.3 / 302.8 | 3,444 / 3,492 | 1.571 / 1.681 | 219.2 / 186.1 |

Across 48 pairs, two bouts delayed extinction in 17, advanced it in 30, and left 1 unchanged. Mean extinction moved from day 248.0 to day 243.6. Mean second intake was 122 kg and mean second travel was 898 m. Survivors remained zero at days 425 and 790.

Edible stock on matched live days was recorded only while that herd was still alive. Day 180 means were 1,696 kg for one bout and 1,736 kg for two bouts. Day 300 means were 311 kg and 246 kg. The earlier final-stock figure at day 790 included ungrazed recovery after extinction and is kept only as `edible_790_kg`.

The corrected second bout still does not keep a herd alive, and mean extinction is earlier. The null result stands. The one-bout rule remains the default. The second-bout mechanism stays experimental pending review.

## Command

```bash
python3 -m unittest tests.test_two_bout
python3 -m landscape.b1_trials
python3 -m unittest discover -s tests -q
```
