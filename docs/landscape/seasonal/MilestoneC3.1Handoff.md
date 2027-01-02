# Milestone C3.1 handoff

Status: ready for independent review. App defaults, reserved weather seeds and lifecycle rules were not changed. C4 mechanisms were not started.

## Completed

- Corrected season labels to the forcing calendar and configured wet days. Year and phase stay separate.
- Kept the original C3 artifacts, including the old `next_rain` labels, and published corrected daily animal and withdrawal data.
- Reconciled the review shortage counts, unmet kg, longest shortages across boundaries and carryover.
- Compared each shortage with rainfall, shoot recovery and sustained maintenance. First paid maintenance is separate from reserve and tissue recovery. All animal episodes are unfinished.
- Traced weather 5 placement 1 through dawn 227 and contrasted it with weather 3 global depletion.
- Computed paired outcomes against named controls and checked duplicate histories from daily rows.

## Verified

- `python3 -m landscape.c31_seasonal`: review counts matched; original C3 runs, days and withdrawals matched; the weather 5 placement 1 trace matched.
- `python3 -m unittest tests.test_c31_seasonal tests.test_c3_feeding`: 12 tests, OK.
- `python3 -m unittest discover -s tests -q`: 361 tests, OK.
- Defaults stayed: one bout, 16 m travel and vision, exploration 0.1, positive travel cost. Weather seeds 6 and 7 were not used.

## C3.1 result

The wet-season conclusion in the original C3 report was wrong. Across placement 0 withdrawal schedules, 253 of 550 shortage days fall in wet windows. All first shortages start in dry windows. Shortages can continue after rain until shoots above stubble again cover a meal. Unlimited pooling on weather 0–2 resumed paid maintenance and restored reserves, and tissue stayed unfinished at day 790. Weather 5 placement 1 died on day 228 with 1,474 kg still on the grid and an empty 16 m neighbourhood. Weather 3 unlimited death followed global depletion.

## Defaults and reserved seeds

Application defaults stayed. Weather seeds 6 and 7 remain reserved and unused.

## Decision for review

Should the next task be the C4 evidence review of movement scale and seasonal edible forage, without changing app defaults, using weather 6–7, or implementing a new mechanism?

## Files

- Findings: `docs/landscape/seasonal/MilestoneC3.1.md`
- Corrected C3 report: `docs/landscape/seasonal/MilestoneC3.md`
- Tables: `milestone_c31_days.csv`, `milestone_c31_withdrawals.csv`, `milestone_c31_shortages.csv`, `milestone_c31_pairs.csv`, `milestone_c31_duplicates.csv`, `milestone_c31_stranding.csv`, `milestone_c31_weather3.csv`
- Summary: `milestone_c31_summary.json`
