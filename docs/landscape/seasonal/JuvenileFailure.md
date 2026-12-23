# Version 0.2 · Why seasonal juveniles fail to grow and recover

Seasonal juvenile failure is a dry-season forage-access collapse. Lifecycle timing is too short for most births, but it is not the limiting cause. The two juveniles that lived longer than the 347-day replenished-forage maturation time still died without maturing.

The [two-year sweep](Multiyear.md) was replayed with the same four-grazer design, starvation, reproduction and 16 m directed movement. Defaults were unchanged. Each of the 53 juveniles was followed to death. An ungrazed branch of the same landscape provided the forage control.

| Measure | Result |
|---|---|
| Births on day 120, after the 60-day parental condition rule | 34 of 53 |
| Median lifespan | 168 days |
| Juveniles alive at least 347 days | 2 of 53 |
| Median reference growth | 20.1 kg of 148 kg needed |
| Juveniles that regained 90% tissue after the floor | 0 of 53 |
| First tissue floor in the dry season | 52 of 53 |
| Deaths in the dry season | 52 of 53 |
| Dawn cell edible forage at the floor, median | 0.015 kg |
| Landscape edible forage at the floor, grazed / ungrazed, median | 150 kg / 781 kg |
| Nearest maintenance-sized meal at the floor, median | 58 m |
| Maintenance meal within the 16 m travel range at the floor | 1 of 53 |
| Floor windows that ever brought such a meal within 16 m | 3 of 53 |

Most juveniles are born near the end of the first wet season, grow through the remaining rains and the first dry months, then hit the tissue floor in the dry season. At that dawn the occupied cell is already exhausted. A maintenance-sized meal still exists on the landscape, typically about 58 m away, beyond the 16 m daily range. During the following 14-day starvation window the nearest meal stays near 56 m, and 50 of 53 juveniles never see one within 16 m. All 53 reach a dawn with empty liquid and tissue stores, after which they cannot pay to move. Intake falls to crumbs, and none rebuild tissue.

The two long-lived juveniles were born in the first dry season, survived it, and grew in the second wet season. They reached 120 kg and 126 kg, short of the 185 kg adult target, then starved in the second dry season. Their nearest meals at the floor were 99 m and 40 m away. Extra calendar time therefore did not close the lifecycle. The replenished-forage control remains able to mature a juvenile; the seasonal landscape does not keep a reachable maintenance meal available long enough for that growth, or for recovery after depletion.

Adults show the same access failure: in these runs every founder also reached the tissue floor, and none recovered to 90%. Herd extinction is therefore not limited to juveniles. Travel range, starvation duration and growth cost remain experimental. This diagnosis does not change them. The next check is a matched travel-range sensitivity, still labelled experimental, before any default change or additional species.

Regenerate the [juvenile summaries](juvenile_failure.csv) with `python3 -m landscape.juvenile_diagnosis`.
