# Milestone B1 · Two feeding bouts

B0 matched the independent comparator totals, so B1 tested a selectable second bout. The kept default remains one bout.

## Policy

`GrazingTrial` accepts `bouts=1` or `bouts=2`. One bout keeps the previous move, feed, maintenance and history path. Two bouts use one 16 m daily path, independent of sight radius. Each bout charges its own path length. The sum of both meals cannot exceed the dawn physiological request. Simultaneous claims are rationed in each bout. The second decision sees the shoots left after the first bout. Maintenance, tissue, reproduction, death and the plant update still happen once. Each animal-day still writes one history row. A zero-energy animal cannot travel. Old saves load as one bout.

## Paired controls

`python3 -m landscape.b1_trials` ran 96 two-year controls: both widths, six weather seeds, two placement seeds, one or two bouts, and travel buffer off or 0.05 MJ. Reproduction stayed off and starvation stayed on.

| Policy | Survivors at day 365 | Survivors at day 730 | Mean extinction day | Mean intake kg | Mean travel m | Mean unmet MJ per animal-day |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| One bout | 0 | 0 | 248.0 | 2,485 | 5,610 | 2.579 |
| Two bouts | 0 | 0 | 246.5 | 2,527 | 7,135 | 2.628 |

Of 48 paired comparisons, two bouts delayed extinction in 20, advanced it in 25, and left 3 unchanged. Mean extinction was 194.0 versus 189.3 days on 96 m, and 302.1 versus 303.7 days on 192 m.

Two bouts raised intake slightly and travel substantially. They did not keep a herd alive, and mean unmet demand did not fall. The benefit is small and mixed. The simpler one-bout default stays.

## Command

```bash
python3 -m unittest tests.test_two_bout
python3 -m landscape.b1_trials
```
