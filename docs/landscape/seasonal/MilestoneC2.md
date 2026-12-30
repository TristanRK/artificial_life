# Milestone C2 · Access, meal size and seasonal depletion

C2 follows the [C1 review](MilestoneC1Review.md). One bout remains the default. Two bouts remain experimental. Births, physiology and forage rules are unchanged. Weather seeds 6 and 7 were not used. The original C1 files are unchanged; the correction is in [MilestoneC1Correction.md](MilestoneC1Correction.md).

## C1 reporting

Ungrazed stock, replenishment and proportional withdrawal are now separate. Ungrazed dawn stock stayed above one day's demand, and the replenished control returned its debit. Neither result is a sustained consumptive schedule. Proportional withdrawal failed on all 12 low-density runs. The preserved flag count is 4,295 herd days, including 1,143 mixed herds and 3,152 fully mobile herds.

## Review table

The 12 discovery cases are one founder on 192 m, weather 0–5 and placement 0–1. Baseline extinction, free-grid extinction, first proportional-withdrawal shortage and free-grid dawns without a full cell all match the review table in `milestone_c2_review_table.csv`.

On the baseline arm there were 3,123 live dawns, including 156 zero-energy dawns. On the remaining 2,967 mobile dawns, 581 had a maintenance cell somewhere on the grid but none within range. No mobile dawn lacked a full cell somewhere, and no in-range full cell was unaffordable.

## Movement arms

Each case was paired with four movement arms, then with a pooled-request diagnostic. Other rules stayed fixed.

| Arm | Survivors | Mean extinction of deaths | Mean intake kg | Mean travel MJ |
| --- | ---: | ---: | ---: | ---: |
| Baseline, directed 16 m | 0/12 | 320.2 | 1,014 | 0.74 |
| Directed, zero exploration, 16 m | 0/12 | 327.4 | 1,046 | 0.72 |
| Free travel, 16 m | 0/12 | 324.7 | 1,046 | 0 |
| Free travel and vision, 272 m | 0/12 | 351.3 | 1,166 | 0 |
| Pooled request | 6/12 | 356.0 | 2,173 | 0 |

Removing exploration or travel cost at 16 m did not rescue survival. Whole-grid access to one cell delayed death and still left every founder dead. The pooled diagnostic takes the same request from the richest cells first, with row-column ties, debits shoots above stubble, settles energy once and steps plants once. It is outside the app defaults.

## Pooling by weather

Pooling kept the founder alive through day 790 on both placements for weather 0, 1 and 2. Weather 3, 4 and 5 still died, on days 355, 356 and 357. Those deaths followed the first intake deficit around dawn 322. Baseline deaths on weather 1–5 all occurred before day 365. Weather 0 baseline deaths were day 372 and day 350.

## Withdrawal policies

Fixed one-founder maintenance withdrawals ran through day 790 on both placements. Both policies failed on every run.

| Policy | Failed runs | Mean unmet kg | Mean longest shortage | First shortage |
| --- | ---: | ---: | ---: | --- |
| Proportional | 12/12 | 156.4 | 42.2 | dawn 331–722 |
| Richest first | 12/12 | 184.1 | 48.3 | dawn 322–719 |

Weather 0–2 first shortages came after day 715. Weather 3–5 first shortages came between dawn 322 and dawn 337, close to the pooled deaths. Dry-season carryover at dawn 365 is in `milestone_c2_weather.csv`. Richest-first removal left less carryover than proportional removal on weather 0–2 and did not keep the schedule feasible.

## Decision

Pooling rescued survival on half the discovery cases, so the next review should ask whether a feasible local route can combine cells. The result is mixed: weather 3–5 still died under pooling, and both fixed withdrawal policies failed. Those later shortages stay visible. Do not use weather 6–7, change physiology, add forage or enable births before review.

## Replay

```bash
python3 -m unittest tests.test_c1_feasibility tests.test_c2_access
python3 -m landscape.c2_access
```

## Files

- Runs: `milestone_c2_runs.csv`
- Daily opportunities: `milestone_c2_days.csv`
- Withdrawals: `milestone_c2_withdrawals.csv`
- Review table: `milestone_c2_review_table.csv`
- Weather: `milestone_c2_weather.csv`
- Summary: `milestone_c2_summary.json`
