# Version 0.2 · Daily recovery of the richest depleted cell

The richest depleted cell recovers by about 0.09 kg a day once grazing stops. That pace closes a 1.86–2.21 kg gap to a maintenance meal in 22 and 26 days. Both founders die before that crossing. Daily gains stay positive through the meal day, so the delay is a slow rebuild of the peak rather than a later setback.

The check follows the same two 64 m founders as the [shoot-spread check](ShootSpread.md): weather 0, placement seeds 0 and 1, on the 192 m landscape. From day 365 it tracks the cell that was richest on the stopped-grazing branch. Each dawn records edible forage in that cell on the grazed landscape, on the stopped branch, and on the ungrazed control, together with the stopped landscape maximum. A cell holds a maintenance meal when edible dry matter is at least 4.42 kg.

| Seed | Tracked cell | Opening kg | Gap to a meal | Median daily gain | Death day | Stopped kg on death day | First stopped meal | Days after death |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | (2, 13) | 2.21 | 2.21 kg | 0.088 kg | 384 | 3.79 | 391 | 7 |
| 1 | (15, 9) | 2.56 | 1.86 kg | 0.086 kg | 386 | 4.35 | 387 | 1 |

Seed 0 opens at 2.21 kg in cell (2, 13). That cell remains the stopped landscape maximum on every dawn through the meal crossing. Stopped forage rises every day to day 391, with a median gain of 0.088 kg and a range of 0.070 to 0.104 kg. On the death-day dawn the cell holds 3.79 kg. It first reaches a meal on day 391, seven days after death, at 4.50 kg.

Seed 1 opens at 2.56 kg in cell (15, 9). Stopped forage again rises every day to the meal crossing, with a median gain of 0.086 kg and a range of 0.063 to 0.096 kg. On the death-day dawn the tracked cell holds 4.35 kg and is no longer the landscape maximum; cell (12, 10) holds 4.36 kg. The tracked cell first reaches a meal on day 387, one day after death, at 4.42 kg. The stopped landscape maximum also first holds a meal on day 387.

On the grazed branch the founder eats the tracked cell on day 366, leaving 0.07 kg and 0.06 kg. That cell then stays far below a meal. On the death-day dawn it holds 0.86 kg and 0.92 kg. The ungrazed control already holds more than a meal in the matched cells at day 365.

Daily recovery therefore fails to save the founders because the depleted peak adds only about 0.09 kg a day, while the remaining gap is 1.86–2.21 kg. The 16 m default, maturation cost and starvation rule stay unchanged. The [floor-occupancy check](FloorOccupancy.md) later found that the trapped founder stays in a different cell from the one that later crosses a meal.

Regenerate the [founder summaries](cell_recovery.csv) and [daily cell records](cell_recovery_days.csv) with `python3 -m landscape.cell_recovery`.
