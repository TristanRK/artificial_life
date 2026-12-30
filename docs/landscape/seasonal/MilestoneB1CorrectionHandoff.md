# Milestone B1 correction handoff

Status: ready for independent review. Population regulation in C has not started.

## Corrected

- Second movement now uses the remaining allowance and remaining path.
- Saturated or resting animals take a zero second trip.
- Directed search on both legs respects sight radius.
- Two-bout quality, selective diet and failed-meal counting match the one-bout rule.
- Daily records keep combined travel-tissue cost and exploration.
- Rerun metadata records bout count and travel buffer.
- Historical `milestone_b1_runs.csv`, `milestone_b1_pairs.csv` and `MilestoneB1.md` are unchanged.

## Verified

- `python3 -m unittest tests.test_two_bout`: 10 tests, OK.
- `python3 -m landscape.b1_trials`: 96 runs; 48 one-bout controls matched the historical table; saturated second distance was 0.
- `python3 -m unittest discover -s tests -q`: 338 tests, OK.

## Rerun result

Two bouts left zero survivors. Mean extinction moved from day 248.0 to day 243.6. The one-bout default stayed in place. The corrected policy is not worth retaining as the default.

## Decision for review

Should the corrected two-bout rule remain an experimental option only, with C proceeding on the original one-bout resource controls?

## Files

- Findings: `docs/landscape/seasonal/MilestoneB1Correction.md`
- Tables: `milestone_b1_corrected_runs.csv`, `milestone_b1_corrected_pairs.csv`
