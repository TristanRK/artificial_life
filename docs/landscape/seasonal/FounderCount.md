# Version 0.2 · Founder-count sensitivity

One founder delays extinction and carries the 96 m landscape through the wet season. It does not keep a grazer alive for two years. The lone animal still dies in the first dry season, usually with no maintenance meal inside the 16 m range.

The comparison uses one founder against four, starvation at 14 days, and reproduction off. Vision and travel stay at the 16 m default. The one-founder animal starts in the first of the same placement cells used by the four-founder herds. An ungrazed branch of the same landscape is the forage control. The follow-up runs from day 60 to day 790. A maintenance meal is 4.42 kg of edible dry matter in one cell. The four-founder rows reproduce the published 16 m wet-season intake.

| Width | Founders | Alive at day 180 | Alive at day 365 | Alive at day 425 | Two-year survivors | Median extinction day | Wet intake |
|---|---:|---:|---:|---:|---:|---:|---:|
| 96 m | 1 | 12 of 12 | 0 of 12 | 0 of 12 | 0 | 285.5 | 531 kg |
| 96 m | 4 | 8 of 12 | 0 of 12 | 0 of 12 | 0 | 195.5 | 1,478 kg |
| 192 m | 1 | 12 of 12 | 1 of 12 | 0 of 12 | 0 | 318 | 531 kg |
| 192 m | 4 | 12 of 12 | 0 of 12 | 0 of 12 | 0 | 298 | 2,117 kg |

Each row pools 12 runs. Across all 48 runs, two-year survivors remain 0. The one 192 m founder still alive at day 365 died on day 372.

The lone founder eats a median 531 kg from day 60 to day 180, matching one adult maintenance ration for those 120 days. On 96 m that leaves a median 69 meal cells at day 180, against 2 after four founders and 105 on the ungrazed branch. All 12 lone founders are still alive at day 180. Four founders still lose the wet season on that landscape: median extinction day 195.5, and 4 of 12 runs are already extinct.

The dry season still removes the lone founder. On 96 m, all 12 are alive at day 240, with a median 6.5 grazed meal cells against 33 ungrazed. By day 300 the median herd is gone. On the last dawn before extinction, 8 of 12 grazed landscapes hold no maintenance meal, every ungrazed control still holds meals, and none of the remaining meals lies within 16 m. The median nearest meal, where one remains, is 40 m.

On 192 m the lone founder also dies in the first dry season. Median extinction moves from day 298 with four founders to day 318 with one. On the last dawn, 11 of 12 grazed landscapes still hold meals, every ungrazed control holds meals, and none of those meals lies within 16 m. The median nearest meal is 66 m. Lower founder count therefore changes the wet-season outcome on 96 m and delays dry-season death. It does not put a maintenance meal inside the default daily range.

This sensitivity does not change the 16 m default, maturation cost or starvation rule. The next check is the same one-founder design with a 64 m step, because the earlier 64 m result was measured on four founders that consumed the meals they reached.

Regenerate the [run summaries](founder_count.csv), [meal censuses](founder_count_meals.csv) and [last-dawn forage](founder_count_floors.csv) with `python3 -m landscape.founder_count`.
