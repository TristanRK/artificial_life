# 2C.6d · Population identity and drought survival

**Use passive labels for tracking within one biological population.** Independent populations impose separate storage targets, survival decisions and activation thresholds. Even identical traits can then produce different recovery outcomes.

## Where did the rare label go?

![Initially rare label through establishment, drought and rewatering](population_identity.png)

The first two panels count completed buds belonging to the initially 5% label across 12 landscapes. The last counts landscapes with any shoots of that label after recovery. Before establishment, both labelled treatments started with the same 1,372, 705 and 336 tagged buds respectively for 5, 10 and 20 mg units.

At 20 mg, separate rare plants retained shoots in all 12 landscapes through 720 wet days but lost every completed bud. At the nominal 5% shoot share, a 25 cm square with full canopy supports a bud target of 5 g/m² × 0.0625 m² × 0.05 = 15.625 mg for this population. That target falls short of one 20 mg bud. Existing buds can survive above target, but replacement is constrained. Activation below 15 g/m² also acts separately on rare shoots. The experiment does not isolate the relative contributions of these mechanisms.

At 10 mg, 422 rare buds remained after establishment in separate populations. None survived 1,800 dry days. The pooled label retained 20, then regained shoots in eight landscapes. Counting all vegetation together obscured this loss.

## Same starting biology, different outcomes

| Bud mass | Rare share after 10 wet cycles, pooled / separate | Active sites after long drought, 5/95 split | Active sites after long drought, 50/50 split |
|---|---:|---:|---:|
| 5 mg | 5.00% / 5.24% | 354 / 357 | 344 / 362 |
| 10 mg | 5.00% / 5.39% | 246 / 231 | 254 / 247 |
| 20 mg | 5.00% / 5.52% | 136 / 120 | 151 / 92 |

Shares are means across landscapes. Site counts combine both labels and are pooled / separate out of 432 after 1,800 dry and 180 wet days. Sites within a landscape share resources. Separate populations use independent random draws, so small differences can reflect sampling noise. The single population matched the pooled population exactly in all six physical pools checked every day.

## Design and limits

Follow the [bud size study](BudResolution.md) with all-tissue maintenance and 150 g/m² support. Use 12 disconnected 36-site landscapes per size and split. At every site partition shoots, reserves and developing mass proportionally. Randomly assign each whole bud once and reuse that assignment for both labelled treatments. This matches counts and tissue exactly across treatments at the start, while the realised fraction of completed buds varies by site.

1. The single population has one bud bank and no labels.
2. The pooled population repeats the same biological random stream. A separate random stream assigns deaths and recruits without replacement. Recruits retain bud identity. Vegetative growth and loss follow current shoot fractions. Newly completed buds receive labels sampled from those fractions. Reserves and developing tissue are shared. These labels track demography without encoding genetic inheritance.
3. Separate populations each maintain all pools and compete under the shared canopy and water rules. Neither can spend the other's reserves.

All branches start from 720 wet days. Continue wet to day 3,600 or withhold water for 720 or 1,800 days and restore for 180 days without transfers. Daily supply per layer is 8 mm wet and zero dry. Dry durations share a history. The [census](population_identity.csv) reports shoot, reserve and developing densities in g/m², total whole buds, counts of occupied sites and tagged shoot fraction. Blank shares indicate no shoots or no label.

Keep current defaults. Next test whether changing biological site area shifts the minimum viable rare share. Hold landscape area, densities and bud mass constant and compare against the pooled control.

## Reproduction

```sh
python3 -m landscape.population_identity
python3 -m landscape.identity_plot
python3 -m unittest discover -s tests
```
