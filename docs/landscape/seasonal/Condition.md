# Phase 3D.1 · Body condition and recovery

A grazer can pay today's maintenance while losing substantial tissue. At half maintenance for 30 days, the 10% reserve case lost 17.08 kg without a single unpaid day. Following refeeding, its short reserve filled in 18 days. Full tissue recovery took 130 days from refeeding.

![Daily short reserve, mass and shortfall for the 10% case](condition.png)

## Controlled ration experiment

Each of 12 deterministic runs starts at 185 kg, with 50.025 MJ of short-term energy and full tissue stores. Replace the accessible shoots daily for 30 days at zero, half or full maintenance, then offer 6 kg dry matter daily for 160 days. Feed directly without movement, competition or plant growth. See the [2,280 daily observations](condition.csv).

| Mobilisable fraction | First unpaid day fasting | First unpaid day at half ration | Days to refill both stores after fasting |
|---|---:|---:|---:|
| Disabled | 2 | 4 | 18 |
| 5% | 9 | 18 | 79 |
| 10% | 17 | None | 140 |
| 15% | 24 | None | Over 160 |

Full maintenance preserved starting mass throughout restriction. The disabled control records no tissue changes. Unpaid demand is recorded each day, with no mortality or lasting damage below the tissue floor. Refeeding after prolonged exhaustion is a bookkeeping test. These timings cannot establish survival limits.

## Model and uncertainty

Enable with `Physiology(tissue_fraction=.1)`. Zero remains the default for existing experiments and older checkpoints. Condition is the remaining share of the chosen mobilisable tissue pool. It is undefined when disabled. Travel uses dawn mass and can draw on tissue once liquid energy runs out. Maintenance then draws from liquid energy above any protected travel buffer, followed by tissue. The daily ledger balances both stores, intake, travel, maintenance and storage losses. Adaptive grazers continue feeding while tissue is depleted.

The [National Academies cattle energy chapter](https://www.ncbi.nlm.nih.gov/books/NBK600598/) estimates 6.3 Mcal/kg for empty body change in lactating cows over a limited condition range. We use 26.36 MJ/kg as a provisional cross-species proxy. The fraction available, immediate one-for-one use of tissue energy against demand, and 70% storage efficiency are scenarios. Tissue composition, gut fill and hydration are unresolved.

We hold maintenance and intake limits at reference mass to isolate the reserve effect. At the 5.18 kg daily intake ceiling the maximum surplus is 5.72 MJ/day above maintenance. After refilling liquid energy, only about 4 MJ/day can rebuild tissue. This explains the slow recovery. Test sensitivity to intake, maintenance and conversion efficiency against wildebeest observations before adding mortality.

## Reproduce

```sh
python3 -m landscape.condition_trials
python3 -m landscape.condition_plot
python3 -m unittest discover -s tests
```
