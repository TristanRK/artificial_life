# 2C.5y · Spatial occupation, fragmentation and recovery

![One seed across disturbances and interventions](patch_network.png)

## Design

One shallow functional group starts at one site with 2 g shoots, 2 g reserves and 25 buds. A 4 × 8 m landscape contains two 2 × 2 m refuges and a 0.25 × 3 m corridor. Sites are 25 cm squares with four cardinal neighbours and no wraparound. The [hybrid cycle](HybridCycle.md) governs each occupied site with square expansion disabled. Its discrete buds, shoots, reserves and litter are local. Connected components describe occupied sites including dormancy. A link requires a path joining the two designated interior sites.

The pilot's 500-day establishment window ended before crossing. Use 4,000 days of establishment, remove corridor supply for 180 days, then restore for 3,000 days. These durations allow slow establishment and are exploratory. Twelve seeds per setting, numbered 0–11. No seasonal forcing or measured landscape is implied.

- **Water.** Each wet site receives 8 mm per layer per day, dry sites zero. Unused water leaves the daily budget. Atmospheric demand is 4 mm. Charge local evaporation once, including bare sites. Route 60% of root demand locally and split 40% equally across valid neighbours. Split vertical demand 85% shallow and 15% deep. Each source rations each layer proportionally, with no second request. Bud activation uses residual local water. Lateral uptake is part of total uptake. The local control keeps 100% of demand at home.
- **Growth front.** Every ten days sites with at least two buds, 0.08 g reserve and 15 g/m² shoots can propose a transfer into an empty neighbour with at least half wet supply. Random priority permits one outgoing and one incoming transfer at most per site. A donor moves one whole bud and 0.04 g reserves to the new site. There is no external seed input. Blind dispersal removes only the habitat test.
- **Retreat.** Below 1 g/m² shoots for 30 consecutive days at sites with less than half wet supply, force abandonment and move all remaining tissue to local litter. The retention control omits this extra loss while retaining ordinary bud death. No-arrival controls stop transfers after day 4,000. A separate control leaves the corridor wet.
- **Resolution.** Average supply over 2 × 2 or 4 × 4 blocks for 50 cm or 1 m water grids. Keep biological sites unchanged. Total supply is identical within each disturbance phase across these resolutions. Averaging can create water access outside the physical strip and erase local peaks.

Root access and retreat are hypothetical rules. Reconnection is possible only through remaining live tissue or explicit transfers. There is no genetic distinction between descendants, no tissue sharing across connected sites and no independent second species here.

## Results

The [network histories](network_cycles.csv) sample every 50 days and include each phase endpoint. The [maps](network_maps.csv) show seed zero. This is one synthetic landscape with stochastic bud events and transfer priorities. It is a mechanism check, not a field estimate of recovery time.

| Intervention | Linked before / dry / restored (out of 12) | Final active area, m² |
|---|---:|---:|
| Reference | 12 / 0 / 12 | 8.75 |
| Local roots | 12 / 0 / 12 | 8.75 |
| Blind dispersal | 12 / 0 / 12 | 8.75 |
| Retain dormant sites | 12 / 12 / 12 | 8.75 |
| Block arrivals after day 4,000 | 12 / 0 / 0 | 8.00 |
| Retain dormant sites and block arrivals | 12 / 12 / 12 | 8.75 |
| Undisturbed | 12 / 12 / 12 | 8.75 |
| Average over 50 cm | 0 / 0 / 0 | 4.00 |
| Average over 1 m | 0 / 0 / 0 | 2.00 |

All reference runs contracted from one connected population to two occupied components. The 12 corridor sites lost their shoots and buds. Each refuge retained active shoots. With water restored, the first sampled link occurred after 720 days in ten seeds and 770 in two. Local roots reconnected by the 470-day sample in all runs. The fixed lateral fraction can waste requests on dry sites because roots cannot redirect that demand. These data do not establish a general disadvantage to lateral roots.

Retained corridors had zero active sites at the end of drying even though the dormant bank maintained connectivity. All 12 sites became active again without immigration in the retained and closed treatment. The distinction matters when reporting fragmentation. The forced retreat rule itself kills viable tissue. Compare it to retention before interpreting this as a drought threshold.

Blind dispersal averaged 15,394 transfers and 14,302 forced retirements versus 154 transfers and 12 retirements in the reference. Final active area was identical despite much greater turnover. Marginal arrivals in dry sites can inflate total occupied area without increasing active cover.

Coarse grids failed to connect the refuges even before drought. Averaging dilutes the 25 cm corridor. A separate reconstruction test allocates each block's total across its mapped wet subsites. For this binary supply field it reproduces both original maps exactly, conserving water at both resolutions. It requires the fine wet mask and cannot infer lost geometry from mean water alone. This is a unit check, not a new independent simulation.

Daily balances include bare-site evaporation, plant uptake and unused water. Cumulative recorded water discrepancy stayed below 5e−9 litres. The largest whole-network biomass discrepancy was below 8e−10 g, including donor transfers and retreat litter. No water or mass is imported by patch expansion.

## Next test

Compare full abandonment with shoot retreat that preserves viable buds until their own reserves are exhausted. Sweep dry duration and corridor width, report both active and dormant connectivity and check whether thresholds persist when the strip moves relative to grid boundaries. Establish this before interspecific competition.

## Reproduction

Run `python3 -m landscape.patch_network`, `python3 -m landscape.network_plot` and `python3 -m unittest discover -s tests`. Areas are m², masses g and cumulative water volumes litres. The lateral column is included in uptake. Entries count successful transfers, including repeated attempts after local loss.
