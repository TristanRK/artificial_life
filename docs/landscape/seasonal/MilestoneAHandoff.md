# Milestone A handoff

Status: ready for independent review. Milestone B has not started.

Commit: a1231e7 Reproduce the lifecycle scenario and diagnose forage before changing defaults. A following commit records this hash in the handoff.

## Done

- Added versioned scenario `lifecycle-0.2-a1` in `landscape/scenario.py`.
- Pointed the multiyear census CLI at that constructor.
- Added lab preset `lifecycle-0.2` without changing the default 0.1 reset.
- Recorded scenario configuration on preset results and preset saves.
- Added the 0.1 regression fixture.
- Added the daily forage ledger, shared-stock allocation comparison, and contrived access tests.
- Reproduced the published census and wrote the diagnosis tables.

Defaults, travel range, residual, growth scale and the 0.1 starter path are unchanged.

## Verified

- `python3 -m landscape.milestone_a`: 48 census rows, 0 mismatches; 24 control runs; closure residuals at most 1.05e-11 kg.
- `python3 -m unittest tests.test_scenario tests.test_forage_access tests.test_ecosystem_lab tests.test_grazing tests.test_multiyear tests.test_harvest_recovery`: 28 tests, OK.
- `python3 -m unittest discover -s tests -q`: 325 tests, OK.
- Save, branch and lab replay matched maps, animals and RNG continuation.
- Default lab reset, four-grazer release and three-day advance matched `tests/fixtures/lab_0_1.json`.

## Acceptance

Passed: scenario parity, configuration recording, census reproduction, replay checks, 0.1 fixture, ledger closure, fixed-demand comparison, and the required counterexamples.

Failed or limited:

- All 96 control founders still died before day 365.
- The 96 m ungrazed edible account, 1,786 to 2,517 kg, does not cover the 5,394 kg demand from day 60 to day 365.
- Local allocation misses the daily schedule even when landscape stock is sufficient.
- The two-stop audit is still an opportunity calculation. It does not show that a second bout would keep a herd alive.

## Remains

Independent review of this gate. Do not start milestone B until that review. The harsh 96 m patch remains the negative control. UI exposure of presets remains milestone D.

## Decision for review

On the 192 m patch, ungrazed edible production can cover the fixed demand and accessible food is still missed. Should the next experimental step be B on that larger patch, while the 96 m patch stays a negative control for area, seasonal forage and stocking?

## Files

- Findings: `docs/landscape/seasonal/MilestoneA.md`
- Tables: `milestone_a_census.csv`, `milestone_a_ledger.csv`, `milestone_a_runs.csv`, `milestone_a_causes.csv`, `milestone_a_summary.json`
