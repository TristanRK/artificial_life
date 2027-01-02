# Milestone C3.1 · Seasonal timing, recovery and local stranding

C3.1 follows the [C3 review](MilestoneC3Review.md). App defaults stay in place. Weather seeds 6 and 7 remain reserved. C4 mechanisms are not started. Original C3 files remain unchanged, including the old `next_rain` labels on dawns from 365.

## Season correction

Season labels now follow the forcing calendar in `landscape/weather.py`. Configured wet days are 180. Year and phase stay separate. Dawn 179 is wet year 1, dawn 180 is dry year 1, dawn 365 is wet year 2, dawn 545 is dry year 2, and dawn 730 is wet year 3. A wet window includes days without rain.

Corrected daily animal rows are in `milestone_c31_days.csv`. Corrected daily withdrawal rows are in `milestone_c31_withdrawals.csv`. Survival, intake, paths, unpaid maintenance, reserve and tissue matched the original C3 daily records. Withdrawal unmet kg, longest shortage, first shortage and carryover matched the original C3 summaries.

## Independent shortage counts

Placement 0 counts below match the review. Placement 1 withdrawal histories were identical. Across these 12 schedules, 253 of 550 shortage days fall inside wet windows. Every first shortage starts in a dry window.

| Weather | Policy | Wet 60–179 | Dry 180–364 | Wet 365–544 | Dry 545–729 | Wet 730–789 | Unmet kg | Longest | Carryover 365 | Carryover 730 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | Richest | 0 | 0 | 0 | 15 | 14 | 110.67 | 29 | 80.32 | 0.39 |
| 0 | Proportional | 0 | 0 | 0 | 11 | 15 | 94.08 | 26 | 131.37 | 0.47 |
| 1 | Richest | 0 | 3 | 2 | 12 | 12 | 107.62 | 24 | 0.45 | 0.39 |
| 1 | Proportional | 0 | 0 | 0 | 15 | 13 | 105.23 | 28 | 20.30 | 0.33 |
| 2 | Richest | 0 | 0 | 0 | 11 | 15 | 94.98 | 26 | 55.54 | 0.41 |
| 2 | Proportional | 0 | 0 | 0 | 8 | 16 | 84.73 | 24 | 87.29 | 0.60 |
| 3 | Richest | 0 | 43 | 60 | 0 | 0 | 383.07 | 102 | 0.44 | 361.42 |
| 3 | Proportional | 0 | 32 | 59 | 0 | 0 | 331.10 | 90 | 0.34 | 364.24 |
| 4 | Richest | 0 | 43 | 14 | 0 | 0 | 215.23 | 57 | 0.45 | 246.96 |
| 4 | Proportional | 0 | 34 | 13 | 0 | 0 | 182.25 | 47 | 0.35 | 150.07 |
| 5 | Richest | 0 | 42 | 10 | 0 | 0 | 193.31 | 52 | 0.62 | 421.12 |
| 5 | Proportional | 0 | 28 | 10 | 0 | 0 | 141.25 | 38 | 0.35 | 223.10 |

The longest shortages on weather 0–2 cross dawn 730 into the next wet window. Weather 3–5 shortages cross dawn 365. Weather 1 richest-first also has a five-day shortage from dawn 362 to 366.

## Rainfall and shoot recovery

All withdrawal episodes ended. Shoot stock above stubble returned to a meal one dawn after each episode.

Weather 0–2 late shortages start in the second dry window and continue after the first rain of the next wet window. On weather 0 richest-first the shortage runs dawn 715–743, first rain is dawn 737, and a meal returns on dawn 744. Weather 1 richest-first dawn 362 stock was 1.22 kg with no rain. The shortage continued through wet dawn 365, when 25.81 mm fell, and through dawn 366. A meal returned on dawn 367 after 29.22 mm on that dawn.

Weather 3–5 shortages start in the first dry window. Rain after dawn 365 did not restore a meal immediately. Weather 3 richest-first stayed short through dawn 423. First rain in that episode was dawn 366. Stock was 2.49 kg on dawn 423 and 5.06 kg on dawn 424. A one-day shortage returned on dawn 425 after 25.51 mm, then a meal returned on dawn 426.

## Paid maintenance and body condition

Every animal unpaid-maintenance episode is unfinished. Caps and local routes died after 14 unpaid days. Unlimited pooling on weather 0–2 resumed paid maintenance, then restored reserves, and still ended with tissue below capacity.

| Weather | First unpaid | First paid | Reserve restored | 14 paid days | Tissue at 790 | Tissue restored |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 0 | 735 | 744 | 762 | 757 | 110.54 MJ | no |
| 1 | 741 | 742 | 759 | 755 | 120.20 MJ | no |
| 2 | 739 | 745 | 762 | 758 | 110.18 MJ | no |

Tissue capacity is 487.66 MJ. The C3 `recovered` flag stays true on later paid days and does not mean tissue was restored. Unlimited unpaid days on weather 0 and 2 sat inside the wet window that starts on dawn 730.

## Local stranding

Weather 5 placement 1 died on day 228. The daily trace matched the original local path and intake. On dawn 227 the founder stood on cell 0:0 with 1,474.11 kg edible stock on the grid and 0 kg within 16 m. Dawn energy was 0, intake was 0, and the only affordable path stayed on the origin.

The founder reached cell 0:0 by dawn 209. Local edible stock fell to 0 on dawn 210, while global stock was still 2,116.77 kg. First unpaid maintenance was dawn 214, with 1,932.30 kg still on the grid. From dawn 215 energy stayed 0 and only the origin path remained affordable. Fixed richest-first withdrawal on the same weather and placement still held 1,386.04 kg on dawn 227 and did not miss a meal until dawn 323.

Weather 3 unlimited pooling died on day 355 with dawn stock already below 1 kg. That death follows global depletion. The weather 5 local death follows an empty neighbourhood while the grid still held a meal.

## Paired outcomes

Named controls are the one-bout baseline and unlimited global pooling. No pair both survived. Unlimited pooling rescued weather 0–2 against the baseline on both placements, six rescues in total. Caps and the local route both died with the baseline. Against unlimited pooling, caps and the local route harmed weather 0–2 and both died on weather 3–5. A local survivor would not have been counted as a rescue.

Daily duplicate checks matched all 24 global weather-arm pairs. Local daily histories differed on every weather block.

## Decision

Seasonal shortage accounting is corrected. Local stranding remains a separate access failure. Before selecting a mechanism, review movement scale and seasonal edible forage in C4. Weather 6–7 stay reserved.

## Replay commands

```bash
python3 -m unittest tests.test_c31_seasonal tests.test_c3_feeding
python3 -m landscape.c31_seasonal
```

## Files

- Findings: `MilestoneC3.1.md`
- Corrected daily animals: `milestone_c31_days.csv`
- Corrected daily withdrawals: `milestone_c31_withdrawals.csv`
- Shortage episodes: `milestone_c31_shortages.csv`
- Paired outcomes: `milestone_c31_pairs.csv`
- Daily duplicates: `milestone_c31_duplicates.csv`
- Weather 5 placement 1 trace: `milestone_c31_stranding.csv`
- Weather 3 contrast: `milestone_c31_weather3.csv`
- Summary: `milestone_c31_summary.json`
