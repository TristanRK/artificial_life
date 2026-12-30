# Milestone B0 · Mobile one-stop comparator

B0 corrected the Milestone A access comparison before any change to the feeding rule. Defaults and the historical A tables are unchanged.

## Comparator

`allocate_local` remains the stationary baseline. `allocate_one_stop` and `allocate_two_stop` share one deterministic search. The one-stop mode disables the second search. Reach, energy, stubble, the adult meal allowance, name order and tie-breaking are the same.

Contrived checks cover a rich neighbouring cell, complementary partial cells, competing claims and zero energy.

## Independent totals

`python3 -m landscape.b0_compare` replayed the 24 original no-birth trajectories to day 425 or extinction and summed same-dawn opportunities.

| Width | Live-herd days | Two-stop wins | One-stop kg | Added kg | Gain | Two-stop losses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 192 m | 2,891 | 1,109 | 40,211.79 | 1,781.22 | 4.43% | 0 |
| 96 m | 1,626 | 780 | 19,452.25 | 1,300.83 | 6.69% | 1 |

These totals match the independent review. The one 96 m loss comes from sequential claims. The comparison does not propagate a counterfactual depletion.

## Corrected A diagnostics

Season is now the dawn day before the step. On the 192 m patch every control still had a live herd on all 120 wet dawns from day 60 through dawn 179, giving 1,440 wet rows. On the 96 m patch the wet count is 1,436 because some herds died during those dawns. Completed-day event labels are stored separately.

Access is compared with living dawn demand. Four-founder demand remains the resource benchmark. Incomplete herds occurred on 432 of 2,891 larger-patch days and 342 of 1,626 smaller-patch days, matching the review. Regenerated tables are labeled `milestone-a-b0`. The original `milestone_a_*.csv` files are unchanged. The census still matches all 48 published rows and keys.

Each run's scenario config is stored in `milestone_b0_manifest.json`.

## Labels and carrying capacity

Allocation is the net reserve and dormant change. Dispersal is the residual litter change after senescence. Removal, mass and shoot closures are related identities, because shoot closure uses the observed change of the other pools.

The ungrazed positive-gains account remains a stock index. The depletion-aware reference withdraws the four-founder meal from global edible stock each day, then steps the plants. It ignores location, travel and shared cells. Under that policy, no control kept the daily withdrawal feasible through day 365. Mean short days were about 209 on 96 m and about 81 on 192 m.

## Command

```bash
python3 -m landscape.b0_compare
python3 -m landscape.milestone_a
python3 -m unittest tests.test_forage_access
```
