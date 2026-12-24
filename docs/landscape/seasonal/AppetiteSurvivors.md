# Version 0.2 · Why the appetite-1.0 juveniles persist without maturing

The three juveniles persist because each is left alone after the rest of the herd dies, and the landscape still supplies meals. They do not mature because the 1.0 intake ceiling cannot fund adult mass inside the two-year window. The 1.4 default stays in place.

The check replays the three [juvenile appetite](JuvenileAppetite.md) survivors: weather 0 seed 0, weather 1 seed 1 and weather 2 seed 1, on the 192 m landscape, with multiplier 1.0. Vision and travel stayed at 16 m. Starvation stayed at 14 days. Growth cost stayed at 12 MJ/kg. A replenished-forage control isolates one juvenile and restores its cell each day. The matched 1.4 runs on the same three landscapes provide the default comparison.

| Weather | Seed | Juvenile | Birth day | Lone from | Growth | Days with growth | Max daily growth | End reference mass | Tissue at day 790 | Matched 1.4 death |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | birth-2 | 120 | 378 | 15.6 kg | 188 of 670 | 0.13 kg | 52.6 kg | 138 MJ | 304 |
| 1 | 1 | birth-1 | 120 | 375 | 13.5 kg | 168 of 670 | 0.11 kg | 50.5 kg | 124 MJ | 303 |
| 2 | 1 | birth-2 | 120 | 343 | 31.9 kg | 340 of 670 | 0.16 kg | 68.9 kg | 0 MJ | 351 |

Each survivor asks for its full 1.0 intake ceiling on every dawn. That ceiling is 2.8% of current reference mass, so a 37 kg newborn can request 1.04 kg. Maintenance for that newborn is about 0.88 kg. The remaining surplus is too small to reach the 0.5 kg daily growth cap. Across the three animals, daily growth never exceeds 0.16 kg. Weather 0 seed 0 grows nothing before it is alone. The other two grow 1.7 kg and 2.7 kg before becoming the lone animal, then 11.8 kg and 29.2 kg afterwards.

The replenished 1.0 control never builds 0.5 kg in a day. Its largest daily gain is 0.35 kg, and it needs 949 days from birth to mature. The earliest birth in these runs is day 60, so even that control would mature on day 1009, after the two-year window that ends on day 790. A day-120 birth would need until day 1069. After 670 replenished days the control juvenile weighs 109 kg. The seasonal survivors weigh 51 to 69 kg. The default 1.4 control still matures in 347 days.

Persistence is a different question from maturation. On the matched 1.4 landscapes, the same birth names die on days 304, 303 and 351, during the first dry season. At multiplier 1.0 the rest of each herd still dies, on days 255 to 378, but one juvenile remains. From then on it is the only grazer. Adult-sized meals are present on 663, 554 and 584 of its 670 dawns, and within 16 m on 419, 375 and 376 of those dawns. Two survivors still hold tissue at day 790. Weather 2 seed 1 reaches the tissue floor on day 787, with 0.03 kg in the occupied cell and the nearest adult meal 41 m away.

The three juveniles therefore persist as lone, slow-growing animals, and they cannot mature before day 790 under the 1.0 ceiling. The 1.4 multiplier remains an experimental choice. The 16 m default, intake ceiling, tissue reserve, 12 MJ/kg growth cost and 14-day starvation rule stay unchanged. The [appetite follow-up](AppetiteFollow.md) later found that all three die of starvation after day 790, without maturing.

Regenerate the [survivor summaries](appetite_survivors.csv) with `python3 -m landscape.appetite_survivors`.
