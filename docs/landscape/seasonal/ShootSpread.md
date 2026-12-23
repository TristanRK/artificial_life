# Version 0.2 · Why recovering shoots stay below a meal-sized cell

Recovering shoots are spread across hundreds of cells on every branch, including the ungrazed control. Spread alone does not keep a cell below a meal. The ungrazed landscape already holds meal-sized peaks at day 365. On the grazed landscapes, prior grazing has cut those peaks below a maintenance meal, and rain recovery raises them too slowly to cross 4.42 kg before the founders starve.

The check follows the same two 64 m founders as the [partial rain intake trace](PartialRainIntake.md): weather 0, placement seeds 0 and 1, on the 192 m landscape. From day 365 to day 424, each dawn records edible forage by cell on the grazed landscape, on an ungrazed control, and on a branch that stops grazing at day 365. A cell holds a maintenance meal when edible dry matter is at least 4.42 kg, about 79 g/m² of shoots. The grid has 576 cells.

| Seed | Grazed richest cell, day 365 | Ungrazed richest cell, day 365 | Grazed / ungrazed meal cells | Grazed richest cell, death day | Stopped richest cell, death day | First stopped meal | First grazed meal | Death day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 2.21 kg | 6.03 kg | 0 / 25 | 2.77 kg | 3.79 kg | 391 | 404 | 384 |
| 1 | 2.56 kg | 6.03 kg | 0 / 25 | 3.36 kg | 4.36 kg | 387 | 400 | 386 |

At day 365 the grazed landscapes hold edible forage in 194 and 198 cells. The ungrazed control holds it in 231 cells. The richest cell holds about 1.4% of grazed edible forage and 1.7% of ungrazed edible forage. Both landscapes are therefore spread. The difference is the height of the peak. The ungrazed richest cell already holds 6.03 kg and 25 cells hold a meal. The grazed richest cells hold 2.21 kg and 2.56 kg, and no cell holds a meal.

While the founders can still move, they eat the current richest cell, so the grazed peak can fall even as landscape forage rises. On day 370, seed 0 has a grazed peak of 1.78 kg against 2.58 kg on the stopped branch. Landscape edible forage on that grazed run still rises from 159 kg at day 365 to 470 kg on day 384. The extra forage is distributed across more than 400 cells. The richest grazed cell reaches only 2.77 kg by the death-day dawn.

Stopping grazing at day 365 lets the peak recover faster, but not fast enough. On the death-day dawn the stopped richest cell holds 3.79 kg and 4.36 kg, still below a meal. The first stopped meal appears on day 391 and day 387, one to seven days after death. The first grazed meal appears later, on day 404 and day 400, after the trapped founder has continued to take crumbs from one cell.

The shoots therefore remain below a meal-sized cell because grazing removed the peaks that the ungrazed landscape still holds, and because rain recovery rebuilds those peaks across many cells rather than restoring a 4.42 kg cell before starvation. The 16 m default, maturation cost and starvation rule stay unchanged. The [cell-recovery check](CellRecovery.md) later found that the richest depleted cell gains about 0.09 kg a day and crosses a meal only after death.

Regenerate the [founder summaries](shoot_spread.csv) and [daily spread censuses](shoot_spread_days.csv) with `python3 -m landscape.shoot_spread`.
