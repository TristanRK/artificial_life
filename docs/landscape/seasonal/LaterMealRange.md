# Version 0.2 · Later meal cells and the trapped cell

While the founders are alive, no later meal cell exists, so none lies within 64 m or within the 16 m default. After death the first grazed meals still lie outside 64 m. Seed 1's first stopped meals lie within 64 m and outside 16 m. Meals later enter both ranges, still after death.

The check follows the same two 64 m founders as the [floor-occupancy check](FloorOccupancy.md): weather 0, placement seeds 0 and 1, on the 192 m landscape. From each trapped cell it measures every cell that holds a 4.42 kg maintenance meal on the grazed landscape and on the branch that stops grazing at day 365. A cell is within range when its centre is at most 64 m, or at most 16 m, from the trapped cell.

| Seed | Trap cell | Death day | First stopped meal | Nearest stopped meal | Within 16 / 64 m | First grazed meal | Nearest grazed meal | Within 16 / 64 m | First grazed meal within 64 m | First grazed meal within 16 m |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | (13, 8) | 384 | 391 | 97 m | 0 / 0 | 404 | 68 m | 0 / 0 | 406 | 414 |
| 1 | (16, 7) | 386 | 387 | 18 m | 0 / 2 | 400 | 79 m | 0 / 0 | 401 | 411 |

On every dawn while a founder is alive, both branches hold no meal cell. Seed 0 dies on day 384. The first stopped meal appears on day 391, 97 m from (13, 8), outside both ranges. A stopped meal first enters 64 m on day 399 and 16 m on day 400. The first grazed meals appear on day 404, the nearest 68 m away, outside 64 m. A grazed meal first enters 64 m on day 406 and 16 m on day 414.

Seed 1 dies on day 386. The first stopped meals appear on day 387, 18 m and 40 m from (16, 7). Both lie within 64 m. Neither lies within 16 m. A stopped meal first enters 16 m on day 403, when the trapped cell itself reaches a meal on the stopped branch. The first grazed meal appears on day 400, 79 m away, outside 64 m. A grazed meal first enters 64 m on day 401 and 16 m on day 411.

By day 424 the grazed landscapes hold 147 and 144 meal cells, of which 41 and 56 lie within 64 m of the trap and 6 and 3 lie within 16 m. Those later meals return to the neighbourhood of the trap only after the founders have died and after the empty-store trap has already ended movement.

The later meal cells therefore do not give a living founder a reachable meal. The first grazed meals lie outside the 64 m experimental range, and seed 1's first stopped meals lie outside the 16 m default. The 16 m default, maturation cost and starvation rule stay unchanged. These checks have now established that the late 64 m founders starve because no maintenance meal is available while they live: grazing cuts the peaks, rain rebuilds those peaks too slowly, the trapped animal occupies a different cell, and the first returning grazed meals remain out of range. The remaining decision is whether to keep the current experimental rules, under which one grazer still cannot persist, or to choose which experimental parameter to revisit. No further measurement of these two founders' meal distances is needed for that decision.

Regenerate the [founder summaries](later_meal_range.csv) and [daily range records](later_meal_range_days.csv) with `python3 -m landscape.later_meal_range`.
