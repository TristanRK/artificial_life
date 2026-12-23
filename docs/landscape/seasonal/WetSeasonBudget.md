# Version 0.2 · Wet-season consumption against shoot change

On the 96 m landscape, four founders eat through the seasonal shoot stock before the dry season begins. After entry on day 60 the ungrazed landscape is already near its seasonal shoot high and then declines. The herd still dies while the ungrazed control holds maintenance meals.

The comparison keeps four founders, starvation at 14 days, and reproduction off. Vision and travel are both 16 m or both 64 m. An ungrazed branch of the same landscape is the plant control. Edible forage is shoots above the 10 g/m² residual. A maintenance meal is 4.42 kg of edible dry matter in one cell. The wet window after entry runs from day 60 to day 180. A full four-adult maintenance ration for those 120 days is about 2,122 kg.

| Width | Range | Opening shoots, day 60 | Ungrazed shoots, day 180 | Wet intake | Grazed plant shoot change | Herd at day 180 | Meal cells at day 180, grazed / ungrazed |
|---|---:|---:|---:|---:|---:|---:|---:|
| 96 m | 16 m | 1,373 kg | 1,083 kg | 1,478 kg | 454 kg | 1 | 2 / 105 |
| 96 m | 64 m | 1,373 kg | 1,083 kg | 1,424 kg | 439 kg | 1 | 6.5 / 105 |
| 192 m | 16 m | 5,492 kg | 4,309 kg | 2,117 kg | −195 kg | 4 | 277 / 418 |
| 192 m | 64 m | 5,492 kg | 4,309 kg | 2,118 kg | −191 kg | 4 | 282 / 418 |

Each row pools 12 runs. Landscape edible forage never falls below the four-adult herd meal of 17.7 kg on any wet day after entry.

Ungrazed shoots on the 96 m landscape are 1,382 kg at day 0, 1,373 kg at day 60 and 1,083 kg at day 180. The same decline appears on 192 m: 5,530 kg, 5,492 kg and 4,309 kg. Entry therefore happens after the seasonal shoot stock is already in place. From day 60 to day 180 the median ungrazed shoot change is −291 kg on 96 m and −1,142 kg on 192 m. Four of the six 96 m weather seeds lose shoots in that window; the median still falls.

On 96 m at 16 m the four founders eat a median 1,478 kg, about 1.11 times the opening shoot stock. Intake exceeds that opening stock on 8 of 12 runs. Grazed plants replace a median 454 kg of shoots during the same window, which is less than the amount eaten. Grazed shoots fall from 1,373 kg to 258 kg. Meal cells fall while the herd is still intact: on days 90, 120 and 150 the median grazed counts are 84.5, 26 and 4.5, against 144, 124 and 105 on the ungrazed branch. All four founders are still alive at day 150. By day 180 the median herd is 1, and 4 of 12 runs are already extinct. The ungrazed control still holds a median 105 meal cells.

The 192 m landscape carries the same four founders through the wet window. They eat a median 2,117 kg, close to the 2,122 kg maintenance ration and about 0.39 times the opening shoot stock. All four reach day 180 on every run, with a median 277 meal cells against 418 ungrazed. The later dry-season collapse on that landscape therefore starts from a herd that survived the wet season, not from a wet-season extinction.

The 64 m step does not keep the 96 m herd alive through day 180. The 16 m default, maturation cost and starvation rule stay unchanged. The [founder-count sensitivity](FounderCount.md) later found that one founder survives the 96 m wet season and still dies in the first dry season.

Regenerate the [budget summaries](wet_season_budget.csv), [meal censuses](wet_season_meals.csv) and [ungrazed shoot censuses](wet_season_plants.csv) with `python3 -m landscape.wet_season_budget`.
