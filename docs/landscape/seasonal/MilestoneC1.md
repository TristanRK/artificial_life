# Milestone C1 · Resource feasibility

C1 tested whether the closed patches can supply the current one-bout herd before any lifecycle change. Defaults stayed in place: one bout, baseline plant traits, starvation after 14 unpaid days, travel buffer off, and reproduction off. Two bouts remain experimental.

## Design

`landscape/scenario.py` now accepts 1 or 4 founders on both squares, and 16 founders on the 192 m square. The default remains 4 founders. Placement still draws the original cell list and takes the first founders, so a smaller herd occupies a prefix of the paired larger herd. Each manifest records founder count, daily demand and density.

The discovery block keeps the original weather seeds 0–5, placement seeds 0–1 and terrain seed 0. Weather seeds 6 and 7 are reserved for confirmation and were not run.

Five treatments were paired on those seeds:

| Width | Founders | Density per ha | Daily demand kg |
| --- | ---: | ---: | ---: |
| 96 m | 1 | 1.085 | 4.4215 |
| 96 m | 4 | 4.340 | 17.686 |
| 192 m | 1 | 0.271 | 4.4215 |
| 192 m | 4 | 1.085 | 17.686 |
| 192 m | 16 | 4.340 | 70.744 |

Equal-density pairs are 1 founder on 96 m with 4 on 192 m, and 4 on 96 m with 16 on 192 m. Each run continued for two full years after entry, through day 790, including after extinction.

Four tracks ran in parallel:

- Actual one-bout grazing with the existing mortality rule.
- Ungrazed stock.
- A depletion-aware global withdrawal of that treatment's fixed demand, then the plant update.
- A replenished positive control that withdraws the same demand, steps the plants, then returns the recorded shoot debit.

The withdrawal policy ignores location, travel and shared cells. A failed withdrawal is specific to that policy. The replenished return is an external accounting control, not a plant process. Ungrazed stock is a seasonal reference, not a claim that animals can reach the food.

Shortage means dawn edible stock below the relevant demand. Fixed demand stays at the founder meal for the whole run. Live demand uses the animals still present. End-of-dry-season carryover is edible stock at dawn 365 and dawn 730. Dawn 365 is the first day classified as the next rain. Grazed stock on that dawn is labeled post-extinction when the herd had already died.

## Result

All 60 herds died. Survivors were 0 at day 365 and day 730. Extinction fell between day 178 and day 372. The published 48-row census still matched, and the 24 four-founder one-bout controls matched the corrected B1 extinction days and survivor counts.

Ungrazed edible stock stayed above fixed daily demand on every dawn of every run. The smallest ungrazed surplus was 2.70 kg. The replenished control also covered fixed demand on every run, and the restored shoot mass matched the recorded debit. On every live dawn, grazed edible stock also stayed above live demand. The lowest edible stock at extinction was 33.65 kg, still above that run's fixed demand.

The animals still failed. Across 12,083 live-herd days, mobile one-stop access fell short of live demand on 4,295 days. Every founder recorded 13 dawns at zero movement energy. Realized intake on the replayed low-density run first fell short on dawn 129, while grazed stock was 3,987 kg and the one-stop meal was 4.28 kg against 4.42 kg demand.

| Width | Founders | Mean extinction | Mean withdrawal short days | Ungrazed cover | Withdrawal cover | Mean mobile short days | Ungrazed carryover 365 kg/ha | Ungrazed carryover 365 kg/founder |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 96 m | 1 | 283.3 | 508.8 | 12/12 | 0/12 | 45.6 | 51.75 | 47.70 |
| 96 m | 4 | 195.5 | 632.7 | 12/12 | 0/12 | 67.4 | 51.75 | 11.92 |
| 192 m | 1 | 320.2 | 42.3 | 12/12 | 0/12 | 48.4 | 63.01 | 232.28 |
| 192 m | 4 | 300.9 | 506.0 | 12/12 | 0/12 | 95.2 | 63.01 | 58.07 |
| 192 m | 16 | 206.9 | 632.8 | 12/12 | 0/12 | 101.2 | 63.01 | 14.52 |

The lowest density, one founder on 192 m, kept ungrazed daily supply above the fixed schedule on all 12 runs and still lost every animal. Mean extinction was day 320.2. One of those runs was still alive at dawn 365 and died on day 372. The other 59 herds were already extinct at dawn 365, so their grazed carryover on that dawn is post-extinction recovery.

Global withdrawal failed on every run. At the lowest density the first shortage averaged dawn 526, and the mean short run was 42 days. At 4 founders on 96 m and 16 on 192 m the first shortage arrived in the wet season, around dawn 157, and the shortage lasted most of the two years. That failure belongs to the cumulative withdrawal policy. It does not overturn the ungrazed daily stock result.

Equal-density pairs stayed jointly alive for 223 days on average at 1.085 animals/ha, and 133 days at 4.340 animals/ha. Fixed-day stocks for all 120 treatment pairs are in `milestone_c1_pairs.csv`, with both-alive counts stored separately. Weather blocks 0–5 each kept ungrazed cover on both low-density placement seeds and lost every low-density founder.

After extinction, mean grazed edible recovery to day 790 was 488 kg on the low-density 192 m runs. High-density grazed shoot stock at dawn 365 exceeded the ungrazed shoot stock, which is a post-extinction recovery difference rather than a grazing gain during life.

## Decision

Low-density supply sustained the fixed daily schedule on the ungrazed and replenished tracks, and the animals still died while edible stock remained. The next review should isolate access and mobility. The failed global withdrawal remains policy-specific and is not a carrying-capacity result. No lifecycle rule was changed.

## Replay

```bash
python3 -m unittest tests.test_c1_feasibility
python3 -m landscape.c1_feasibility
```

Replayable examples are stored in `milestone_c1_summary.json`:

- Lowest-density ungrazed dawn still above demand: 192 m, 1 founder, weather 1, placement 0, dawn 737.
- Mobile access shortfall: 192 m, 1 founder, weather 0, placement 0, dawn 129.
- Zero movement energy: the same run on dawn 359.
- Withdrawal shortage while ungrazed stock covers demand: the same run on dawn 719.
- High-density collapse: 96 m, 4 founders, weather 0, placement 0, dawn 81.

## Files

- Runs: `milestone_c1_runs.csv`
- Daily balances: `milestone_c1_days.csv`
- Pairs: `milestone_c1_pairs.csv`
- Density blocks: `milestone_c1_blocks.csv`
- Weather blocks: `milestone_c1_weather.csv`
- Manifest: `milestone_c1_manifest.json`
- Summary: `milestone_c1_summary.json`
