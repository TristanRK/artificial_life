# 2C.5w · Bud counts, occupied area and spatial resolution

Prototype integer viable bud counts alongside continuous tissue pools and a physical occupied area. Keep the production simulator unchanged. The experiments isolate recruitment and the first growth period. They do not yet implement a recurring bud life cycle.

![Extinction, growth by grid size and timing](population_scale.png)

## Biological scope

[Ott et al.](https://www.fs.usda.gov/rm/pubs_journals/2019/rmrs_2019_ott_j002.pdf) review vegetative recruitment from below-ground buds. [Great Plains field measurements](https://doi.org/10.1111/j.1469-8137.2006.01739.x) report peak community densities of about 1,835 and 2,450 buds/m² at two tallgrass sites. This motivates a dense workload near 2,000. A community count does not supply a minimum viable mass per species or a survival probability. A bud is a potential vegetative shoot, not an independent genetic individual. Attached reserves and common environmental exposure could correlate survival.

## Three representations

The [event sweep](population_scale.csv) places one founder per m² on average over landscapes of 1, 4, 16 and 64 m². Founders are scattered across either the full area or a quarter of it. Merge the same 8 × 8 initial placements to 4 × 4, 2 × 2 and 1 × 1 without rounding density. Use 4,096 simulated landscapes per case, fixed seeds and independent event draws across resolutions. Each of three dry events retains half the viable buds in expectation. Half the survivors then sprout. All rates are synthetic.

- Continuous uses expected fractions. Positive fractions never go extinct in this kernel. This is a mathematical control, separate from the application's existing shoot cutoff.
- Individual samples a random fate for each bud represented by a cell index.
- Hybrid samples integer counts using a binomial draw per cell per event. Individuals must share rates and act independently within a cell for this equivalence.

| Founders | Probability of no viable unit | Probability of no shoot |
|---:|---:|---:|
| 1 | 87.50% | 93.75% |
| 4 | 58.62% | 77.25% |
| 16 | 11.81% | 35.61% |
| 64 | 0.019% | 1.61% |

These analytic probabilities are (7/8)^N and (15/16)^N. Both stochastic methods stayed within 2 percentage points across all grids and footprints. The left panel averages each full-footprint estimate over grids. Occupancy by cell varies with resolution even when whole-landscape loss probability is unchanged. This invariance follows from common independent rates and would need testing again with local stress, competition and dispersal.

## First growth phase

In the [coupled trial](population_patch.csv), assign 0.01 g per founder and conserve this initial mass between litter, dormant tissue and active shoots. Keep unactivated buds aside. Pass active shoot density to the existing continuous plant model for 180 days with 8 mm available per zone and 4 mm daily demand. Each of 512 replicates uses the same event draws across footprint sizes within each representation and founder count. New buds made in the growth phase remain continuous. At one initial bud on 1 m², the continuous fraction reaches 1 g in every trial. Hybrid recruitment reaches it in 7.4%, individual in 4.5%, around the theoretical 6.25%.

The [single-founder sensitivity](population_growth.csv) holds total landscape area at 64 m² and starts one successful 0.01 g shoot. It reaches 306.10 g in one 64 m² cell versus 35.36 g in one 0.25 m² cell. Giving the same patch 0.25 m² at all five resolutions returns 35.36 g each time by construction. This checks the conversion from mass to density. It does not simulate expansion. Whole-cell assignment changes both the resource pool and capacity accessible to the founder.

## Cost

[Event benchmarks](population_cost.csv) use seven timed repetitions after warm-up. At 16,384 cells with 128 buds each, continuous, individual and hybrid medians were 0.040, 41.05 and 6.38 ms. Peak traced allocations on separate calls were about 0.63, 34.0 and 0.63 MiB. The individual timing includes expansion of counts into indices. At one bud per cell, individual took 0.35 ms versus hybrid 0.94 ms. This measures a single event sequence on this machine, excluding growth and rendering. Traced allocations exclude pre-existing inputs and are not process memory. The separate state_bytes estimate assumes three float64 pools and one 64-bit count or density per cell, or one 64-bit cell index per bud instead of the count.

## Next experiment

Close the bud cycle with a conserved construction cost, integer recruitment and mortality, continuous reserve and shoot pools, and a fractional development pool. Track patch expansion explicitly. Compare matched physical patches under spatially correlated drought before choosing a storage scheme or changing the application.

Run `python3 -m landscape.population_scale`, `python3 -m landscape.population_plot` and `python3 -m unittest discover -s tests`. Benchmark times vary between runs.
