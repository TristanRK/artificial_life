# Milestone A · Scenario parity and forage accounting

Review of the lifecycle baseline after commit ba69b0e. Defaults are unchanged. The accepted 0.1 lab reset, release and starter path remain the regression fixture in `tests/fixtures/lab_0_1.json`.

## What changed

`landscape/scenario.py` builds the published lifecycle scenario `lifecycle-0.2-a1`. The census CLI and the new lab preset `lifecycle-0.2` both use it. The constructor records weather seed, terrain seed 0, placement seed, decision seed, entry day 60, dispersal during warm-up, 8 m cells, 64 m² cell area, rules and units.

The default lab reset still warms up with dispersal off and releases grazers later. That path is unchanged.

Each diagnosed run writes one daily ledger. The ledger records edible stock above the 10 g/m² stubble at dawn, removals, next-dawn stock, shoot growth, storage change, senescence, dispersal to litter, and meal and residual crossings. Gross production is shoot growth. Net edible change is next-dawn stock minus dawn stock.

## Census and replay

`python3 -m landscape.milestone_a` reproduced all 48 rows of `multiyear_trials.csv`. Save, branch and lab-preset replay matched maps, animals and the decision RNG.

Newborn mass: the calibration reference size is 37 kg, which is 20% of 185 kg. The default live newborn mass in `Grazer.mass_kg` is 34.225 kg after the tissue deficit.

## Ledger closure

Across 24 reproduction-off control runs and 4,517 animal days, the largest absolute residuals were 1.64e-12 kg for edible removals, 1.05e-11 kg for plant mass, and 7.21e-12 kg for shoot stock. All 96 founders died before the next rain on day 365. Each run recorded 52 animal-days at zero movement energy, counted when dawn reserve plus tissue was at most 1e-8 MJ.

## Fixed demand

Four reference adults need 4.4215 kg each, 17.686 kg per day. From day 60 to day 365 that schedule is 5,394 kg. The comparison uses a shared edible ledger and the surviving animals' dawn cells. After the first death, local and two-stop totals can no longer reach the four-adult schedule.

| Width | Season | Days with stock above demand | Local miss | Two-stop above local | Realized below demand |
| --- | --- | ---: | ---: | ---: | ---: |
| 96 m | wet | 1,428 / 1,428 | 1,401 | 1,347 | 914 |
| 96 m | dry | 198 / 198 | 198 | 96 | 198 |
| 192 m | wet | 1,428 / 1,428 | 1,398 | 1,398 | 314 |
| 192 m | dry | 1,463 / 1,463 | 1,461 | 1,305 | 1,160 |

Dawn edible stock stayed above the daily four-adult demand on every diagnosed day, including the ungrazed reference. Mean realized intake was still below that daily demand on most dry-season days.

## Ungrazed annual reference

The edible account is entry stock plus positive daily edible gains from day 60 to day 365. It can count recovered food again, so it is an upper account of available edible stock, not a field production measurement. Gross shoot growth is larger than edible gain because growth also enters reserves, dormant tissue and senescence.

| Width | Weather | Edible account kg | Gross growth to day 365 kg | Ungrazed edible on day 365 kg | Account covers 5,394 kg |
| --- | ---: | ---: | ---: | ---: | --- |
| 96 m | 0 | 1,786 | 2,857 | 79.3 | no |
| 96 m | 1 | 2,329 | 2,958 | 55.0 | no |
| 96 m | 2 | 2,092 | 2,529 | 67.7 | no |
| 96 m | 3 | 2,517 | 2,662 | 20.5 | no |
| 96 m | 4 | 1,988 | 2,556 | 28.0 | no |
| 96 m | 5 | 1,995 | 2,426 | 35.8 | no |
| 192 m | 0 | 7,154 | 11,495 | 363.8 | yes |
| 192 m | 1 | 9,339 | 11,901 | 252.7 | yes |
| 192 m | 2 | 8,381 | 10,220 | 324.2 | yes |
| 192 m | 3 | 10,067 | 10,788 | 140.7 | yes |
| 192 m | 4 | 8,003 | 10,410 | 146.3 | yes |
| 192 m | 5 | 7,992 | 9,903 | 166.0 | yes |

On the 96 m patch, extinction fell between day 179 and day 226. On the 192 m patch, extinction fell between day 270 and day 337. Mean removals were 1,547 kg on 96 m and 3,338 kg on 192 m, both below the 5,394 kg schedule.

## Failure causes

On the 96 m patch, edible production cannot cover the fixed demand, and local meals are also missed. This patch stays the negative control. Area, seasonal forage and stocking are the next resource questions for that patch.

On the 192 m patch, the ungrazed edible account covers the fixed demand, while shared local allocation misses the daily schedule on almost every day. Two-stop potential recovers part of that gap. Realized intake still falls short of demand on most dry-season days. Accessible food is missed.

## Replayable example

The 96 m, weather 0, placement 0 control enters on day 60 with four founders and is extinct on day 204.

```bash
python3 -m landscape.scenario
python3 -m landscape.milestone_a
python3 -m unittest tests.test_scenario tests.test_forage_access
```

## Assumptions

The two-stop comparison keeps a 16 m route, perfect knowledge and a shared stock debit in name order. It does not change the daily feeding rule. The fixed schedule ignores travel cost and juvenile demand. Contrived checks cover a two-cell meal, shared-cell conflict, an empty reserve and a distant rich patch.
