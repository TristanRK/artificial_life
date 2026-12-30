# Milestone B handoff

Status: B0 and B1 are ready for independent review. Milestone C has not started.

## B0 verification

Passed. The mobile one-stop comparator reproduced the independent totals:

- 192 m: two stops beat one stop on 1,109 of 2,891 days, adding 1,781.22 kg to 40,211.79 kg (+4.43%).
- 96 m: 780 of 1,626 days, adding 1,300.83 kg to 19,452.25 kg (+6.69%), with one day of lower two-stop intake.
- Incomplete herds: 432 larger-patch days and 342 smaller-patch days.
- Census: 48 rows, original keys and values unchanged.

## B1 result

Started after B0 passed. Two bouts left zero survivors at day 365 and day 730 in all 96 control runs. Mean extinction moved from day 248.0 to day 246.5. The one-bout default is unchanged.

## Verified

- `python3 -m landscape.b0_compare`: independent totals matched.
- `python3 -m landscape.milestone_a`: census mismatches 0; regenerated tables labeled `milestone-a-b0`.
- `python3 -m landscape.b1_trials`: 96 paired control runs.
- `python3 -m unittest discover -s tests -q`: 332 tests, OK.

## Failed or limited

- Every B1 control herd still died.
- The global depletion reference did not keep the four-founder withdrawal feasible through day 365 on either width.
- Same-dawn two-stop gains remain opportunities. The realized two-bout policy did not reproduce those gains as survival.

## Remains

Independent review of B. Do not start C until that review. The 96 m patch remains the harsh comparison. Defaults, including one feeding bout, are unchanged.

## Decision for review

Two bouts did not improve survival on either width. Should the one-bout default stay, and should C proceed from the resource and lifecycle questions rather than from a second feeding bout?

## Files

- B0: `docs/landscape/seasonal/MilestoneB0.md`
- B1: `docs/landscape/seasonal/MilestoneB1.md`
- Tables: `milestone_b0_*.csv`, `milestone_b0_summary.json`, `milestone_b0_manifest.json`, `milestone_b1_runs.csv`, `milestone_b1_pairs.csv`
