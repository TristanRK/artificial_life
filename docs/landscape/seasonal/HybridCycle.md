# 2C.5x · A recurring hybrid plant life cycle

A single functional group can now form, maintain, lose and activate integer buds over successive cycles. The physical patch carries continuous shoot, reserve, unfinished bud and litter mass. This experimental module runs separately from the application. All rates and thresholds are illustrative.

![Extinction, replacement and expansion through twelve cycles](hybrid_cycle.png)

## Accounting and sequence

Start one 0.25 m² patch with 6.25 g shoots, 8.75 g reserves and 1.25 g dormant tissue. The current control uses the shallow group in plants.advance, with the second group empty. The hybrid uses the same nominal cover, 85% shallow root share, evaporation priority, growth, routine loss and immediate stress loss. Densities determine daily rates. All pools are absolute grams per patch.

1. Calculate daily uptake and growth from opening shoot density and area. Growth is the only external biomass input.
2. Reserves support as many existing buds as can pay 1.2% of bud mass per day. Unsupported buds die. Each supported bud also faces an independent 0.2% daily mortality probability. Dead bud mass enters litter.
3. When residual root-weighted water exceeds 2 mm and shoot density is below 15 g/m², each survivor has a 12% daily chance to activate. Limit recruits to affordable whole units. Each consumes its bud and 0.01 g of reserves, transferring both to shoots.
4. Allocate up to 20% of growth to reserves and 5% to bud formation, capped at 50 and 5 g/m² respectively. Complete one bud per 0.01 g invested. Fractional development carries forward. Newly completed buds cannot activate until the next day. Allocate remaining growth to shoots.
5. Transfer subminimum shoots to litter. With no active shoots and no viable bud, move remaining reserves and unfinished tissue to litter and close the patch. A living bud can persist without shoots. An empty patch cannot return without an external input.
6. In expanding runs, positive growth permits a corner-anchored square to increase its side by up to 0.005 m/day within a 4 m square. Expansion is bounded by 25 g of supporting shoots per m². Existing footprints persist through thinning and dormancy. No separate root construction cost is charged. More area becomes accessible next day.

Daily closing mass including litter equals opening mass plus growth minus respiration. The maximum absolute hybrid residual in the cycle sweep was below 1e−12 g. The tests also reconcile initial buds plus formations minus deaths and activations to final counts. Prescribed water is renewed daily. These experiments test water access, not catchment hydrology.

## Repeated drought

[Cycle results](hybrid_cycles.csv) include six schedules, twelve cycles each. Supply zero water per zone during dry days, then 8 mm per zone for 28 wet days. Demand is 4 mm/day. Each hybrid arm averages 128 independent patches with seed 410. The continuous control is deterministic. Closing shoot mass below is g per patch, including zeros.

| Dry days per cycle | Current | Hybrid fixed | Hybrid expanding | Expanding area (m²) |
|---|---:|---:|---:|---:|
| 0 | 69.52 | 69.42 | 1040.51 | 4.75 |
| 7 | 50.43 | 50.31 | 715.04 | 4.58 |
| 28 | 11.02 | 12.00 | 14.50 | 0.53 |
| 7, 21, 56 repeating | 8.21 | 7.99 | 36.09 | 1.44 |
| 56 | 0.00245 | 0 | 0 | 0 |
| 180 | 8.52 × 10⁻⁹ | 0 | 0 | 0 |

The variable sequence and regular 28-day treatment have equal total dry and wet days. Their contrasting expansion shows path dependence. Compare the control to fixed area first. Expansion changes access to water, so total mass does not directly measure efficiency.

At cycle 12 in the regular fixed treatment, patches averaged 56.69 new buds, 41.34 activations and 11.72 bud deaths during that cycle. In 56-day drought, all fixed patches were extinct by cycle eight. Matching the current shoot cutoff of 0.01 g/m² at the original patch area (0.0025 g instead of 0.01 g) delayed complete loss to cycle nine. The control checks the cutoff only when buds are absent. The comparison also changes upkeep, bud costs, mortality and activation, so counting alone cannot explain the difference.

## Dormancy and restart

[Restart trials](hybrid_restart.csv) begin with no shoots and 0.1 g bud mass, varying unit size, reserves and dry duration across 512 patches per setting, then 90 wet days. At 0.01 g per bud and 0.1 g reserves, 19 patches retained buds through 112 dry days, but only two were active after rewatering. With 1 g reserves all 512 were active. At 0.01 g reserves, even without drought, upkeep leaves too little for a single activation. This sharp boundary follows from the assumed costs. It is not an observed survival threshold.

## Resolution

[Spatial trials](hybrid_space.csv) average 64 patches over 540 days. A vertical strip supplies 8 mm per zone, elsewhere 1 mm. Average the environmental field within each grid cell, then weight each cell by actual patch overlap. The patch shares this water internally. Area is independent of cell count.

Uniform supply yielded 10.24 m² and 2432.57 g across grids from 1 × 1 to 64 × 64. For a 0.65 m wet strip, 1 × 1 and 2 × 2 left the patches dormant. From 4 × 4 onward they ended active at 7.43 m² and 4.84 g. The footprint remains large despite thinning. This example does not establish general grid independence. Next compare direct integration over the physical strip with grid averaging across positions, and test whether drought should contract the rooted area before introducing overlapping patches.

## Reproduce offline

Run these commands from the repository root.

```sh
python3 -m landscape.hybrid_trials
python3 -m landscape.hybrid_space
python3 -m landscape.hybrid_plot
python3 -m unittest discover -s tests
```
