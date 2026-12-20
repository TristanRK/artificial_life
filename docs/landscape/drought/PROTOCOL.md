# L02 · Drought length, recovery and local rewatering

Extend the [L01 pilot](../results/README.md) on the same 400 m periodic
landscape. This experiment measures response to deterministic zero-rain
intervals. The only variation across seeds is initial vegetation.

- Use seeds 0–9 and their day-365 full-feedback fields. Restart the
  accounting ledger at the branch, retaining all three state fields.
  The reference model has no subsequent stochastic forcing.
- Pair every branch with its seed's control continuing at 1.1 mm/day.
  For efficiency share the identical dry trajectory up to each rain
  restoration date. Follow each branch for 1,095 days after restoration.
- Test 7, 10, 12, 14, 16, 18, 21, 24, 27, 30 and 60 dry days.
  For 14, 30 and 60 days add a matched intervention arm. At the instant
  before the next wet step, deposit 5 mm surface water in a central
  40 m radius disc, selected by cell centres. Count the added water in
  the external ledger. This tests one dose and placement only.
- Day zero is the end of drought. Compare with the control on the same
  calendar date. Report the first start of 30 consecutive days within
  10% of control mean biomass and separately within 10% cellwise error
  (mean absolute biomass difference divided by mean control biomass).
  Use the same thresholds as the pilot. A window counts by a horizon
  only if all 30 observations are available by that horizon.
- Also check whether the final 30 days meet the criterion. A transient
  crossing can overstate sustained recovery. Report counts out of ten
  alongside recovery times. Do not impute misses as day 1095.
- Record the minimum biomass ratio, time of minimum, spatial SD, stores
  and balance residuals. Compare the last pre-return spatial SD and mean
  soil water with eventual recovery times as exploratory descriptors.
  Duration confounds such comparisons. No validated early warning
  indicator or irreversible tipping point can be inferred here.

Run `python3 -m landscape.drought 4` from the repository root after
building the engine. Complete seed files under runs/L02 are reused.
Run `python3 -m landscape.drought_report` to validate and summarise them.
Use a fresh output directory when changing the protocol.
