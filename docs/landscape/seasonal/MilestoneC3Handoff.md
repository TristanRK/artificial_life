# Milestone C3 handoff

Status: ready for independent review. App defaults, reserved weather seeds and lifecycle rules were not changed.

## Completed

- Applied the C2 reporting corrections and kept the original C2 files.
- Replayed six weather blocks and two placements through day 790 or death.
- Compared richest-first caps of 1, 2, 3 and unlimited cells with one tie rule.
- Tested one local 16 m route with existing travel costs.
- Timed shortages by weather and season, including weather 1 dawn 362.

## Verified

- `python3 -m landscape.c3_feeding`: the C2 review table matched.
- `python3 -m unittest tests.test_c2_access tests.test_c3_feeding`: 12 tests, OK.
- `python3 -m unittest discover -s tests -q`: 355 tests, OK.
- Defaults stayed: one bout, 16 m travel and vision, exploration 0.1. Weather seeds 6 and 7 were not used.

## C3 result

Global cap and unlimited histories matched across placements. Local histories did not. Caps of three or fewer cells left every founder dead. Unlimited pooling kept weather 0–2 alive through unpaid maintenance and recovery, and weather 3–5 still died. The local 16 m route left every founder dead. Both withdrawal policies failed. Weather 1 richest-first shortage began on dawn 362. The next review should examine movement scale and seasonal edible forage before any mechanism is chosen.

## Defaults and reserved seeds

Application defaults stayed. Weather seeds 6 and 7 remain reserved and unused.

## Decision for review

Should the next task review movement scale and seasonal edible forage on these discovery cases, without changing app defaults or using weather 6–7?

## Files

- Findings: `docs/landscape/seasonal/MilestoneC3.md`
- C2 correction: `docs/landscape/seasonal/MilestoneC2Correction.md`
- Tables: `milestone_c3_runs.csv`, `milestone_c3_days.csv`, `milestone_c3_withdrawals.csv`, `milestone_c3_review_table.csv`, `milestone_c3_duplicates.csv`
- Summary: `milestone_c3_summary.json`
