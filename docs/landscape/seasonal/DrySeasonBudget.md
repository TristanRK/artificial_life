# Version 0.2 · Dry-season consumption against plant shoot change

The dry season supplies no shoot regrowth that could offset grazing. Ungrazed shoots fall on every landscape. Grazers still die while those controls hold maintenance meals, because the limiting ration is a cell-sized meal, not the landscape total.

The comparison keeps four founders, starvation at 14 days, and reproduction off, so births cannot change herd size. Vision and travel are both 16 m or both 64 m. An ungrazed branch of the same landscape is the plant control. Edible forage is shoots above the 10 g/m² residual. A maintenance meal is 4.42 kg of edible dry matter in one cell. The first model year runs from day 60 to day 365. Wet days are 60–179; dry days are 180–364.

| Width | Range | Herd at day 180 | Wet intake | Dry intake | Ungrazed shoots, day 180 → 365 | Ungrazed edible forage, day 180 → 365 | Median extinction day |
|---|---:|---:|---:|---:|---:|---:|---:|
| 96 m | 16 m | 1 | 1,478 kg | 3.7 kg | 1,083 → 97 kg | 991 → 45 kg | 195.5 |
| 96 m | 64 m | 1 | 1,424 kg | 6.7 kg | 1,083 → 97 kg | 991 → 45 kg | 195 |
| 192 m | 16 m | 4 | 2,117 kg | 1,193 kg | 4,309 → 424 kg | 3,940 → 209 kg | 298 |
| 192 m | 64 m | 4 | 2,118 kg | 1,176 kg | 4,309 → 424 kg | 3,940 → 209 kg | 287 |

Each row pools 12 runs. All 48 runs end extinct. Landscape edible forage never falls below the four-adult herd meal of 17.7 kg on any dry day.

On the 192 m landscape the four founders are still alive at the start of the dry season. They eat about 1.2 t before extinction, while ungrazed shoots lose about 3.8 t. Plant shoot loss is therefore larger than herd consumption. Grazing still removes meal cells faster than that seasonal decline. At 16 m the median meal-cell counts on days 180, 240 and 300 are 277 / 34 / 3 on the grazed branch and 418 / 156 / 40 on the ungrazed branch. By day 300 the median herd is gone, and every ungrazed control still holds meals. At 64 m the grazed median is already 2.5 meal cells on day 240 and 0 on day 300, while the ungrazed controls remain at 156 and 40.

The 96 m herd is already reduced before that dry-season accounting begins. Median herd size at day 180 is 1, and 4 of the 12 runs at 16 m are already extinct. Wet-season intake is about 1.5 t. Grazed edible forage has fallen from the ungrazed 991 kg to 167 kg, and meal cells from 105 to 2. Dry-season intake is only a few kilograms. The same ungrazed dry-season shoot loss still matters as the later forage background: ungrazed meal cells fall from 105 to a median 3.5 by day 365, and every control still holds at least one meal. Grazed landscapes usually do not.

After extinction, total edible kilograms can recover toward the ungrazed total. Meal cells do not. Late-season forage is spread below a maintenance ration even when the landscape still holds hundreds of kilograms. The 64 m step does not create a dry-season surplus. The 16 m default, maturation cost and starvation rule stay unchanged. The [wet-season budget](WetSeasonBudget.md) later found that four founders on the 96 m landscape eat through the seasonal shoot stock before the dry season begins.

Regenerate the [budget summaries](dry_season_budget.csv) and [meal censuses](dry_season_meals.csv) with `python3 -m landscape.dry_season_budget`.
