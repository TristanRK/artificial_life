# Phase 3H · Experimental starvation mortality

Grazers die at the end of a day if their mobilisable tissue is exhausted and they have had unpaid maintenance at that tissue floor for 14 consecutive days. An adequately fed day interrupts the streak. Deaths record day, cause, location and remaining body mass and energy. Carcass material is outside the simulated plant and soil pools. No carcass recycling is represented.

In Ecosystem, enable **Experimental starvation mortality (14 days)** before pressing **Release grazers**. You can also enable **Protect travel energy** for that herd. The experiment and control retain their own death logs and counters through branches and checkpoints. With the option off, a grazer can remain stationary and depleted indefinitely as in earlier experiments.

## Four-grazer comparison

Each treatment follows four initially healthy grazers from day 60 for 365 days, crossing six weather seeds with two placement and decision seeds. The 48 runs compare two landscape widths and a protected travel balance of 0 or 0.05 MJ. All runs enable the 14-day rule.

| Width | Protection | Deaths | Mean day of first death |
|---|---:|---:|---:|
| 96 m | 0 MJ | 48 of 48 | 167.0 |
| 96 m | 0.05 MJ | 48 of 48 | 167.0 |
| 192 m | 0 MJ | 48 of 48 | 264.9 |
| 192 m | 0.05 MJ | 48 of 48 | 266.3 |

The wider landscape delayed the first death by about 100 model days. Protection did little to change the first death date under this particular threshold and all groups eventually died. A prolonged shortfall that becomes fatal before forage returns leaves little opportunity for the buffer to aid recovery. The threshold is an illustrative model assumption. Sensitivity to its duration and real survival evidence remain open. [Experimental reproduction](Reproduction.md) and [food-funded maturation](Maturation.md) continue the lifecycle as opt-in rules. Seasonal herds still collapse in the recorded annual sweeps.

Reproduce the [run summaries](starvation_trials.csv) with `python3 -m landscape.starvation_trials`.
