# Milestone C1 handoff

Status: ready for independent review. Lifecycle rules and additional ecological mechanisms were not changed.

## Completed

- Parameterised founder count, daily demand and paired placement in the scenario constructor and manifests. The default remains 4 founders.
- Compared 1 and 4 adults on 96 m and 192 m, plus 16 adults on 192 m, with one bout, baseline plants, no births and the existing mortality control.
- Kept terrain, placement and weather paired. Reserved weather seeds 6 and 7 for confirmation.
- Ran two full years through day 790, including after extinction.
- Tracked ungrazed stock, treatment-specific global withdrawal and a replenished positive control beside actual grazing.
- Preserved the published census and the corrected B1 four-founder one-bout controls.

## Verified

- `python3 -m unittest tests.test_c1_feasibility tests.test_scenario tests.test_forage_access`: 17 tests, OK.
- `python3 -m landscape.c1_feasibility`: 60 runs, 0 census mismatches, 0 four-founder control mismatches.
- `python3 -m unittest discover -s tests -q`: 342 tests, OK.
- Default `GrazingTrial` still uses one bout. Default scenario founders remain 4. Travel buffer remains off unless a caller sets it.

## C1 result

Every herd died. Ungrazed and replenished tracks covered fixed daily demand on all 60 runs. Grazed stock stayed above live demand on every live dawn. Mobile one-stop access still missed live demand on 4,295 of 12,083 live-herd days, and every founder spent 13 dawns at zero movement energy. Global withdrawal failed on every run; that failure is policy-specific.

Low-density supply on 192 m covered the one-founder schedule, and the animals still failed. The review decision is to isolate access and mobility before changing physiology or the lifecycle.

## Defaults

Original experimental defaults stayed. One bout remains the feeding default. Two bouts remain experimental. Reproduction stayed off in this investigation. The 96 m square remains the harsh comparison.

## Decision for review

Should the next task isolate access and mobility on the low-density one-bout control, leaving lifecycle accounting and standing-dry forage unimplemented until that review?

## Files

- Findings: `docs/landscape/seasonal/MilestoneC1.md`
- Tables: `milestone_c1_runs.csv`, `milestone_c1_days.csv`, `milestone_c1_pairs.csv`, `milestone_c1_blocks.csv`, `milestone_c1_weather.csv`
- Manifest and examples: `milestone_c1_manifest.json`, `milestone_c1_summary.json`
