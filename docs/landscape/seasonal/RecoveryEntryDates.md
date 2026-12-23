# Phase 3D.4 · Seasonal entry dates and duration of shortages

With a 20% higher intake ceiling, all 12 lone grazers that entered on model day 60 refilled both stores within 160 days. None of those entering on day 180 or 300 did. At day 300, lone grazers went an average of 155.5 consecutive days with unpaid maintenance, even with the higher ceiling.

| Model day at entry | Lone grazers fully recovered at least once, baseline / +20% | Mean longest unmet streak, 1 grazer, baseline / +20% | Mean longest unmet streak, 4 grazers, baseline / +20% | Mean longest unmet streak, 12 grazers, baseline / +20% |
|---:|---:|---:|---:|---:|
| 60 | 2 / 12 · 12 / 12 | 0.0 / 0.0 days | 80.6 / 77.2 days | 134.1 / 133.2 days |
| 120 | 0 / 12 · 11 / 12 | 25.4 / 15.5 days | 99.6 / 97.9 days | 140.5 / 140.3 days |
| 180 | 0 / 12 · 0 / 12 | 93.6 / 77.8 days | 125.2 / 120.1 days | 143.8 / 143.9 days |
| 300 | 0 / 12 · 0 / 12 | 155.5 / 155.5 days | 156.9 / 156.9 days | 158.1 / 158.1 days |

With the higher ceiling, lone grazers spent an average of 102.2 days above 90% tissue capacity when entering on day 60 and 52.7 days when entering on day 120. At day 180 the higher ceiling still reduced the longest shortfall by about 16 days, even though no animal fully recovered. In groups of twelve, the higher ceiling changed the mean longest shortfall by less than one day at every entry date.

## Design and limits

Each of 432 runs follows grazers for 160 days after a common restriction protocol. Cross four entry days with six weather sequences, two placement and decision seeds, three group sizes and three intake ceilings (baseline, +10% and +20%). Day 60 and 120 fall within the model's 180-day rain window. Day 180 is at its end, and day 300 is in the dry season. The day-300 follow-up extends into the next model year. Each landscape develops without grazers up to entry, so plant age and previous weather vary with entry date alongside the weather after entry. This is a comparison of entry scenarios, with a season-only attribution requiring a repeated-year design.

The [individual data](recovery_entry_dates.csv) include days at the tissue floor, days above 90% tissue capacity, the longest consecutive streak at the floor or with unmet maintenance, cumulative unpaid maintenance and time to fully refill both stores. Streaks are measured within the 160-day observation window. Grazers continue through exhaustion, so these durations are measures of simulated exposure rather than survival estimates. The 108 day-120 runs reproduce the previous full-recovery counts, first recovery days and mean energy shortfalls.

Reproduce with `python3 -m landscape.recovery_entry_dates`. Days 60 and 300 provide the widest contrast for a follow-up on larger landscapes at the same cell resolution.
