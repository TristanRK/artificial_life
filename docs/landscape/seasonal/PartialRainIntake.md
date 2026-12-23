# Version 0.2 · Partial rain intake of the late 64 m founders

The two 64 m founders that still hold tissue at day 365 eat the richest cell within 64 m on every mobile day. That cell stays below a maintenance meal. Tissue covers the energy gap until the floor. After that, empty stores stop movement, and the animal eats only the crumbs left in the cell it last emptied.

The check follows weather 0, placement seeds 0 and 1, on the 192 m landscape. Vision and travel stay at 64 m for these experimental runs. Starvation stays at 14 days. Reproduction stays off. Day 365 opens the second model year. A maintenance meal is 4.42 kg of edible dry matter, worth 33.35 MJ. The adult intake request is 5.18 kg.

| Seed | Condition at day 365 | Tissue at day 365 | Mobile days | Days after the floor | Highest intake | Highest cell within 64 m | Floor day | Death day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.22 | 110 MJ | 6 | 13 | 2.28 kg | 2.48 kg | 370 | 384 |
| 1 | 0.21 | 102 MJ | 8 | 13 | 2.67 kg | 3.14 kg | 372 | 386 |

Both founders start day 365 with empty liquid reserves. On every mobile day, intake equals the accessible forage in the feeding cell and equals the richest cell within 64 m. The animal therefore already reaches the best cell in range and eats what that cell holds. That amount is below 4.42 kg on every day of the follow-up. Assimilated energy on those mobile days has a median of 13.9 MJ for seed 0 and 19.3 MJ for seed 1. Travel costs at most 0.020 MJ. Tissue pays the rest of maintenance.

Seed 0 reaches the tissue floor on day 370, after eating 1.78 kg and leaving 8.07 MJ of maintenance unpaid. Seed 1 reaches the floor on day 372, after eating 2.24 kg and leaving 13.79 MJ unpaid. From the next dawn, distance is 0. The richest cell within 64 m continues to recover, reaching 2.48 kg and 3.14 kg, but the animal cannot pay to leave the cell it last emptied. Daily intake falls to about 0.03–0.07 kg, and unmet maintenance stays above 32 MJ. Both die 14 days after the floor.

Partial rain intake therefore does not fail because a maintenance meal sits just outside the day's path. While the animal can move, the best cell in range is already below that meal. After the floor, the same empty-store trap seen in the earlier forage studies keeps it from the recovering cells, which themselves remain below a maintenance meal until after death. The 16 m default, maturation cost and starvation rule stay unchanged. The [shoot-spread check](ShootSpread.md) later found that the ungrazed landscape still holds meal-sized peaks, while grazing has cut the grazed peaks below a meal.

Regenerate the [founder summaries](partial_rain_intake.csv) and [daily intake records](partial_rain_days.csv) with `python3 -m landscape.partial_rain_intake`.
