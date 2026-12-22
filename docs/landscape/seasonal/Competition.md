# 2C.6 · Two plant strategies sharing space and water

## Findings

The mosaic is the strongest candidate for further coexistence tests. Both strategies increased their share from 5% in all six distributed starts in each direction. The end states still depended on the initial mixture. Ten cycles cannot establish stable coexistence.

![Fast shoot share by habitat and starting ratio](competition.png)

Lines show medians and shading shows the range across six seeds. Values below are median fast shares of total shoot mass at day 3,600, after rewatering.

| Habitat | 5% fast | 50% fast | 95% fast |
|---|---:|---:|---:|
| Wet | 100% | 100% | 100% |
| Seasonal | 32.09% | 69.00% | 99.97% |
| Mosaic | 60.32% | 79.15% | 89.63% |
| Wet, identical traits | 1.48% | 50.07% | 98.51% |

Both monocultures persisted in every environment. Under constant wet supply the saver disappeared entirely in all 18 initially overlapping mixtures. Spatial arrangement mattered. When fast plants began alone in two wet squares their median final share was only 49.84%. In the mosaic, the saver increased from 5% to 10.37% when distributed throughout the grid, yet declined from 5.56% to 2.30% when confined to two founders. Their slightly different starting fractions also affect this comparison.

In the seasonal treatment the saver retained living sites in every distributed 5% start despite falling to a median 0.03% of shoots. Counting presence alone would hide this decline.

### Control requiring investigation

Either identical label fell from 5% to about 1.5% when rare throughout wet habitat. Swapping labels reverses the result symmetrically. Each population pays for its own storage and buds under absolute per-site limits and activates buds below its own shoot threshold. This allows frequency dependence even with identical traits. Test those processes separately before attributing rare-population outcomes to strategy differences. Then introduce each strategy into an established resident and extend the time horizon.

Across 168 runs the maximum cumulative mass residual was below 1.1 × 10⁻¹⁰ g and daily water residual below 3.2 × 10⁻¹⁵ L.

## Design

This experiment extends the [corridor model](CorridorResilience.md) to two overlapping populations on 36 squares of side 25 cm. Each has independent shoots, reserves, buds and litter. Both see the same pre-update canopy and water supply. Daily combined shoot density D (g/m²) sets canopy cover 1 − exp(−D/100) and the common growth multiplier max(0, 1 − D/400). Each water request is cover times shoot share times the strategy's maximum request. Evaporation takes up to 4 mm minus the combined request from the upper layer. The existing root network sends 40% of demand to neighbouring squares, with an 85/15 upper/lower split. Uptake is divided in proportion to requests. Water is prescribed per layer each day without carryover.

| Assumed parameter | Fast | Saver |
|---|---:|---:|
| Maximum request (mm/day) | 3.2 | 2.4 |
| Growth per litre (g) | 3 | 2.5 |
| Additional daily loss at full stress | 6% | 0.9% |
| Growth allocated to reserves until full | 12% | 32% |
| Days between opportunities for local spread | 10 | 20 |

Both retain the hybrid bud rules. Transfers cost one bud and 0.04 g of reserves and can enter a wet neighbour missing that population even when its competitor is present. Both can attempt a transfer on the first day. Each population can store up to 50 g/m² of reserves and 5 g/m² of buds independently. This can give mixtures more total storage than monocultures.

Each cycle lasts 360 days. Wet sites receive 8 mm per layer daily. Seasonal sites receive 2 mm for the first 180 days and 8 mm for the remainder. The mosaic has a wet left half and a seasonal right half. The neutral control uses fast traits for both labels under wet conditions.

Each initial square contains 150 g/m² shoots, 50 g/m² reserves and 5 g/m² bud tissue divided in the same proportions. Compare monocultures, a 50/50 mixture, each population at 5% everywhere (mixed), and each alone on two founder squares with its competitor occupying the remaining 34 (rare). One founder is sampled in each half. The latter starts at 5.56% overall. These are simultaneous starts without resident equilibration. Six seeds per combination sample bud events, transfers and founder positions. The treatments are synthetic and bundle multiple traits.

[Half-cycle census](competition.csv) reports whole-landscape and half-landscape mean shoot densities in g/m², living site counts including dormant buds, maximum cumulative mass residual per population in g and maximum daily water residual in litres.

## Reproduction

```sh
python3 -m landscape.competition
python3 -m landscape.competition_plot
python3 -m unittest discover -s tests
```
