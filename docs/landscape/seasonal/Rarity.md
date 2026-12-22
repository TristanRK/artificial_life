# 2C.6a · Rarity, subdivision and resident history

## Does a newcomer establish?

Only the mosaic supported both introductions with sustained shoot biomass. The same daily water budget spread uniformly gave fast dominance. Seasonal drought across the entire domain favoured whichever species was established first.

![Fast shoot share by resident history](introductions.png)

Lines give medians and shading spans six replicates. Overlapping lines in the wet and uniform treatments show convergence. The mosaic retains two distinct trajectories.

| Habitat | Fast arrival, cycle 30 | Saver arrival, cycle 30 | Outcome across six replicates each way |
|---|---:|---:|---|
| Wet | 293.59 | 0 | Fast alone |
| Seasonal | 0 | 0 | Resident alone |
| Mosaic | 147.34 | 30.98 | Both persist |
| Uniform, mosaic budget | 293.59 | 0 | Fast alone |

Entries give median **newcomer** shoot density (g/m²). Each resident grew alone for five 360-day cycles before adding 7.5 g/m² shoots, 2.5 reserves and 0.25 bud tissue in every square just before the dry half. No resident was removed. This is a fixed dose, roughly 2–3% of combined shoots. Use the [previous competition design](Competition.md) and local transfers. The uniform control supplies 5 mm per layer during the dry half instead of 8 and 2 across equal halves. All sites receive 8 during recovery. Six disconnected replicates per treatment share a reproducible stream of random draws per population. [Annual census](introductions.csv) records cycle ends, with cycle zero immediately after introduction. Maximum cumulative mass residual per population and replicate stayed below 4 × 10⁻¹⁰ g and daily water residual across each batch below 2 × 10⁻¹⁴ L.

The mosaic saver initially fell to 4.55 g/m² after one cycle. By cycle 30 it averaged a median 61.89 on the seasonal side and 0.08 on the wet side. Fast arrivals reached 293.42 on the wet side and 1.27 on the seasonal side. These are separate resident histories. Both arrivals exceeded their starting density at cycles 20 and 30 in all replicates while residents persisted. This supports finite-duration persistence from a distributed introduction. Initial decline, history dependence and a single introduction dose leave growth at arbitrarily low density unresolved.

## Does splitting identical plants matter?

[Subdivision controls](subdivision.csv) use wet conditions and identical fast traits for ten cycles without transfers. Divide the same initial pools between two labels at 0/100, 5/95, 50/50 and 95/5 with six replicates each. Starting reserves and buds remain present even when new allocation is disabled.

| Disabled process | Median final share from 5% |
|---|---:|
| None | 1.49% |
| Activation | 0.07% |
| Bud upkeep | 0.74% |
| New reserve allocation | 4.28% |
| New bud construction | 0.18% |
| Both allocations | 5.17% |
| Both allocations and activation | 5.00% |

Each label has its own absolute storage targets. The common label can fill its reserves sooner and direct more growth to shoots. Disabling reserve allocation removes much of the disadvantage. Activation helps the rare label. These processes interact, so the differences cannot be added as independent effects.

An equal split raised total median reserves from 50 to 100 g/m² and bud tissue from 5.00 to 9.98 while shoots changed from 293.59 to 291.26. Classification alone can change ecosystem storage. Test storage capacity tied to physical plant size and compare pooled identical populations before attributing persistence to biological diversity. Keep default rules unchanged until the comparison includes seasonal dormancy.

## Reproduction

```sh
python3 -m landscape.subdivision
python3 -m landscape.rarity
python3 -m landscape.rarity_plot
python3 -m unittest discover -s tests
```
