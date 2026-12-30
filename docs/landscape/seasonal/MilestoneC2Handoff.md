# Milestone C2 handoff

Status: ready for independent review. Lifecycle rules, physiology, forage pools and births were not changed.

## Completed

- Corrected the C1 supply decision and separated mixed herds from fully mobile herds. Original C1 data remain in place and the review is linked.
- Reproduced the review table on the 12 discovery cases.
- Paired baseline with zero-exploration directed movement at 16 m, free travel at 16 m, and free travel and vision at 272 m.
- Compared the free whole-grid single-cell arm with a pooled-request diagnostic kept outside app defaults.
- Ran proportional and richest-first fixed withdrawals through day 790.

## Verified

- `python3 -m landscape.c2_access`: review table matched on all 12 cases.
- `python3 -m unittest tests.test_c1_feasibility tests.test_c2_access`: 11 tests, OK.
- `python3 -m unittest discover -s tests -q`: 349 tests, OK.
- App defaults stayed: one bout, 16 m travel and vision, exploration 0.1, positive travel cost. Pooling is not an app rule.

## C2 result

The review table reproduced. Whole-grid single-cell feeding delayed death and left 0 survivors. Pooling the request across cells kept 6 of 12 founders alive through day 790, both placements on weather 0–2. Weather 3–5 still died under pooling. Both fixed withdrawal policies failed on all 12 runs. The next review question is whether a feasible local route can combine cells. Later shortages on weather 3–5 remain part of the result.

## Defaults

Existing application defaults and experimental controls stayed. One bout remains the feeding default. Two bouts remain experimental. Weather seeds 6 and 7 remain unused.

## Decision for review

Should the next task test feasible local multi-cell routes on these same discovery cases, while keeping the weather 3–5 shortages and failed withdrawal policies in view?

## Files

- Findings: `docs/landscape/seasonal/MilestoneC2.md`
- C1 correction: `docs/landscape/seasonal/MilestoneC1Correction.md`
- Tables: `milestone_c2_runs.csv`, `milestone_c2_days.csv`, `milestone_c2_withdrawals.csv`, `milestone_c2_review_table.csv`, `milestone_c2_weather.csv`
- Summary: `milestone_c2_summary.json`
