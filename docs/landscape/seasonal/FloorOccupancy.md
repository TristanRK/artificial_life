# Version 0.2 · Founder occupancy after the tissue floor

After the tissue floor, neither founder occupies the cell that later crosses a meal. Each animal stays in the cell it last emptied, eating crumbs, while the later meal appears in a different cell after death.

The check follows the same two 64 m founders as the [cell-recovery check](CellRecovery.md): weather 0, placement seeds 0 and 1, on the 192 m landscape. From day 365 it records the founder's cell, the edible forage in that cell, and the first cells that reach a 4.42 kg maintenance meal on the grazed landscape and on the branch that stops grazing at day 365.

| Seed | Floor day | First trapped dawn | Occupied cell | Occupied grazed kg, last alive dawn | First stopped meal | Nearest stopped meal cell | Distance | First grazed meal | Nearest grazed meal cell | Distance | Death day |
|---|---:|---:|---|---:|---:|---|---:|---:|---|---:|---:|
| 0 | 370 | 371 | (13, 8) | 0.03 kg | 391 | (2, 13) | 97 m | 404 | (7, 2) | 68 m | 384 |
| 1 | 372 | 373 | (16, 7) | 0.03 kg | 387 | (15, 9) | 18 m | 400 | (23, 14) | 79 m | 386 |

Seed 0 reaches the tissue floor on day 370 and is trapped at (13, 8) from day 371 until death. That cell holds 0.07 kg of grazed forage on the first trapped dawn and 0.03 kg on the last alive dawn. With grazing stopped, the same cell holds 1.85 kg and then 2.76 kg, still below a meal. The first stopped meal appears on day 391 in cell (2, 13), 97 m away. The first grazed meals appear on day 404 in cells (7, 2) and (23, 14), 68 m and 93 m from the trap.

Seed 1 reaches the floor on day 372 and is trapped at (16, 7) from day 373 until death. Grazed forage in that cell falls from 0.07 kg to 0.03 kg. The stopped branch holds 2.31 kg and then 3.32 kg there. The first stopped meals appear on day 387 in cells (15, 9) and (12, 10), 18 m and 40 m from the trap. The first grazed meal appears on day 400 in cell (23, 14), 79 m away.

On every trapped dawn the founder occupies one cell, and that cell holds no meal on either branch. The occupied cell itself first holds a stopped meal on day 403 for both founders, twelve and seventeen days after death. On the grazed landscape the occupied cell stays below a meal through day 424.

The later meal therefore does not form under the trapped founder. The 16 m default, maturation cost and starvation rule stay unchanged. The [later-meal range check](LaterMealRange.md) later found that the first grazed meals lie outside 64 m of the trapped cell, and that seed 1's first stopped meals lie outside the 16 m default.

Regenerate the [founder summaries](floor_occupancy.csv) and [daily occupancy records](floor_occupancy_days.csv) with `python3 -m landscape.floor_occupancy`.
