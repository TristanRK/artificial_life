# C3 independent review · 2 January 2027

Accept the feeding comparisons at `70afeb2`. Reopen the seasonal analysis before selecting a mechanism. This review supersedes the [handoff](MilestoneC3Handoff.md).

## Findings

1. **The wet-season conclusion is incorrect.** In landscape/c3_feeding.py, season() labels all dawns from 365 onward next_rain. The seasonal forcing in landscape/weather.py repeats a 180-day wet window each 365 days. I reran withdrawal_days for placement 0 on each weather and policy, grouping short dawns by the actual calendar. Each row below represents one 730-day withdrawal schedule. A wet window includes days without rain.

| Weather | Policy | Wet 60–179 | Dry 180–364 | Wet 365–544 | Dry 545–729 | Wet 730–789 |
|---|---|---:|---:|---:|---:|---:|
| 0 | Richest | 0 | 0 | 0 | 15 | 14 |
| 0 | Proportional | 0 | 0 | 0 | 11 | 15 |
| 1 | Richest | 0 | 3 | 2 | 12 | 12 |
| 1 | Proportional | 0 | 0 | 0 | 15 | 13 |
| 2 | Richest | 0 | 0 | 0 | 11 | 15 |
| 2 | Proportional | 0 | 0 | 0 | 8 | 16 |
| 3 | Richest | 0 | 43 | 60 | 0 | 0 |
| 3 | Proportional | 0 | 32 | 59 | 0 | 0 |
| 4 | Richest | 0 | 43 | 14 | 0 | 0 |
| 4 | Proportional | 0 | 34 | 13 | 0 | 0 |
| 5 | Richest | 0 | 42 | 10 | 0 | 0 |
| 5 | Proportional | 0 | 28 | 10 | 0 | 0 |

Across these schedules 253 of 550 shortage days fall inside wet windows. All first shortages start during dry windows. Check rainfall timing and recovery of edible shoots before attributing persistence to any specific process.

2. **Local access remains a separate problem.** I replayed all 12 local runs and matched daily paths and intake, checking continuity, distinct centres and length at most 16 m. Every local founder died despite aggregate edible stock exceeding maintenance on every live dawn. Final live dawns held 108–1,474 kg across the grid. Weather 5 placement 1 died on day 228 with about 1,474 kg at dawn 227. Use this early case to investigate local stranding. These totals cannot establish sustainable supply.
3. **Paired rescue remains mislabelled.** C2 decide() tests any pooled survival and C3 decide() copies the local survivor count. A rescue requires treated survival and matched control death. Current counts happen to agree with a comparison against the corresponding zero-survivor controls. Also distinguish resuming paid maintenance from restoring body condition. The daily recovered flag stays true on later paid days.
4. The full exported daily records matched across placements for all 24 global weather-arm pairs after excluding seed. The duplicate checker itself compares only totals and outcomes. Count each global weather once. The focused C1–C3, scenario, forage access, two-bout and multiyear suite passed 41 tests. Global arms were checked from exports.
