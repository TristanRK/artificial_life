# Milestone C3 · Feeding limits and seasonal deficits

C3 follows the [C2 review](MilestoneC2Review.md). App defaults stay in place. Weather seeds 6 and 7 remain reserved. Births, physiology and forage pools are unchanged. The C2 correction is in [MilestoneC2Correction.md](MilestoneC2Correction.md).

## Replay

The six weather blocks and two placements were rerun with one adult on 192 m, through day 790 or death. Global richest-first arms ignore starting position. Placement 0 and placement 1 matched on every cap and on unlimited pooling. The local route depends on the dawn cell, and the two placements produced different extinction days. Those local histories are not duplicates.

## Cap comparison

Caps 1, 2, 3 and unlimited all use the same richest-first ranking and the same row-column ties. The review table reproduced on placement 0, and placement 1 matched it.

| Weather | Peak cells | Days above three | Unlimited | Three-cell extinction |
| --- | ---: | ---: | --- | ---: |
| 0 | 131 | 134 | Alive at 790 | 741 |
| 1 | 133 | 188 | Alive at 790 | 389 |
| 2 | 115 | 155 | Alive at 790 | 745 |
| 3 | 61 | 67 | Died 355 | 343 |
| 4 | 70 | 71 | Died 356 | 341 |
| 5 | 64 | 73 | Died 357 | 340 |

No cap of three or fewer cells kept a founder alive. Cap 1 died on days 311–382. Cap 2 died on days 326–393, except weather 0, which lasted to day 733. Unlimited survival on weather 0–2 included unpaid maintenance: 9, 1 and 6 days, each followed by one recovery. At day 790 those survivors had full reserves and tissue condition about 0.23–0.25.

## Local route

The local comparator starts at the dawn cell, enumerates distinct cells within 16 m vision, and keeps only paths whose cumulative length is at most 16 m. Existing travel cost applies. Affordable paths are ranked by immediate net energy, then shorter path, then cell order. The chosen path uses one request, real shoot debits above stubble, one settlement and one plant step. The animal ends on the last path cell.

All 12 local runs died. Extinction ranged from day 228 to day 382. Placement changed the result. A 16 m local route did not reproduce the unlimited or three-cell global outcomes.

## Seasonal timing

The original C3 season labels treated every dawn from 365 onward as `next_rain`. That label is wrong. The forcing calendar repeats a 180-day wet window each 365 days. The original files keep those labels. Corrected counts, rainfall and recovery are in [Milestone C3.1](MilestoneC3.1.md).

On placement 0, 253 of 550 withdrawal shortage days fall inside wet windows. Every first shortage starts in a dry window. Weather 0 and 2 first failed after dawn 715, then continued past dawn 730. Weather 1 richest-first stock on dawn 362 was 1.22 kg and the meal was short for dawns 362–366, including wet dawns 365–366; proportional withdrawal first failed on dawn 715. Weather 3–5 failed in the first dry season, from dawn 322 to dawn 337, and remained short after dawn 365. Both policies failed on every run. Fixed withdrawals continued through day 790 after animal death.

Unlimited pooling died on weather 3–5 on days 355–357, after first unpaid maintenance on dawn 341–343. Three-cell pooling on weather 1 died on day 389, after the dawn 362 richest-first shortage. Local deaths followed 14 unpaid days. Weather 5 placement 1 died on day 228 with about 1,474 kg still edible on the grid.

## Decision

Local feeding failed. Before selecting a mechanism, review movement scale and seasonal edible forage. The existing [travel-range comparison](TravelRange.md) found that a longer step delayed some deaths and still left two-year survival at zero. The [dry-season budget](DrySeasonBudget.md) found meal cells collapsing while ungrazed controls still held meals. Those results stay evidence, not a selected rule.

## Replay commands

```bash
python3 -m unittest tests.test_c2_access tests.test_c3_feeding
python3 -m landscape.c3_feeding
```

## Files

- Runs: `milestone_c3_runs.csv`
- Daily records: `milestone_c3_days.csv`
- Withdrawals: `milestone_c3_withdrawals.csv`
- Review table: `milestone_c3_review_table.csv`
- Placement comparison: `milestone_c3_duplicates.csv`
- Summary: `milestone_c3_summary.json`
