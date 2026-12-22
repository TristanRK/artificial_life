# 2C.6c · Bud size, maintenance and population subdivision

## Decision

Keep all-tissue maintenance as an experimental option. It reduced label bias at every tested size. Recovery remains sensitive to both bud mass and how the same biomass is divided. A standard demographic unit would need independent justification.

![Wet label shares, drought recovery and mosaic composition](bud_resolution.png)

Points are medians and lines span the observed range. The left and centre panels show six replicates per point. The centre uses unsplit populations. The right combines both arrival orders and six replicates each with all bud tissue maintained.

| Bud mass | Final share from 5%, whole buds charged | All tissue charged | Sites with buds after 1,800 dry days | Sites active after 180 days of rewatering |
|---|---:|---:|---:|---:|
| 5 mg | 5.52% | 5.23% | 171 | 171 |
| 10 mg | 6.45% | 5.36% | 125 | 122 |
| 20 mg | 6.55% | 5.49% | 68 | 67 |

Counts are out of 216 unsplit sites with all tissue maintained. Most failed sites already lacked completed buds at rewatering. In the 20 mg treatment, an equal split left just 48 sites with buds and 45 active after recovery. Every site recovered after 180 dry days across all treatments. The 720-day branch showed some failures, including 203 of 216 sites recovering for equally split 20 mg populations under both upkeep rules.

## Competition and arrival order

All 108 mosaic runs retained both strategies at cycle 30 with newcomer shoots above the initial 7.5 g/m². Fast plants dominated the wet half and savers dominated the seasonal half in every final census. No saver sites remained across 36 uniform trials. These finite runs support landscape persistence under the tested water pattern. They cannot establish indefinite stability.

Median final fast shoot share (%) is shown for fast arrival / saver arrival.

| Bud mass | 75 g/m² | 150 g/m² | 300 g/m² |
|---|---:|---:|---:|
| 5 mg | 55.41 / 60.93 | 55.42 / 57.15 | 55.57 / 55.57 |
| 10 mg | 55.42 / 58.18 | 55.43 / 55.45 | 55.56 / 55.60 |
| 20 mg | 55.54 / 55.69 | 55.58 / 55.61 | 55.78 / 55.79 |

The largest arrival-order gap was 5.52 percentage points. The earlier near-convergence was parameter dependent. Peak absolute cumulative mass residual was below 5.1 × 10⁻¹⁰ g per population per replicate and daily water residual below 1.5 × 10⁻¹⁴ L per batch.

Next, compare isolated populations with a single bud bank carrying passive labels. Keep total completed buds, developmental mass and starting reserves matched. This would distinguish real changes in demographic survival from artificial fragmentation of the same population.

## Experimental design

Continue the [biomass-supported storage trials](Scaling.md). Compare completed buds of 5, 10 and 20 mg, keeping initial total bud tissue fixed. A recruited bud draws its own mass from reserves. The minimum shoot stays at 10 mg. Each completed bud independently faces daily mortality probability 0.002. Developmental tissue cannot activate, sustain a site alone or die from that hazard. A transfer still costs one whole bud plus 40 mg of reserves. These are alternative demographic assumptions. Varying size also changes the number of mortality events, recruitment increments and total tissue per transfer.

The baseline charges only whole buds for upkeep. The candidate also charges developing tissue at the same daily rate of 1.2% of mass. Completed buds have first claim on reserves. Any unsupported developing tissue becomes litter. Newly built tissue pays from the next day. These are model assumptions without field calibration.

- [Wet controls](bud_neutral.csv) split identical fast plants at 0/100, 5/95, 50/50 and 95/5. Check whether the rare label retains 5% after ten cycles and whether splitting changes total storage. Compare both maintenance rules at 150 g/m² of shoot support.
- [Drought controls](bud_recovery.csv) repeat those treatments and splits with 720 wet days, then 180, 720 or 1,800 days without water and 180 days of rewatering without transfers. Durations branch from a shared history. Count sites with shoots at the final census. Each setting includes six 36-site landscapes. Sites within a landscape are not independent replicates.
- [Competition](bud_competition.csv) uses upkeep on all bud tissue. Run reciprocal introductions after five resident cycles with 30 further cycles and six replicates in each direction. Cross the three sizes with support densities of 75, 150 and 300 g/m² in the mosaic. Repeat at 150 with the same daily supply spread uniformly. Follow the [introduction protocol](Rarity.md). Starting newcomer bud tissue is 15.625 mg per site, so the 20 mg treatment starts with no completed newcomer buds. The newcomer also has living shoots and reserves.

## Reproduction

```sh
python3 -m landscape.bud_resolution
python3 -m landscape.bud_plot
python3 -m unittest discover -s tests
```
